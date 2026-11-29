"""The summary of a campaign report: rates per configuration and per task, with what is unknown said as unknown. No model call."""
import contextlib
import importlib.util
import io
import json
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('evals_aggregate', ROOT/'evals/aggregate.py')
aggregate = importlib.util.module_from_spec(spec)
if (ROOT/'evals/aggregate.py').is_file():
    spec.loader.exec_module(aggregate)


def unit(config, name, status, repetition=1, tokens=100, duration=10.0, attempts=1):
    return {'config': config, 'name': name, 'status': status, 'repetition': repetition, 'tokens': tokens, 'duration_s': duration,
            'attempts': attempts, 'corpus': 'natural', 'failures': [] if status == 'OK' else ['x']}


def report(results, **meta):
    return {'meta': {'cli': 'codex', 'cli_version': '1.0', 'model': 'some-model', 'model_pinned': True, 'seed': 7, 'repeat': 3,
                     'simulated': False, **meta}, 'results': results}


class AggregateTests(unittest.TestCase):
    def setUp(self):
        self.assertTrue((ROOT/'evals/aggregate.py').is_file(), 'evals/aggregate.py does not exist yet')

    def test_the_wilson_interval_of_known_counts(self):
        low, high = aggregate.wilson(8, 10)
        self.assertAlmostEqual(low, 0.4902, places=3)
        self.assertAlmostEqual(high, 0.9433, places=3)
        self.assertEqual(aggregate.wilson(0, 5)[0], 0.0)
        self.assertEqual(aggregate.wilson(5, 5)[1], 1.0)
        self.assertIsNone(aggregate.wilson(0, 0))

    def test_each_configuration_gets_its_counts_and_its_rate(self):
        results = ([unit('native', 'a', 'OK', r) for r in (1, 2, 3)] + [unit('native', 'b', 'FAIL', r) for r in (1, 2, 3)]
                   + [unit('full', 'a', 'OK', r) for r in (1, 2, 3)] + [unit('full', 'b', 'OK', 1), unit('full', 'b', 'OK', 2), unit('full', 'b', 'FAIL', 3)])
        summary = aggregate.summarize(report(results))
        native, full = summary['configs']['native'], summary['configs']['full']
        self.assertEqual((native['ok'], native['fail'], native['error'], native['skip']), (3, 3, 0, 0))
        self.assertEqual(native['rate'], 0.5)
        self.assertAlmostEqual(full['rate'], 5 / 6)
        self.assertEqual([round(x, 3) for x in native['interval']], [round(x, 3) for x in aggregate.wilson(3, 6)])
        self.assertEqual(list(summary['configs']), ['native', 'full'])  # the order of the report, not the alphabet

    def test_errors_are_shown_both_left_out_and_counted_as_failures(self):
        results = [unit('full', 'a', 'OK'), unit('full', 'b', 'OK'), unit('full', 'c', 'FAIL'), unit('full', 'd', 'ERROR')]
        full = aggregate.summarize(report(results))['configs']['full']
        self.assertAlmostEqual(full['rate'], 2 / 3)          # behaviour units only
        self.assertAlmostEqual(full['strict_rate'], 2 / 4)   # an error counted as a failure
        self.assertAlmostEqual(full['error_rate'], 1 / 4)

    def test_a_configuration_with_too_many_errors_is_not_judged(self):
        results = [unit('full', n, 'OK') for n in 'abcdefgh'] + [unit('full', 'i', 'ERROR'), unit('full', 'j', 'ERROR')]
        self.assertFalse(aggregate.summarize(report(results))['configs']['full']['judged'])  # 20 % of errors, over the 10 % limit
        results = [unit('full', n, 'OK') for n in 'abcdefghi'] + [unit('full', 'j', 'ERROR')]
        self.assertTrue(aggregate.summarize(report(results))['configs']['full']['judged'])

    def test_skipped_units_count_nowhere_but_are_reported(self):
        results = [unit('native', 'a', 'SKIP'), unit('native', 'b', 'OK')]
        native = aggregate.summarize(report(results))['configs']['native']
        self.assertEqual((native['skip'], native['rate']), (1, 1.0))

    def test_each_task_gets_its_pass_count_per_configuration_and_unstable_ones_are_named(self):
        results = ([unit('native', 'a', s, r) for r, s in enumerate(('OK', 'FAIL', 'OK'), 1)]
                   + [unit('full', 'a', 'OK', r) for r in (1, 2, 3)] + [unit('native', 'b', 'FAIL', r) for r in (1, 2, 3)])
        summary = aggregate.summarize(report(results))
        self.assertEqual(summary['tasks']['a'], {'native': [2, 3], 'full': [3, 3]})
        self.assertEqual(summary['tasks']['b'], {'native': [0, 3]})
        self.assertEqual(summary['unstable'], [['native', 'a']])

    def test_the_median_of_tokens_and_duration_and_the_tokens_of_every_attempt(self):
        results = [unit('full', 'a', 'OK', tokens=100, duration=10.0), unit('full', 'b', 'OK', tokens=300, duration=50.0), unit('full', 'c', 'FAIL', tokens=200, duration=20.0)]
        full = aggregate.summarize(report(results))['configs']['full']
        self.assertEqual((full['median_tokens'], full['median_duration_s'], full['total_tokens']), (200, 20.0, 600))
        self.assertEqual(full['tokens_per_success'], 300)  # failed units are in the bill: 600 tokens for 2 successes

    def test_tokens_are_unknown_as_soon_as_one_unit_has_no_figure(self):
        results = [unit('full', 'a', 'OK', tokens=100), unit('full', 'b', 'OK', tokens=None)]
        full = aggregate.summarize(report(results))['configs']['full']
        self.assertIsNone(full['median_tokens'])
        self.assertIsNone(full['total_tokens'])
        self.assertIsNone(full['tokens_per_success'])
        self.assertEqual(full['units_without_tokens'], 1)

    def test_no_success_gives_no_cost_per_success(self):
        full = aggregate.summarize(report([unit('full', 'a', 'FAIL')]))['configs']['full']
        self.assertIsNone(full['tokens_per_success'])

    def test_a_report_of_one_home_is_one_unnamed_configuration(self):
        results = [{k: v for k, v in unit('x', 'a', 'OK', r).items() if k != 'config'} for r in (1, 2)]
        summary = aggregate.summarize(report(results))
        self.assertEqual(list(summary['configs']), ['-'])
        self.assertEqual(summary['configs']['-']['ok'], 2)

    def run_main(self, data, *options):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'campaign.json'
            path.write_text(json.dumps(data), encoding='utf-8')
            out = io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
                code = aggregate.main([str(path), *[o.replace('TMP', tmp) for o in options]])
            written = json.loads((Path(tmp)/'summary.json').read_text(encoding='utf-8')) if (Path(tmp)/'summary.json').exists() else None
        return code, out.getvalue(), written

    def test_the_page_says_what_was_run_and_what_is_unknown(self):
        results = [unit('native', 'a', 'OK', tokens=None), unit('full', 'a', 'OK', tokens=None), unit('full', 'b', 'ERROR', tokens=None)]
        code, out, _ = self.run_main(report(results))
        self.assertEqual(code, 0, out)
        self.assertIn('codex 1.0', out)
        self.assertIn('some-model', out)
        self.assertIn('seed 7', out)
        self.assertIn('| native |', out)
        self.assertIn('unavailable', out)   # tokens: no figure, said so
        self.assertIn('not judged', out)    # full: one error in two units
        self.assertNotIn('None', out)

    def test_a_simulated_report_is_marked_and_an_unpinned_model_is_warned(self):
        code, out, _ = self.run_main(report([unit('full', 'a', 'OK')], simulated=True, model='CLI default', model_pinned=False))
        self.assertIn('simulated, not a measure', out)
        self.assertIn('Warning', out)

    def test_the_summary_can_be_written_as_json_without_any_answer(self):
        results = [dict(unit('full', 'a', 'OK'), output='the whole answer of the agent')]
        code, out, written = self.run_main(report(results), '--json', 'TMP/summary.json')
        self.assertEqual(written['configs']['full']['ok'], 1)
        self.assertEqual(written['meta']['seed'], 7)
        self.assertNotIn('the whole answer', json.dumps(written))

    def test_a_report_without_results_or_a_missing_file_is_refused(self):
        self.assertEqual(self.run_main({'meta': {}, 'results': []})[0], 2)
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(aggregate.main(['/nowhere/campaign.json']), 2)
            self.assertEqual(aggregate.main([]), 2)


if __name__ == '__main__':
    unittest.main()
