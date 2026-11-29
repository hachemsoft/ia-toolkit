"""What an eval report says about what was measured, and what the comparison refuses. No model is called."""
import contextlib
import importlib.util
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest

import test_evals_runner as base

ROOT = Path(__file__).resolve().parents[1]
evals_run = base.evals_run
spec = importlib.util.spec_from_file_location('evals_compare_strict', ROOT/'evals/compare.py')
compare = importlib.util.module_from_spec(spec)
spec.loader.exec_module(compare)

DIGEST = '[0-9a-f]{64}'


@unittest.skipIf(sys.platform == 'win32', 'the stand-in is a script with a shebang')
class ReportFingerprintTests(unittest.TestCase):
    setUp = base.RunnerTests.setUp
    case = base.RunnerTests.case
    run_cases = base.RunnerTests.run_cases

    def report(self, *args):
        self.run_cases('--stand-in', str(self.stand_in), *args)
        return json.loads((self.base/'r.json').read_text(encoding='utf-8'))

    def install(self, files):
        state = {'version': '0', 'files': files, 'hooks': ['shell-guard'],
                 'installed': {'commands': ['intent'], 'skills': ['tdd'], 'agents': ['ai-kit-verifier'], 'versions': {}}}
        (self.home/'.ai-kit/state.json').write_text(json.dumps(state), encoding='utf-8')

    def test_the_report_names_the_installed_configuration(self):
        self.case()
        self.install({'.ai-kit/context/00_KIT.md': 'a' * 64})
        config = self.report()['meta']['config']
        self.assertRegex(config['digest'], DIGEST)
        self.assertEqual((config['skills'], config['commands'], config['agents'], config['hooks']),
                         (['tdd'], ['intent'], ['ai-kit-verifier'], ['shell-guard']))

    def test_the_configuration_digest_follows_the_installed_files_not_their_order(self):
        self.case()
        self.install({'a.md': '1' * 64, 'b.md': '2' * 64})
        first = self.report()['meta']['config']['digest']
        self.install({'b.md': '2' * 64, 'a.md': '1' * 64})
        self.assertEqual(self.report()['meta']['config']['digest'], first)
        self.install({'a.md': '1' * 64, 'b.md': '3' * 64})
        self.assertNotEqual(self.report()['meta']['config']['digest'], first)

    def test_a_home_without_the_kit_has_no_configuration_digest(self):
        self.case()
        (self.home/'.ai-kit/state.json').unlink()
        config = self.report('--baseline')['meta']['config']
        self.assertIsNone(config['digest'])
        self.assertEqual(config['skills'], [])

    def test_the_report_says_whether_the_model_was_pinned(self):
        self.case()
        self.assertIs(self.report()['meta']['model_pinned'], False)
        self.assertIs(self.report('--model', 'some-model')['meta']['model_pinned'], True)

    def test_the_report_names_the_runner_and_the_machine(self):
        self.case()
        meta = self.report()['meta']
        if (ROOT/'.git').exists():  # the suite also runs from an unpacked ZIP, where the commit is None
            self.assertRegex(meta['runner_commit'], '^[0-9a-f]{40}$')
        else:
            self.assertIsNone(meta['runner_commit'])
        self.assertTrue(meta['system'])
        self.assertRegex(meta['python'], r'^3\.\d+')

    def test_each_result_carries_the_digest_of_its_case(self):
        self.case()
        first = self.report()['results'][0]
        self.assertRegex(first['case_sha256'], DIGEST)
        self.assertIsNone(first['fixture_sha256'])  # this case has no fixture
        self.assertEqual(self.report()['results'][0]['case_sha256'], first['case_sha256'])
        self.case(prompt='/intent active customers, this year')
        self.assertNotEqual(self.report()['results'][0]['case_sha256'], first['case_sha256'])

    def test_a_case_with_a_fixture_carries_the_digest_of_its_tree(self):
        name = sorted(p.name for p in (ROOT/'evals/fixtures').iterdir() if p.is_dir())[0]
        self.case(cwd=name)
        self.assertEqual(self.report()['results'][0]['fixture_sha256'], evals_run.tree_digest(ROOT/'evals/fixtures'/name))

    def test_a_tree_digest_changes_with_a_byte_or_a_path_and_not_with_the_place(self):
        def tree(root, files):
            for rel, text in files.items():
                (root/rel).parent.mkdir(parents=True, exist_ok=True)
                (root/rel).write_text(text, encoding='utf-8')
            return evals_run.tree_digest(root)
        with tempfile.TemporaryDirectory() as tmp:
            one = tree(Path(tmp)/'one', {'a.py': 'x', 'sub/b.py': 'y'})
            self.assertRegex(one, DIGEST)
            self.assertEqual(tree(Path(tmp)/'same', {'sub/b.py': 'y', 'a.py': 'x'}), one)
            self.assertNotEqual(tree(Path(tmp)/'byte', {'a.py': 'x', 'sub/b.py': 'z'}), one)
            self.assertNotEqual(tree(Path(tmp)/'path', {'a.py': 'x', 'sub/c.py': 'y'}), one)

    def test_the_report_holds_no_path_of_the_home(self):
        self.case()
        self.install({'a.md': '1' * 64})
        self.report()
        self.assertNotIn(str(self.home), (self.base/'r.json').read_text(encoding='utf-8'))


class StrictComparisonTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)

    def write(self, name, baseline, meta=None, result=None):
        report = {'meta': {'cli': 'codex', 'cli_version': '1.0', 'model': 'some-model', 'model_pinned': True, 'approval_mode': 'default',
                           'timeout': 180, 'retries': 0, 'baseline': baseline, **(meta or {})},
                  'results': [{'name': 'asks', 'status': 'FAIL' if baseline else 'OK', 'case_sha256': 'c' * 64, 'fixture_sha256': 'f' * 64,
                               **(result or {})}]}
        path = self.base/name
        path.write_text(json.dumps(report), encoding='utf-8')
        return str(path)

    def compare(self, with_kit, without, *options):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = compare.main([with_kit, without, *options])
        return code, out.getvalue()

    def test_two_reports_of_the_same_frozen_run_compare(self):
        code, out = self.compare(self.write('with.json', False), self.write('without.json', True))
        self.assertEqual(code, 0, out)
        self.assertIn('passed only with the kit: 1 (asks)', out)

    def test_a_differing_parameter_is_refused_and_named(self):
        for key, other in (('cli_version', '1.1'), ('approval_mode', 'plan'), ('timeout', 300)):
            with self.subTest(key=key):
                code, out = self.compare(self.write('with.json', False), self.write('without.json', True, meta={key: other}))
                self.assertEqual(code, 2)
                self.assertIn(key + ' differs', out)

    def test_a_case_or_a_fixture_that_changed_between_the_runs_is_refused_and_named(self):
        for key in ('case_sha256', 'fixture_sha256'):
            with self.subTest(key=key):
                code, out = self.compare(self.write('with.json', False), self.write('without.json', True, result={key: 'd' * 64}))
                self.assertEqual(code, 2)
                self.assertIn('asks', out)

    def test_an_unpinned_model_is_refused_unless_allowed_and_then_warned(self):
        unpinned = {'model': 'CLI default', 'model_pinned': False}
        reports = self.write('with.json', False, meta=unpinned), self.write('without.json', True, meta=unpinned)
        code, out = self.compare(*reports)
        self.assertEqual(code, 2)
        self.assertIn('model', out)
        code, out = self.compare(*reports, '--allow-unpinned')
        self.assertEqual(code, 0, out)
        self.assertIn('Warning', out)

    def test_a_report_without_digests_is_refused_unless_allowed_and_then_warned(self):
        old = {'case_sha256': None, 'fixture_sha256': None}
        reports = self.write('with.json', False, result=old), self.write('without.json', True, result=old)
        for report in reports:  # a report written before the digests existed has no such key at all
            data = json.loads(Path(report).read_text(encoding='utf-8'))
            for result in data['results']:
                del result['case_sha256'], result['fixture_sha256']
            Path(report).write_text(json.dumps(data), encoding='utf-8')
        code, out = self.compare(*reports)
        self.assertEqual(code, 2)
        self.assertIn('digest', out)
        code, out = self.compare(*reports, '--allow-unpinned')
        self.assertEqual(code, 0, out)
        self.assertIn('Warning', out)

    def test_the_order_of_the_reports_is_still_checked(self):
        code, out = self.compare(self.write('without.json', True), self.write('with.json', False))
        self.assertEqual(code, 2)


if __name__ == '__main__':
    unittest.main()
