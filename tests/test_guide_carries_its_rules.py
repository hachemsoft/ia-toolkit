"""4.30.0, audit item R13: /guide answers from its own routing rules and no longer loads the routing skill (about 987
tokens per /guide); the routing skill stays installed for plain requests such as "where do I start"."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class GuideCarriesItsRulesTests(unittest.TestCase):

    def test_guide_loads_no_skill(self):
        guide = (ROOT/'commands/guide.md').read_text(encoding='utf-8')
        self.assertIn('skills: []', guide)
        self.assertNotIn('Activate the routing skill', guide)
        for words in ('Routing rules:', 'Propose only the commands listed under "Commands"', 'quick, standard or full'):
            self.assertIn(words, guide)

    def test_routing_stays_for_plain_requests(self):
        routing = (ROOT/'skills/internal/common/routing/SKILL.md').read_text(encoding='utf-8')
        self.assertIn('aikit-default: "true"', routing)


if __name__ == '__main__':
    unittest.main()
