"""Several turns on Antigravity CLI: a later turn continues the conversation of the turn before it, named by the id the
structured output gave (agy --conversation <id>, read in agy 1.5.20's --help and tried on one real three-turn exchange,
2026-11-30). The id comes from the structured output, so the runner resumes agy with --usage only. No model is called."""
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

# Stand-in CLI: a call without --conversation opens a new conversation (c-1, c-2...); with it, it answers in that one.
STAND_IN = '''import json, os, sys
if sys.argv[1:2] == ['--version']:
    print('9.9.9-stand-in'); raise SystemExit(0)
log = os.environ['STAND_IN_ARGV']
calls = [json.loads(line) for line in open(log, encoding='utf-8')] if os.path.exists(log) else []
with open(log, 'a', encoding='utf-8') as handle:
    handle.write(json.dumps(sys.argv[1:]) + '\\n')
if '--conversation' in sys.argv:
    conversation = sys.argv[sys.argv.index('--conversation') + 1]
    answer = 'Done in ' + conversation + '.'
else:
    conversation = 'c-' + str(1 + sum(1 for call in calls if '--conversation' not in call))
    answer = 'Which variable holds the key?'
record = {'status': 'SUCCESS', 'response': answer + '\\n', 'usage': {'input_tokens': 90, 'output_tokens': 10, 'total_tokens': 100}}
if not os.environ.get('STAND_IN_NO_ID'):
    record['conversation_id'] = conversation
print(json.dumps(record) if 'json' in sys.argv else answer)
'''


@unittest.skipIf(sys.platform == 'win32', 'the stand-in is a script with a shebang')
class ResumeAgyTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        self.stand_in = self.base/'cli'
        self.stand_in.write_text('#!'+sys.executable+'\n'+STAND_IN, encoding='utf-8')
        self.stand_in.chmod(0o755)
        self.home = self.base/'home'
        self.home.mkdir()
        self.cases = self.base/'cases'
        self.cases.mkdir()
        env = {k: v for k, v in os.environ.items() if k != 'AI_KIT_NO_LIVE'}
        env['STAND_IN_ARGV'] = str(self.base/'argv.log')
        patcher = mock.patch.dict(os.environ, env, clear=True)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.write_case()

    def write_case(self, **second):
        case = {'name': 'two-turns', 'prompt': 'Send the key as a Bearer token', 'expect': {'regex': ['\\?']},
                'turns': [{'prompt': 'Read it from PAYMENT_API_KEY. Go ahead.', 'expect': {'contains': ['Done in c-1']}, **second}]}
        (self.cases/'two-turns.json').write_text(json.dumps(case), encoding='utf-8')

    def run_cases(self, *args, cli='agy', **env):
        out = io.StringIO()
        with mock.patch.dict(os.environ, env), contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = evals_run.main(['--cases', str(self.cases), '--home', str(self.home), '--report', str(self.base/'r.json'), '--cli', cli, '--stand-in', str(self.stand_in), *args])
        report = json.loads((self.base/'r.json').read_text(encoding='utf-8')) if (self.base/'r.json').exists() else None
        return code, out.getvalue(), report

    def argv(self):
        path = self.base/'argv.log'
        return [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines()] if path.exists() else []

    def test_the_second_turn_continues_the_conversation_the_first_turn_opened(self):
        code, out, report = self.run_cases('--usage')
        self.assertEqual(code, 0, out)
        first, second = self.argv()
        self.assertNotIn('--conversation', first)
        self.assertEqual(second[second.index('--conversation') + 1], 'c-1')
        self.assertIn('Read it from PAYMENT_API_KEY. Go ahead.', second)
        self.assertIn('--sandbox', second)   # the later turn runs under the same restrictions as the first
        result = report['results'][0]
        self.assertEqual((result['status'], result['turns']), ('OK', 2), out)

    def test_the_tokens_of_both_turns_are_summed(self):
        _, _, report = self.run_cases('--usage')
        result = report['results'][0]
        self.assertEqual(result['tokens'], 200)
        self.assertEqual(result['turns_tokens'], [100, 100])

    def test_without_usage_the_case_is_skipped_and_the_reason_names_the_option(self):
        _, _, report = self.run_cases()
        result = report['results'][0]
        self.assertEqual(result['status'], 'SKIP')
        self.assertIn('--usage', result['failures'][0])
        self.assertEqual(self.argv(), [])  # nothing sent: a first turn alone would be billed for nothing

    def test_a_first_turn_without_a_conversation_id_stops_the_case_as_an_error(self):
        _, _, report = self.run_cases('--usage', '--retries', '0', STAND_IN_NO_ID='1')
        result = report['results'][0]
        self.assertEqual(result['status'], 'ERROR')
        self.assertIn('conversation', result['failures'][0])
        self.assertEqual(len(self.argv()), 1)  # the second turn is not sent into another conversation

    def test_a_turn_that_asks_for_a_new_session_does_not_continue(self):
        self.write_case(new_session=True, expect={'regex': ['\\?']})
        code, out, _ = self.run_cases('--usage')
        self.assertEqual(code, 0, out)
        self.assertNotIn('--conversation', self.argv()[1])

    def test_a_cli_the_runner_does_not_resume_is_still_skipped(self):
        _, _, report = self.run_cases(cli='gemini')
        self.assertEqual(report['results'][0]['status'], 'SKIP')
        self.assertIn('gemini', report['results'][0]['failures'][0])


if __name__ == '__main__':
    unittest.main()
