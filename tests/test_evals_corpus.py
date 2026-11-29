"""Kinds of cases (plain requests, kit commands, regression) and fixtures kept outside the repository. No model is called."""
import contextlib
import io
import json
import sys
import unittest

import test_evals_campaign as campaign

evals_run = campaign.evals_run


@unittest.skipIf(sys.platform == 'win32', 'the stand-in is a script with a shebang')
class CorpusTests(unittest.TestCase):
    setUp = campaign.CampaignTests.setUp
    case = campaign.CampaignTests.case
    run_cases = campaign.CampaignTests.run_cases
    two_configs = campaign.CampaignTests.two_configs

    def refused(self, *options):
        with self.assertRaises(SystemExit) as raised, contextlib.redirect_stderr(io.StringIO()):
            evals_run.main(['--cases', str(self.cases), '--home', str(self.kit), '--stand-in', str(self.stand_in), *options])
        return str(raised.exception.code)

    # corpus: "natural" (a request as a person types it), "command" (a kit command), "regression" by default

    def test_a_natural_case_cannot_start_with_a_command_or_require_the_kit(self):
        for extra in ({'prompt': '/review this change'}, {'prompt': '$review this change'}, {'requires': {'commands': ['intent']}},
                      {'turns': [{'prompt': '/build go on', 'expect': {'regex': ['\\?']}}]}):
            with self.subTest(extra=extra):
                self.case('plain', corpus='natural', **extra)
                self.assertIn('natural', self.refused())
                self.assertIn('natural', self.refused('--dry-run'))

    def test_an_unknown_corpus_is_refused(self):
        self.case('plain', corpus='benchmark')
        self.assertIn('corpus', self.refused())

    def test_each_result_names_its_corpus(self):
        self.case('plain', corpus='natural')
        self.case('command', corpus='command', prompt='/intent active customers')
        self.case('old')
        _, _, report = self.run_cases('--home', str(self.kit))
        self.assertEqual({r['name']: r['corpus'] for r in report['results']}, {'plain': 'natural', 'command': 'command', 'old': 'regression'})

    def test_a_run_can_take_one_corpus_only(self):
        self.case('plain', corpus='natural')
        self.case('command', corpus='command', prompt='/intent active customers')
        self.case('old')
        _, _, report = self.run_cases('--home', str(self.kit), '--corpus', 'natural')
        self.assertEqual([r['name'] for r in report['results']], ['plain'])
        self.assertEqual(report['meta']['corpus'], 'natural')
        self.assertIsNone(self.run_cases('--home', str(self.kit))[2]['meta']['corpus'])

    def test_a_kit_command_is_not_sent_to_a_configuration_without_the_kit(self):
        self.case('command', corpus='command', prompt='/intent active customers')
        _, _, report = self.run_cases(*self.two_configs(), '--seed', '7')
        by_config = {r['config']: r for r in report['results']}
        self.assertEqual((by_config['native']['status'], by_config['full']['status']), ('SKIP', 'OK'))
        self.assertIn('kit command', ' '.join(by_config['native']['failures']))

    def test_a_natural_case_runs_in_every_configuration(self):
        self.case('plain', corpus='natural')
        _, _, report = self.run_cases(*self.two_configs(), '--seed', '7')
        self.assertEqual({r['config']: r['status'] for r in report['results']}, {'native': 'OK', 'full': 'OK'})

    def test_baseline_still_sends_every_case_as_recorded_campaigns_did(self):
        self.case('command', corpus='command', prompt='/intent active customers', requires={'commands': ['intent']})
        _, _, report = self.run_cases('--home', str(self.bare), '--baseline')
        self.assertEqual(report['results'][0]['status'], 'OK')

    # --fixtures: a corpus kept outside the repository brings its own fixtures

    def outside_fixture(self):
        fixtures = self.base/'elsewhere'
        (fixtures/'shop/src').mkdir(parents=True)
        (fixtures/'shop/src/marker.txt').write_text('x', encoding='utf-8')
        return fixtures

    def test_a_case_finds_its_fixture_in_the_folder_given(self):
        fixtures = self.outside_fixture()
        self.case('plain', cwd='shop', expect={'regex': ['\\?'], 'files_present': ['src/marker.txt']})
        code, out, report = self.run_cases('--home', str(self.kit), '--fixtures', str(fixtures))
        self.assertEqual(code, 0, out)
        self.assertEqual(report['results'][0]['fixture_sha256'], evals_run.tree_digest(fixtures/'shop'))
        self.assertNotIn(str(fixtures), json.dumps(report))

    def test_a_fixture_that_is_not_there_stops_the_run_before_any_call(self):
        self.case('plain', cwd='shop')
        (self.base/'empty').mkdir()
        code, out, report = self.run_cases('--home', str(self.kit), '--fixtures', str(self.base/'empty'))
        self.assertEqual(code, 2)
        self.assertIn('shop', out)
        self.assertIsNone(report)

    def test_a_fixture_path_that_climbs_out_of_the_folder_is_refused(self):
        self.outside_fixture()
        for cwd in ('../elsewhere/shop', str(self.base/'elsewhere/shop')):
            with self.subTest(cwd=cwd):
                self.case('plain', cwd=cwd)
                self.assertIn('cwd', self.refused('--fixtures', str(self.base/'cases')))


if __name__ == '__main__':
    unittest.main()
