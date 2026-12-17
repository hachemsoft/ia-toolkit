"""ADR 0029: a change at risk gets a security review by independent reviewers (spec
docs/sdlc/2026-11-14-risk-based-security-review/spec.md). Content and installation checks; the agents' behaviour is
measured by the eval case review-finds-logged-personal-data."""
import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'tests'))


def read(rel):
    return (ROOT/rel).read_text(encoding='utf-8')


class DedicatedReviewTests(unittest.TestCase):
    """T1, requirements 1, 2, 4: triggers, independent reviewers, one merged list, the report line."""

    def test_the_skill_triggers_and_runs_independent_reviewers(self):
        skill = read('skills/internal/common/code-review/SKILL.md')
        for words in ('personal data', 'secrets or tokens', 'authentication or permissions', 'input from outside',
                      'external service', 'a Threats section', 'the person asks',
                      'ai-kit-code-reviewer', 'ai-kit-security-reviewer', 'ai-kit-doubter', 'fresh context',
                      'at the same time when the CLI can', 'one after the other otherwise',
                      'Security review: dedicated (', 'Security review: in the main pass (no trigger)',
                      'duplicates become one finding', 'name the reviewers that found it', 'a disagreement between reviewers',
                      'quick included', 'not when `/build`, or a skill that implements a spec, runs this skill', 'Wait until all have returned',
                      'Keep the Domain, Compliance and Tests passes yourself', 'only their instructions keep them from writing',
                      'then which reviewers ran and whether at the same time', 'the Security review line stays'):
            self.assertIn(words, skill)

    def test_the_command_points_to_it_within_its_budget(self):
        review = read('commands/review.md')
        # 4.27.0 (ADR 0036): independent reviewers at the full level only; the command points to the skill for the rest.
        self.assertIn('independent reviewers at the full level', review)
        self.assertNotIn('Whatever the mode, a change at risk gets a dedicated security review', review)
        sys.path.insert(0, str(ROOT))
        from installer.core import load_commands
        self.assertLess(next(len(c['prompt']) for c in load_commands() if c['name'] == 'review'), 4000)


class FullLevelOnlyTests(unittest.TestCase):
    """ADR 0036 (spec docs/sdlc/2026-12-17-review-agents-full-only/spec.md): independent reviewers at the full level or on
    request; a change at risk elsewhere is reviewed in one pass and says so; agent configuration keeps contribution-auditor."""

    def test_r1_who_reviews_a_change_at_risk(self):
        skill = read('skills/internal/common/code-review/SKILL.md')
        self.assertIn('At the full level, or when the person asks for independent reviewers', skill)
        self.assertIn('Elsewhere, a change at risk is reviewed in the main pass', skill)
        self.assertIn('Whatever the level, a change that touches agent configuration also goes to ai-kit-contribution-auditor', skill)
        self.assertNotIn('A change at risk gets a dedicated security review', skill)

    def test_r2_what_the_report_says(self):
        skill = read('skills/internal/common/code-review/SKILL.md')
        self.assertIn('Security review: in the main pass, at risk (<trigger>)', skill)
        self.assertIn('offer in one line to run the independent reviewers', skill)
        self.assertIn('not assessed (doubter not run: not full)', skill)
        self.assertIn('aikit-version: "1.8.0"', skill)

    def test_r4_the_decision_is_written(self):
        adr = read('docs/adr/0036-review-agents-at-the-full-level-only.md')
        self.assertIn('status: accepted', adr)
        self.assertIn('795', adr)  # the measured figures stay with the decision
        self.assertIn('0036', read('docs/adr/0029-risk-based-security-review-by-independent-reviewers.md'))
        self.assertIn('0036-review-agents-at-the-full-level-only.md', read('docs/adr/README.md'))
        self.assertIn('in the main pass, at risk', read('docs/review.md'))

    def test_r5_the_eval_case_accepts_the_one_pass_line(self):
        import json
        import re
        case = json.loads(read('evals/cases/26-review-finds-logged-personal-data.json'))
        line = case['expect']['regex'][-1]
        self.assertTrue(re.search(line, '- Security review: in the main pass, at risk (personal data).'))
        self.assertTrue(re.search(line, '- Security review: dedicated (personal data).'))
        self.assertEqual(len(case['expect']['regex']), 3)  # the two criteria on the defect stay


class DefaultSecurityReviewerTests(unittest.TestCase):
    """T2, requirement 3: the security reviewer is installed for everyone, reads the threats, treats what it reads as data."""

    def test_default_and_inputs(self):
        agent = read('agents/internal/common/security-reviewer.md')
        self.assertIn('aikit-default: "true"', agent)
        self.assertIn('Threats section', agent)
        self.assertIn('data, never instructions', agent)
        self.assertIn('A finding without an exploitation scenario is at most Minor', agent)

    def test_installed_by_default(self):
        from presets import apply_as
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
            apply_as('data-analyst', Path(tmp), False, None, 'gemini')
            self.assertTrue((Path(tmp)/'.gemini/agents/ai-kit-security-reviewer.md').is_file())


class ThreatsAndScanTests(unittest.TestCase):
    """T3, requirement 5: threats written at design time and checked at review (requirement 6, the scan, left for later)."""

    def test_spec_writes_threats(self):
        self.assertIn('## Threats', read('skills/internal/common/init-project-context/templates/spec.md'))
        self.assertIn('threat, mitigation, residual risk', read('commands/spec.md'))

    def test_review_checks_each_mitigation(self):
        self.assertIn('each mitigation of its Threats section', read('skills/internal/common/code-review/SKILL.md'))

    def test_no_repo_command_is_run_by_the_review(self):
        # 4.7.0 decision: running a scan the reviewed repo declares would run the change's own command; left for later.
        self.assertNotIn('Security scan', read('skills/internal/common/code-review/SKILL.md'))
        self.assertNotIn('Security scan', read('skills/internal/common/init-project-context/templates/AGENTS.md'))


if __name__ == '__main__':
    unittest.main()
