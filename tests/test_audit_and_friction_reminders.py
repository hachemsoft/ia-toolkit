"""Frictions 269cda and bc62b8: an audit asked in plain words went to the CLI's own agent, because no installed skill
named it; /friction was not offered after two corrections, although the kit context asked for it."""
import re
import unittest
from pathlib import Path

from installer.core import load_commands

ROOT = Path(__file__).resolve().parents[1]
ANALYSIS = (ROOT/'skills/internal/common/analysis/SKILL.md').read_text(encoding='utf-8')


class AuditAndFrictionReminderTests(unittest.TestCase):
    def test_analysis_is_the_entry_for_an_audit(self):
        description = re.search(r'^description: "(.*)"$', ANALYSIS, re.M).group(1)
        for words in ('audit', 'assess', 'is it ready'):
            self.assertIn(words, description)
        self.assertIn('Not for: reviewing changes (code-review)', description)

    def test_analysis_prefers_the_kit_agents_and_names_the_next_command(self):
        body = ANALYSIS.split('\n---\n', 1)[1]
        self.assertIn("before the CLI's own research agent", body)
        for command in ('/intent', '/build', '/diagnose'):
            self.assertIn(command, body)

    def test_spec_and_build_recall_the_friction_offer(self):
        prompts = {c['name']: c['prompt'] for c in load_commands()}
        for name in ('spec', 'build'):
            with self.subTest(command=name):
                self.assertIn('the first time the person corrects you or asks again, offer /friction', prompts[name])
                self.assertIn('if your context has a Frictions rule', prompts[name])  # frictions = off stays off


if __name__ == '__main__':
    unittest.main()
