import contextlib, io, json, os, subprocess, sys, tempfile, unittest
from pathlib import Path
from installer.core import KitError, read_json, load_commands, command_skill_text, ROOT
from installer.adapters.agy import AGY_PLUGIN
from unittest import mock
from personal import write_personal  # noqa: E402
from presets import apply_as  # noqa: E402
H=ROOT/'runtime/hooks'
def run_hook(script,payload,env=None):
 proc=subprocess.run([sys.executable,'-I',str(H/script.split()[0])]+script.split()[1:],input=json.dumps(payload),capture_output=True,text=True,encoding='utf-8',env={**os.environ,**(env or {})});return json.loads(proc.stdout or '{}')

class AgyAdapterTests(unittest.TestCase):
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.home=Path(self.temp.name)
 def run_kit(self,role='data-analyst',target='both'):
  with contextlib.redirect_stdout(io.StringIO()):apply_as(role,self.home,False,None,target)
 def overrides(self,v):
  write_personal(self.home,v)
 def plugin(self):return self.home/AGY_PLUGIN
 def test_agy_settings_and_permissions_never_touched(self):
  st=self.home/'.gemini/antigravity-cli/settings.json';st.parent.mkdir(parents=True);before='{"permissions": {"allow": ["command(ls)"]}}';st.write_text(before,encoding='utf-8')
  self.run_kit();self.assertEqual(st.read_text(encoding='utf-8'),before)
  other=self.home/'.gemini/antigravity-cli';self.assertEqual(sorted(x.name for x in other.iterdir()),['settings.json'])
 def test_plugin_generated(self):
  self.run_kit();p=self.plugin()
  self.assertEqual(read_json(p/'plugin.json')['name'],'ai-kit');rules=(p/'rules/AGENTS.md').read_text(encoding='utf-8')
  for n in ('00_kit','10_core','user'):self.assertIn('@['+n+']('+(self.home.resolve()/'.ai-kit/context').as_posix()+'/'+n.upper()+'.md)',rules)  # 4.24: the home the kit was installed in, ~ only for the person's own
  self.assertTrue((p/'agents/ai-kit-verifier.md').is_file());self.assertTrue((p/'agents/ai-kit-sql-reviewer.md').is_file())
  hooks=read_json(p/'hooks.json');self.assertEqual(hooks['ai-kit-shell-guard']['enabled'],False);self.assertEqual(hooks['ai-kit-shell-guard']['PreToolUse'][0]['matcher'],'run_command')
  self.assertFalse((p/'mcp_config.json').exists());self.assertIn('.gemini/config/plugins/ai-kit/plugin.json',read_json(self.home/'.ai-kit/state.json')['files'])
 def test_command_skills_only_when_no_homonym(self):
  self.run_kit('data-developer');base=self.plugin()/'skills'
  for n in ('intent','build','test','review','deliver','diagnose','learn','explain','spec','design','map'):self.assertTrue((base/n/'SKILL.md').is_file(),n)
  text=(base/'intent/SKILL.md').read_text(encoding='utf-8');self.assertTrue(text.startswith('---\nname: intent\ndescription: "Kit command /intent.'));self.assertNotIn('{{args}}',text);self.assertIn('grilling',text)  # 0.52.0: /intent chains grilling and domain-modeling directly
  # No skill shares a command's name any more: /retro and /triage are kit commands, their skills have their own names.
  self.assertIn('Kit command /retro',(base/'retro/SKILL.md').read_text(encoding='utf-8'));self.assertIn('Kit command /triage',(base/'triage/SKILL.md').read_text(encoding='utf-8'))
  shared=self.home/'.gemini/skills';self.assertTrue((shared/'retrospective/SKILL.md').is_file());self.assertTrue((shared/'ticket-sorting/SKILL.md').is_file())
  # Gemini reads the shared folder: no command skill there, or it would show every command twice.
  self.assertFalse((shared/'intent').exists());self.assertFalse((shared/'retro').exists())
 def test_analyst_gets_only_its_commands_as_skills(self):
  self.run_kit();base=self.plugin()/'skills';self.assertTrue((base/'intent/SKILL.md').is_file());self.assertTrue((base/'review/SKILL.md').is_file());self.assertFalse((base/'design').exists())  # spec is a Core default; design stays optional
 def test_gemini_only_target(self):
  self.run_kit(target='gemini');self.assertFalse(self.plugin().exists());self.assertFalse((self.home/'.gemini/skills/intent').exists())
 def test_switch_target_removes_plugin(self):
  self.run_kit();self.assertTrue(self.plugin().is_dir());self.run_kit(target='gemini');self.assertFalse((self.plugin()/'plugin.json').exists());self.assertFalse((self.home/'.gemini/skills/intent').exists())
 def test_hooks_enabled_and_mcp_in_plugin(self):
  core={'defaults':{'mcp':{'dbt':{'server':{'command':'dbt-mcp'}}}}}  # the Core's mcp/servers.toml
  self.overrides({'hooks':{'dbt-prod-guard':True},'mcp':{'dbt':True}})
  with mock.patch('installer.plan.core_settings',return_value=core):self.run_kit()
  self.assertTrue(read_json(self.plugin()/'hooks.json')['ai-kit-shell-guard']['enabled']);self.assertTrue(read_json(self.plugin()/'hooks.json')['ai-kit-shell-guard']['PreToolUse'][0]['hooks'][0]['command'].endswith(' dbt-prod-guard'));self.assertIn('ai-kit-dbt',read_json(self.plugin()/'mcp_config.json')['mcpServers'])
 def test_modified_plugin_file_blocks(self):
  self.run_kit();(self.plugin()/'rules/AGENTS.md').write_text('mine',encoding='utf-8')
  with self.assertRaises(KitError):self.run_kit('data-developer')
 def test_hook_scripts_accept_agy_payload(self):
  self.assertEqual(run_hook('shell-guard.py dbt-prod-guard',{'toolCall':{'name':'run_command','args':{'CommandLine':'dbt run --target prod'}},'workspacePaths':['/x']}).get('decision'),'deny')
  self.assertEqual(run_hook('shell-guard.py dbt-prod-guard',{'toolCall':{'name':'run_command','args':{'CommandLine':'dbt test -t dev'}}}),{'decision':'ask'})
  with tempfile.TemporaryDirectory() as tmp:
   # 4.8.0: a repo's CLI settings stay protected; its own protected paths are gone
   self.assertEqual(run_hook('protected-paths.py',{'toolCall':{'name':'write_to_file','args':{'TargetFile':tmp+'/.claude/settings.json'}},'workspacePaths':[tmp]}).get('decision'),'deny')
   self.assertEqual(run_hook('protected-paths.py',{'toolCall':{'name':'write_to_file','args':{'TargetFile':tmp+'/models/a.sql'}},'workspacePaths':[tmp]}),{'decision':'ask'})
 def test_command_skill_text_valid_frontmatter(self):
  for c in load_commands():
   text=command_skill_text(c);self.assertTrue(text.startswith('---\nname: '+c['name']+'\n'));self.assertIn('\n---\n',text)
if __name__=='__main__':unittest.main()
