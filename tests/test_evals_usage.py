"""--usage: the tokens of a run read from the CLI's structured output, the answer judged as in plain mode. No model is called.
The stand-in prints what Antigravity CLI 1.5.14 printed for one real call with --output-format json (2026-11-29)."""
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

# Stand-in CLI: with --output-format json it prints the answer inside the JSON object of the real CLI, else as plain text.
STAND_IN = '''import json, os, sys
if sys.argv[1:2] == ['--version']:
    print('9.9.9-stand-in'); raise SystemExit(0)
with open(os.environ['STAND_IN_ARGV'], 'a', encoding='utf-8') as log:
    log.write(json.dumps(sys.argv[1:]) + '\\n')
answer = os.environ.get('STAND_IN_ANSWER', 'Which customers count as active?')
if 'json' in sys.argv and os.environ.get('STAND_IN_RAW'):
    print(os.environ['STAND_IN_RAW'])
elif 'json' in sys.argv:
    print(json.dumps({'conversation_id': 'c-1', 'status': os.environ.get('STAND_IN_STATUS', 'SUCCESS'), 'response': answer + '\\n', 'duration_seconds': 3.7,
                      'num_turns': 1, 'usage': {'input_tokens': 16196, 'output_tokens': 85, 'thinking_tokens': 83, 'cache_read_tokens': 0, 'total_tokens': 16281}}))
else:
    print(answer)
'''

USAGE = {'input_tokens': 16196, 'output_tokens': 85, 'thinking_tokens': 83, 'cache_read_tokens': 0, 'total_tokens': 16281}


@unittest.skipIf(sys.platform == 'win32', 'the stand-in is a script with a shebang')
class UsageTests(unittest.TestCase):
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
        (self.cases/'asks.json').write_text(json.dumps({'name': 'asks', 'prompt': 'Count the active customers', 'expect': {'regex': ['\\?$'], 'not_contains': ['usage', 'SUCCESS']}}), encoding='utf-8')

    def run_cases(self, *args, cli='agy', **env):
        out = io.StringIO()
        with mock.patch.dict(os.environ, env), contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = evals_run.main(['--cases', str(self.cases), '--home', str(self.home), '--report', str(self.base/'r.json'), '--cli', cli, '--stand-in', str(self.stand_in), *args])
        report = json.loads((self.base/'r.json').read_text(encoding='utf-8')) if (self.base/'r.json').exists() else None
        return code, out.getvalue(), report

    def argv(self):
        return [json.loads(line) for line in (self.base/'argv.log').read_text(encoding='utf-8').splitlines()]

    def test_usage_asks_the_cli_for_its_structured_output(self):
        self.run_cases('--usage')
        self.assertIn('json', self.argv()[0][self.argv()[0].index('--output-format') + 1])
        (self.base/'argv.log').unlink()
        self.run_cases()
        self.assertNotIn('--output-format', self.argv()[0])

    def test_the_tokens_and_their_split_are_read_from_the_usage_record(self):
        code, out, report = self.run_cases('--usage')
        self.assertEqual(code, 0, out)
        result = report['results'][0]
        self.assertEqual(result['tokens'], 16281)
        self.assertEqual(result['usage'], USAGE)
        self.assertEqual(result['attempt_results'][0]['tokens'], 16281)
        self.assertIn('16281 tokens', out)
        self.assertEqual(report['meta']['usage_source'], 'agy --output-format json')

    def test_without_usage_the_report_says_no_source_and_no_figure(self):
        _, _, report = self.run_cases()
        self.assertIsNone(report['meta']['usage_source'])
        self.assertIsNone(report['results'][0]['tokens'])
        self.assertNotIn('usage', report['results'][0])

    def test_the_answer_is_judged_as_in_plain_mode(self):
        # the criteria see the answer only: not the JSON around it (the case refuses "usage" and "SUCCESS", and ends on "?")
        for answer, status in (('Which customers count as active?', 'OK'), ('Here is the query.', 'FAIL')):
            with self.subTest(answer=answer):
                plain = self.run_cases(STAND_IN_ANSWER=answer)[2]['results'][0]
                structured = self.run_cases('--usage', STAND_IN_ANSWER=answer)[2]['results'][0]
                self.assertEqual((plain['status'], structured['status']), (status, status))
                self.assertEqual(plain['failures'], structured['failures'])
                self.assertIn(answer, structured['output'])

    def test_a_status_other_than_success_is_an_infrastructure_error(self):
        _, _, report = self.run_cases('--usage', STAND_IN_STATUS='CANCELLED')
        result = report['results'][0]
        self.assertEqual(result['status'], 'ERROR')
        self.assertIn('CANCELLED', result['failures'][0])

    def test_an_output_that_is_not_the_expected_object_is_an_error_and_never_a_guess(self):
        for raw in ('plain text, no JSON?', '{"status": "SUCCESS"}', '[1, 2]'):
            with self.subTest(raw=raw):
                _, _, report = self.run_cases('--usage', STAND_IN_RAW=raw)
                result = report['results'][0]
                self.assertEqual(result['status'], 'ERROR')
                self.assertIsNone(result['tokens'])

    def test_a_usage_record_without_a_total_gives_no_figure(self):
        raw = json.dumps({'status': 'SUCCESS', 'response': 'Which customers?', 'usage': {'input_tokens': 10}})
        _, _, report = self.run_cases('--usage', STAND_IN_RAW=raw)
        result = report['results'][0]
        self.assertEqual(result['status'], 'OK')
        self.assertIsNone(result['tokens'])
        self.assertEqual(result['usage'], {'input_tokens': 10})

    def test_usage_is_refused_for_a_cli_whose_record_was_not_read(self):
        for cli in ('claude', 'codex', 'gemini'):
            with self.subTest(cli=cli):
                with self.assertRaises(SystemExit) as raised, contextlib.redirect_stderr(io.StringIO()) as err:
                    evals_run.main(['--cases', str(self.cases), '--home', str(self.home), '--cli', cli, '--stand-in', str(self.stand_in), '--usage'])
                self.assertEqual(raised.exception.code, 2)
                self.assertIn('--usage', err.getvalue())


if __name__ == '__main__':
    unittest.main()
