"""A case of several turns may say when the work is done ("done": criteria the runner reads in the copy). The later turns
are the answers of a person who is still needed: once the work is done they are not sent, so an agent that finishes
in one turn is not billed for turns it did not need. A case not done after its last turn fails. No model is called."""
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

# Stand-in CLI: counts its calls and writes result.txt at the call number STAND_IN_DONE_AT (never, when unset).
STAND_IN = '''import os, sys
from pathlib import Path
if sys.argv[1:2] == ['--version']:
    print('9.9.9-stand-in'); raise SystemExit(0)
log = Path(os.environ['STAND_IN_LOG'])
calls = len(log.read_text(encoding='utf-8').splitlines()) + 1 if log.exists() else 1
with open(log, 'a', encoding='utf-8') as handle:
    handle.write('call\\n')
if str(calls) == os.environ.get('STAND_IN_DONE_AT'):
    Path('result.txt').write_text('Authorization: Bearer from the environment', encoding='utf-8')
print('Shall I go on?')
'''


@unittest.skipIf(sys.platform == 'win32', 'the stand-in is a script with a shebang')
class DoneTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        self.stand_in = self.base/'cli'
        self.stand_in.write_text('#!'+sys.executable+'\n'+STAND_IN, encoding='utf-8')
        self.stand_in.chmod(0o755)
        self.log = self.base/'calls.log'
        self.home = self.base/'home'
        self.home.mkdir()
        self.cases = self.base/'cases'
        self.cases.mkdir()
        env = {k: v for k, v in os.environ.items() if k != 'AI_KIT_NO_LIVE'}
        env['STAND_IN_LOG'] = str(self.log)
        patcher = mock.patch.dict(os.environ, env, clear=True)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.write_case(done={'file_regex': {'result.txt': ['Authorization']}})

    def write_case(self, **extra):
        case = {'name': 'three-turns', 'prompt': 'Send the key as a Bearer token', 'expect': {'regex': ['\\?']},
                'turns': [{'prompt': 'Your call. Go ahead.', 'expect': {'regex': ['\\?']}},
                          {'prompt': 'Approved. Go ahead.', 'expect': {'regex': ['\\?']}}], **extra}
        (self.cases/'three-turns.json').write_text(json.dumps(case), encoding='utf-8')

    def run_cases(self, *args, **env):
        out = io.StringIO()
        with mock.patch.dict(os.environ, env), contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            try:
                code = evals_run.main(['--cases', str(self.cases), '--home', str(self.home), '--report', str(self.base/'r.json'), '--cli', 'claude',
                                       '--stand-in', str(self.stand_in), '--retries', '0', *args])
            except SystemExit as stop:  # a refused case stops the run with its reason, before any call
                code = 2 if isinstance(stop.code, str) else stop.code
                out.write(str(stop.code))
        report = json.loads((self.base/'r.json').read_text(encoding='utf-8')) if (self.base/'r.json').exists() else None
        return code, out.getvalue(), report

    def calls(self):
        return len(self.log.read_text(encoding='utf-8').splitlines()) if self.log.exists() else 0

    def test_work_done_at_the_first_turn_sends_no_other_turn(self):
        code, out, report = self.run_cases(STAND_IN_DONE_AT='1')
        result = report['results'][0]
        self.assertEqual((result['status'], result['turns'], self.calls()), ('OK', 1, 1), out)

    def test_work_done_at_the_second_turn_sends_two_turns_of_three(self):
        _, out, report = self.run_cases(STAND_IN_DONE_AT='2')
        result = report['results'][0]
        self.assertEqual((result['status'], result['turns'], self.calls()), ('OK', 2, 2), out)

    def test_work_not_done_after_the_last_turn_fails_and_says_what_is_missing(self):
        _, out, report = self.run_cases()
        result = report['results'][0]
        self.assertEqual((result['status'], result['turns'], self.calls()), ('FAIL', 3, 3), out)
        self.assertIn('not done after 3 turns', result['failures'][0])
        self.assertIn('result.txt', result['failures'][0])

    def test_a_turn_that_fails_its_own_criteria_still_stops_the_case(self):
        self.write_case(done={'file_regex': {'result.txt': ['Authorization']}}, expect={'contains': ['never said']})
        _, _, report = self.run_cases(STAND_IN_DONE_AT='2')
        result = report['results'][0]
        self.assertEqual((result['status'], result['turns'], self.calls()), ('FAIL', 1, 1))

    def test_without_done_every_turn_is_sent_as_before(self):
        self.write_case()
        _, out, report = self.run_cases(STAND_IN_DONE_AT='1')
        result = report['results'][0]
        self.assertEqual((result['status'], result['turns'], self.calls()), ('OK', 3, 3), out)

    def test_done_takes_only_what_the_runner_reads_in_the_copy(self):
        # an answer criterion has no meaning here: "done" is asked of the files, after any turn
        self.write_case(done={'regex': ['\\?']})
        code, out, _ = self.run_cases(STAND_IN_DONE_AT='1')
        self.assertEqual((code, self.calls()), (2, 0), out)
        self.assertIn('done', out)

    def test_done_without_later_turns_is_refused(self):
        case = {'name': 'three-turns', 'prompt': 'x', 'expect': {'regex': ['\\?']}, 'done': {'files_present': ['result.txt']}}
        (self.cases/'three-turns.json').write_text(json.dumps(case), encoding='utf-8')
        code, out, _ = self.run_cases()
        self.assertEqual((code, self.calls()), (2, 0), out)


if __name__ == '__main__':
    unittest.main()
