"""4.29.0, audit item R11: /explain carries what zoom-out and wait-what said, so the two skills no longer cost a
description in every session; the analysis skill stays for questions about the project."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class ExplainCarriesItsSkillsTests(unittest.TestCase):

    def test_the_two_skills_are_gone(self):
        for name in ('zoom-out', 'wait-what'):
            self.assertFalse((ROOT/'skills/internal/common'/name).exists(), name)

    def test_explain_says_it_itself(self):
        explain = (ROOT/'commands/explain.md').read_text(encoding='utf-8')
        self.assertIn('skills: [analysis]', explain)
        for words in ('go up one layer of abstraction', 'their callers and dependencies', 'ASD-STE100 Simplified Technical English',
                      'GLOSSARY-MAP.md', 'activate the analysis skill'):
            self.assertIn(words, explain)

    def test_no_installed_text_names_them(self):
        for folder in ('commands', 'skills', 'templates', 'context', 'agents'):
            for path in (ROOT/folder).rglob('*.md'):
                text = path.read_text(encoding='utf-8')
                for name in ('zoom-out', 'wait-what'):
                    self.assertNotIn(name, text, path.relative_to(ROOT).as_posix())


if __name__ == '__main__':
    unittest.main()
