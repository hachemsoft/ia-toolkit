"""Several configurations, repetitions and a seeded order in one eval run. No model is called."""
import contextlib
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

import test_evals_runner as base

evals_run = base.evals_run

# Stand-in CLI: answers the name of the home folder it was started with, so a test sees which configuration ran a unit.
STAND_IN = '''import os, sys
from pathlib import Path
if sys.argv[1:2] == ['--version']:
    print('9.9.9-stand-in'); raise SystemExit(0)
print('home=' + Path(os.environ['HOME']).name + ' ?')
raise SystemExit(int(os.environ.get('STAND_IN_CODE', '0')))
'''


@unittest.skipIf(sys.platform == 'win32', 'the stand-in is a script with a shebang')
class CampaignTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        self.stand_in = self.base/'cli'
        self.stand_in.write_text('#!'+sys.executable+'\n'+STAND_IN, encoding='utf-8')
        self.stand_in.chmod(0o755)
        self.kit = self.base/'kit-home'
        (self.kit/'.ai-kit').mkdir(parents=True)
        (self.kit/'.ai-kit/state.json').write_text(json.dumps({'version': '0', 'files': {'a.md': '1' * 64}, 'installed': {'commands': ['intent'], 'skills': []}}), encoding='utf-8')
        self.bare = self.base/'bare-home'
        self.bare.mkdir()
        self.cases = self.base/'cases'
        self.cases.mkdir()
        patcher = mock.patch.dict(os.environ, {k: v for k, v in os.environ.items() if k != 'AI_KIT_NO_LIVE'}, clear=True)
        patcher.start()
        self.addCleanup(patcher.stop)

    def case(self, name, **extra):
        data = {'name': name, 'prompt': 'Count the active customers', 'expect': {'regex': ['\\?']}, **extra}
        (self.cases/(name+'.json')).write_text(json.dumps(data), encoding='utf-8')

    def run_cases(self, *args, **env):
        out = io.StringIO()
        with mock.patch.dict(os.environ, env), contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = evals_run.main(['--cases', str(self.cases), '--report', str(self.base/'r.json'), '--stand-in', str(self.stand_in), *args])
        report = json.loads((self.base/'r.json').read_text(encoding='utf-8')) if (self.base/'r.json').exists() else None
        return code, out.getvalue(), report

    def two_configs(self):
        return ['--config', 'native=' + str(self.bare), '--config', 'full=' + str(self.kit)]

    def order(self, report):
        return [(r['config'], r['name'], r['repetition']) for r in report['results']]

    def test_each_case_runs_in_each_configuration_as_many_times_as_asked(self):
        self.case('one')
        self.case('two')
        code, out, report = self.run_cases(*self.two_configs(), '--repeat', '3', '--seed', '7')
        self.assertEqual(code, 0, out)
        self.assertCountEqual(self.order(report), [(c, n, r) for c in ('native', 'full') for n in ('one', 'two') for r in (1, 2, 3)])

    def test_a_unit_runs_in_the_home_of_its_configuration(self):
        self.case('one')
        _, _, report = self.run_cases(*self.two_configs(), '--repeat', '2', '--seed', '7')
        for result in report['results']:
            self.assertIn('home=' + {'native': 'bare-home', 'full': 'kit-home'}[result['config']], result['output'])

    def test_the_same_seed_gives_the_same_order_and_another_seed_another(self):
        for name in ('one', 'two', 'three', 'four'):
            self.case(name)
        options = [*self.two_configs(), '--repeat', '3']
        first = self.order(self.run_cases(*options, '--seed', '7')[2])
        self.assertEqual(self.order(self.run_cases(*options, '--seed', '7')[2]), first)
        self.assertNotEqual(self.order(self.run_cases(*options, '--seed', '8')[2]), first)
        self.assertNotEqual(first, sorted(first))  # shuffled across configurations, not run in blocks

    def test_the_seed_is_recorded_even_when_the_runner_drew_it(self):
        self.case('one')
        self.assertEqual(self.run_cases(*self.two_configs(), '--seed', '7')[2]['meta']['seed'], 7)
        drawn = self.run_cases(*self.two_configs(), '--repeat', '2')[2]['meta']['seed']
        self.assertIsInstance(drawn, int)

    def test_the_report_describes_each_configuration(self):
        self.case('one')
        configs = self.run_cases(*self.two_configs(), '--seed', '7')[2]['meta']['configs']
        self.assertEqual(sorted(configs), ['full', 'native'])
        self.assertIsNone(configs['native']['digest'])
        self.assertRegex(configs['full']['digest'], '[0-9a-f]{64}')
        self.assertEqual(configs['full']['commands'], ['intent'])
        self.assertNotIn(str(self.base), json.dumps(configs))

    def test_a_case_that_requires_the_kit_is_skipped_where_the_kit_is_not_installed(self):
        self.case('needs-kit', requires={'commands': ['intent']})
        _, _, report = self.run_cases(*self.two_configs(), '--seed', '7')
        self.assertEqual({r['config']: r['status'] for r in report['results']}, {'native': 'SKIP', 'full': 'OK'})

    def test_every_attempt_of_a_retried_unit_is_kept_with_its_reason(self):
        self.case('one')
        code, out, report = self.run_cases('--config', 'full=' + str(self.kit), '--retries', '1', '--seed', '7', STAND_IN_CODE='1')
        result = report['results'][0]
        self.assertEqual(result['attempts'], 2)
        self.assertEqual([a['status'] for a in result['attempt_results']], ['ERROR', 'ERROR'])
        for attempt in result['attempt_results']:
            self.assertTrue(attempt['failures'][0].startswith('ERROR'))
            self.assertIn('duration_s', attempt)

    def test_repetitions_work_with_the_single_home_too(self):
        self.case('one')
        _, _, report = self.run_cases('--home', str(self.kit), '--repeat', '2', '--seed', '7')
        self.assertEqual(sorted(r['repetition'] for r in report['results']), [1, 2])
        self.assertIn('config', report['meta'])

    def test_without_the_new_options_the_report_keeps_its_shape_and_order(self):
        for name in ('b', 'a', 'c'):
            self.case(name)
        _, _, report = self.run_cases('--home', str(self.kit))
        self.assertEqual([r['name'] for r in report['results']], ['a', 'b', 'c'])
        self.assertIsNone(report['meta']['seed'])
        self.assertNotIn('configs', report['meta'])
        for result in report['results']:
            self.assertNotIn('config', result)
            self.assertNotIn('repetition', result)

    def test_configurations_that_cannot_be_told_apart_are_refused(self):
        self.case('one')
        for options, word in ((['--config', 'full'], 'LABEL=HOME'),
                              (['--config', 'full=' + str(self.kit), '--config', 'full=' + str(self.bare)], 'twice'),
                              ([*self.two_configs(), '--baseline'], '--baseline'),
                              ([*self.two_configs(), '--home', str(self.kit)], '--home'),
                              (['--config', 'full=' + str(self.base/'missing')], 'missing')):
            with self.subTest(options=options):
                with self.assertRaises(SystemExit) as raised, contextlib.redirect_stderr(io.StringIO()) as err:
                    evals_run.main(['--cases', str(self.cases), '--stand-in', str(self.stand_in), *options])
                self.assertEqual(raised.exception.code, 2)
                self.assertIn(word, err.getvalue())

    def test_a_repeat_below_one_is_refused(self):
        self.case('one')
        with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
            evals_run.main(['--cases', str(self.cases), '--stand-in', str(self.stand_in), '--home', str(self.kit), '--repeat', '0'])


if __name__ == '__main__':
    unittest.main()
