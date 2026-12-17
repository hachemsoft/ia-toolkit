"""Codex 0.176 and later list skills by name only, without their description: the kit block says when to read the kit skills
whose name does not say what they do."""
import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from personal import write_personal  # noqa: E402
from presets import apply_as  # noqa: E402

MARK = 'Skills to read when the request fits'
VAGUE = ('analysis', 'grilling', 'investigation', 'mr', 'routing')


class CodexSkillHintsTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)

    def install(self, overrides=None, target='codex'):
        if overrides is not None:
            write_personal(self.home, overrides)
        with contextlib.redirect_stdout(io.StringIO()):
            apply_as('general', self.home, False, {'email': 't@example.org'}, target)

    def hints(self):
        """The line of the Codex block, or ''."""
        text = (self.home/'.codex/AGENTS.md').read_text(encoding='utf-8')
        return next((line for line in text.splitlines() if line.startswith(MARK)), '')

    def test_the_block_says_when_to_read_each_vague_skill(self):
        self.install()
        line = self.hints()
        for name in VAGUE:
            self.assertIn('`'+name+'`', line)
        self.assertIn('pull request', line)  # what a person says, where the name only says "mr"
        self.assertLessEqual(len(line), 500, 'paid in every Codex session')

    def test_a_skill_that_is_not_installed_is_not_named(self):
        self.install({'disabled_skills': ['mr']})
        line = self.hints()
        self.assertNotIn('`mr`', line)
        self.assertIn('`analysis`', line)

    def test_a_renamed_skill_is_named_as_installed(self):
        mine = self.home/'.codex/skills/mr/SKILL.md'
        mine.parent.mkdir(parents=True)
        mine.write_text('---\nname: mr\ndescription: mine\n---\nmine\n', encoding='utf-8')
        self.install()
        line = self.hints()
        self.assertIn('`ai-kit-mr`', line)
        self.assertNotIn('`mr`', line)

    def test_every_skill_named_can_be_started_by_the_model(self):
        self.install()
        for name in VAGUE:
            folder = self.home/'.codex/skills'/name
            self.assertTrue((folder/'SKILL.md').is_file(), name)
            self.assertFalse((folder/'agents/openai.yaml').exists(), name+' is on command only')

    def test_the_other_clis_do_not_get_the_line(self):
        self.install(target='all')
        self.assertTrue(self.hints())
        for path in self.home.rglob('*.md'):
            if '.codex' not in path.parts:
                self.assertNotIn(MARK, path.read_text(encoding='utf-8'), str(path))


if __name__ == '__main__':
    unittest.main()
