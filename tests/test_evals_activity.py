"""--activity: the skills and agents a unit really started, read from the CLI's session logs through the kit's log readers.
A measure, never a criterion. The readers themselves are covered by test_usage_logs.py; here a fake reader stands for them.
No model is called."""
import contextlib
import importlib
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import time
import unittest
from unittest import mock

import test_evals_runner as base

evals_run = base.evals_run
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
agy = importlib.import_module('installer.adapters.agy')

# Stand-in CLI: notes when it ran (one line per call), so the fake log reader can date its events inside the unit.
STAND_IN = '''import os, sys, time
if sys.argv[1:2] == ['--version']:
    print('9.9.9-stand-in'); raise SystemExit(0)
with open(os.environ['STAND_IN_CLOCK'], 'a', encoding='utf-8') as clock:
    clock.write(repr(time.time()) + '\\n')
time.sleep(0.05)
print('Which customers count as active?')
'''


@unittest.skipIf(sys.platform == 'win32', 'the stand-in is a script with a shebang')
class ActivityTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        self.stand_in = self.base/'cli'
        self.stand_in.write_text('#!'+sys.executable+'\n'+STAND_IN, encoding='utf-8')
        self.stand_in.chmod(0o755)
        self.clock = self.base/'clock'
        self.kit = self.base/'kit-home'
        (self.kit/'.ai-kit').mkdir(parents=True)
        (self.kit/'.ai-kit/state.json').write_text(json.dumps({'version': '0', 'files': {}, 'installed': {'commands': [], 'skills': ['tdd']}}), encoding='utf-8')
        self.bare = self.base/'bare-home'
        self.bare.mkdir()
        self.cases = self.base/'cases'
        self.cases.mkdir()
        for name in ('one', 'two'):
            (self.cases/(name+'.json')).write_text(json.dumps({'name': name, 'prompt': 'Count the active customers', 'expect': {'regex': ['\\?']}}), encoding='utf-8')
        env = {k: v for k, v in os.environ.items() if k != 'AI_KIT_NO_LIVE'}
        env['STAND_IN_CLOCK'] = str(self.clock)
        patcher = mock.patch.dict(os.environ, env, clear=True)
        patcher.start()
        self.addCleanup(patcher.stop)

    def calls(self):
        return [float(line) for line in self.clock.read_text(encoding='utf-8').splitlines()] if self.clock.exists() else []

    def reader(self, per_call):
        """A log reader: for each call of the stand-in so far, the events of per_call(index), dated at that call."""
        def history(home, state):
            for index, moment in enumerate(self.calls()):
                for kind, name in per_call(index):
                    yield {'kind': kind, 'session': 'agy:' + str(index), 'ts': moment + 0.01, **({'name': name} if name else {'text': 'a prompt'})}
        return history

    def run_cases(self, *args, history=None):
        out = io.StringIO()
        with contextlib.ExitStack() as stack:
            if history is not None:
                stack.enter_context(mock.patch.object(agy, 'history', history))
            stack.enter_context(contextlib.redirect_stdout(out))
            stack.enter_context(contextlib.redirect_stderr(out))
            code = evals_run.main(['--cases', str(self.cases), '--report', str(self.base/'r.json'), '--cli', 'agy', '--stand-in', str(self.stand_in), *args])
        report = json.loads((self.base/'r.json').read_text(encoding='utf-8')) if (self.base/'r.json').exists() else None
        return code, out.getvalue(), report

    def test_the_skills_and_agents_started_during_a_unit_are_recorded(self):
        history = self.reader(lambda index: [('skill', 'tdd'), ('agent', 'ai-kit-verifier'), ('skill', 'tdd'), ('prompt', None)])
        _, out, report = self.run_cases('--home', str(self.kit), '--only', 'one', '--activity', history=history)
        self.assertEqual(report['results'][0]['activity'], {'skills': ['tdd'], 'agents': ['ai-kit-verifier']}, out)
        self.assertEqual(report['meta']['activity_source'], 'agy')

    def test_a_unit_gets_its_own_events_only(self):
        history = self.reader(lambda index: [('skill', 'tdd')] if index == 0 else [('agent', 'ai-kit-doubter')])
        _, _, report = self.run_cases('--home', str(self.kit), '--activity', history=history)
        self.assertEqual([r['activity'] for r in report['results']],
                         [{'skills': ['tdd'], 'agents': []}, {'skills': [], 'agents': ['ai-kit-doubter']}])

    def test_what_happened_before_the_run_is_not_counted(self):
        old = time.time() - 3600

        def history(home, state):
            yield {'kind': 'skill', 'session': 'agy:old', 'ts': old, 'name': 'tdd'}
        _, _, report = self.run_cases('--home', str(self.kit), '--only', 'one', '--activity', history=history)
        self.assertEqual(report['results'][0]['activity'], {'skills': [], 'agents': []})

    def test_a_home_without_the_kit_has_no_activity_to_recognise_and_says_so(self):
        history = self.reader(lambda index: [('skill', 'tdd')])
        _, _, report = self.run_cases('--home', str(self.bare), '--only', 'one', '--activity', history=history)
        result = report['results'][0]
        self.assertIsNone(result['activity'])
        self.assertIn('kit', result['activity_unavailable'])

    def test_logs_that_cannot_be_read_give_no_activity_and_a_reason_never_an_empty_list(self):
        def history(home, state):
            raise OSError('disk')
            yield
        _, _, report = self.run_cases('--home', str(self.kit), '--only', 'one', '--activity', history=history)
        result = report['results'][0]
        self.assertIsNone(result['activity'])
        self.assertIn('disk', result['activity_unavailable'])
        self.assertEqual(result['status'], 'OK')  # a measure, never a criterion

    def test_a_kind_the_cli_logs_do_not_show_is_said_unavailable(self):
        history = self.reader(lambda index: [('skill', 'tdd')])
        with mock.patch.object(agy, 'OBSERVES', {'prompt', 'skill'}):
            _, _, report = self.run_cases('--home', str(self.kit), '--only', 'one', '--activity', history=history)
        result = report['results'][0]
        self.assertEqual(result['activity'], {'skills': ['tdd'], 'agents': None})
        self.assertIn('agents', result['activity_unavailable'])

    def test_each_configuration_is_read_in_its_own_home(self):
        seen = []

        def history(home, state):
            seen.append(Path(home).name)
            return iter(())
        self.run_cases('--config', 'native=' + str(self.bare), '--config', 'full=' + str(self.kit), '--only', 'one', '--seed', '7', '--activity', history=history)
        self.assertEqual(seen, ['kit-home'])  # the home without the kit is not read: nothing to recognise there

    def test_without_the_option_the_logs_are_not_read(self):
        def history(home, state):
            raise AssertionError('the logs were read')
            yield
        _, _, report = self.run_cases('--home', str(self.kit), '--only', 'one', history=history)
        self.assertNotIn('activity', report['results'][0])
        self.assertIsNone(report['meta']['activity_source'])

    def test_a_skipped_unit_has_no_activity_key(self):
        (self.cases/'one.json').write_text(json.dumps({'name': 'one', 'prompt': '/x', 'requires': {'commands': ['missing']}, 'expect': {'regex': ['\\?']}}), encoding='utf-8')
        _, _, report = self.run_cases('--home', str(self.kit), '--only', 'one', '--activity', history=self.reader(lambda index: []))
        self.assertEqual(report['results'][0]['status'], 'SKIP')
        self.assertNotIn('activity', report['results'][0])


if __name__ == '__main__':
    unittest.main()
