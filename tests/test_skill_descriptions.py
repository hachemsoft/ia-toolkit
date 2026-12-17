"""4.28.0, audit item R6: five skill descriptions say what each skill does and send overlapping requests to the right one."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def description(rel):
    text = (ROOT/'skills/internal'/rel/'SKILL.md').read_text(encoding='utf-8')
    return re.search(r'^description: "(.*)"$', text, re.M).group(1)


class SkillDescriptionTests(unittest.TestCase):

    def test_the_two_bigquery_skills_point_to_each_other(self):
        cost, query = description('analytics/bigquery-cost-review'), description('analytics/bigquery-query-review')
        self.assertIn('Not for: a slow query (bigquery-query-review)', cost)
        self.assertIn('Not for: its bill (bigquery-cost-review)', query)
        self.assertNotIn('expensive', query)  # a cost request goes to the cost review

    def test_mr_names_pull_requests_and_deliver(self):
        mr = description('common/mr')
        for words in ('merge request or pull request', 'PR', '/deliver'):
            self.assertIn(words, mr)

    def test_explain_skills_say_what_they_do(self):
        self.assertTrue(description('common/wait-what').startswith('Re-pitch the last message in simple words.'))
        self.assertTrue(description('common/zoom-out').startswith('Map a code area one level of abstraction up'))
        for rel in ('common/wait-what', 'common/zoom-out'):
            self.assertIn('/explain', description(rel))
            self.assertIn('do not activate on your own', description(rel))


if __name__ == '__main__':
    unittest.main()
