"""Tokens of a case: every turn counts, and a missing figure is reported as missing, never as a partial total. No model is called."""
import json
import sys
import unittest

import test_evals_runner as base

FOOTER = '\ntokens used\n'


@unittest.skipIf(sys.platform == 'win32', 'the stand-in is a script with a shebang')
class TurnTokensTests(unittest.TestCase):
    setUp = base.MultiTurnTests.setUp
    case = base.MultiTurnTests.case
    run_cases = base.MultiTurnTests.run_cases

    def three_turns(self):
        self.case([{'prompt': 'Go on.', 'expect': {'contains': ['done']}}, {'prompt': 'And the tests?', 'expect': {'contains': ['passed']}}])

    def test_the_tokens_of_a_case_are_the_sum_of_its_turns(self):
        self.three_turns()
        code, out, report = self.run_cases('codex', STAND_IN_ANSWERS='Which discount?' + FOOTER + '100||done' + FOOTER + '1,250||3 passed' + FOOTER + '50')
        self.assertEqual(code, 0, out)
        result = report['results'][0]
        self.assertEqual(result['turns_tokens'], [100, 1250, 50])
        self.assertEqual(result['tokens'], 1400)
        self.assertIn('1400 tokens', out)

    def test_a_turn_without_a_figure_makes_the_total_unknown(self):
        self.three_turns()
        code, out, report = self.run_cases('codex', STAND_IN_ANSWERS='Which discount?' + FOOTER + '100||done||3 passed' + FOOTER + '50')
        self.assertEqual(code, 0, out)
        result = report['results'][0]
        self.assertEqual(result['turns_tokens'], [100, None, 50])
        self.assertIsNone(result['tokens'])
        self.assertNotIn('tokens', next(line for line in out.splitlines() if line.startswith('[OK]')))

    def test_a_case_stopped_at_a_failing_turn_counts_the_turns_it_ran(self):
        self.three_turns()
        code, out, report = self.run_cases('codex', STAND_IN_ANSWERS='Which discount?' + FOOTER + '100||not yet' + FOOTER + '250||3 passed' + FOOTER + '50')
        result = report['results'][0]
        self.assertEqual(result['status'], 'FAIL')
        self.assertEqual(result['turns_tokens'], [100, 250])
        self.assertEqual(result['tokens'], 350)


@unittest.skipIf(sys.platform == 'win32', 'the stand-in is a script with a shebang')
class AttemptTokensTests(unittest.TestCase):
    setUp = base.RunnerTests.setUp
    case = base.RunnerTests.case
    run_cases = base.RunnerTests.run_cases

    def report(self, *args, **env):
        self.run_cases('--stand-in', str(self.stand_in), *args, **env)
        return json.loads((self.base/'r.json').read_text(encoding='utf-8'))

    def test_a_case_with_one_turn_reports_its_figure_as_before(self):
        self.case()
        result = self.report(STAND_IN_STDERR='tokens used\n7 615\n')['results'][0]
        self.assertEqual(result['tokens'], 7615)
        self.assertNotIn('turns_tokens', result)

    def test_a_cli_that_prints_no_figure_reports_none(self):
        self.case()
        self.assertIsNone(self.report()['results'][0]['tokens'])

    def test_each_attempt_of_a_retried_case_keeps_its_own_tokens(self):
        self.case()
        result = self.report('--retries', '1', STAND_IN_CODE='1', STAND_IN_STDERR='tokens used\n40\n')['results'][0]
        self.assertEqual([a['tokens'] for a in result['attempt_results']], [40, 40])
        self.assertEqual(result['tokens'], 40)  # the attempt that was judged; the bill is the sum of the attempts


if __name__ == '__main__':
    unittest.main()
