import contextlib, io, json, tempfile, unittest
from pathlib import Path
from installer.cli import doctor, selected_commands
from installer.resolve import skill_catalog
from installer.core import load_commands, KitError, read_json, ROOT
from personal import write_personal  # noqa: E402
from presets import apply_as  # noqa: E402
class CommandTests(unittest.TestCase):
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.home=Path(self.temp.name)
 def run_kit(self,role='data-analyst'):
  with contextlib.redirect_stdout(io.StringIO()):apply_as(role,self.home)
 def overrides(self,v):
  write_personal(self.home,v)
 def cmd(self,name):return self.home/'.gemini/commands'/(name+'.toml')
 def test_manifest_consistent(self):
  catalog=skill_catalog(ROOT);names=set()
  for c in load_commands():
   self.assertIn(c['category'],('workflow','tool'));self.assertNotIn(c['name'],names);names.add(c['name'])
   for s in c['skills']:self.assertIn(s,catalog,c['name']);self.assertNotIn('replaced_by',catalog[s])
   self.assertIn('{{args}}',c['prompt'],c['name']);self.assertTrue(c['description']);self.assertLess(len(c['prompt']),4200 if c['name']=='build' else 4000,c['name'])  # 4.23.3: /build carries the one-line contract rule
   if c['category']=='workflow':self.assertIn('stage',c)
  for c in load_commands():
   for s in c['skills']:self.assertIn(c['skills'][0],catalog)
  builtin={'plan','init','help','memory','skills','commands','agents','mcp','clear','compress','chat','tools','settings','stats','quit','auth','about','bug','copy','directory','docs','editor','extensions','hooks','ide','model','permissions','policies','privacy','restore','resume','rewind','setup-github','shells','terminal-setup','theme','upgrade','vim'}
  self.assertFalse(names&builtin,names&builtin)
  # a name another CLI took for a command of its own, with another effect (commit, push, pull request): never a kit command.
  self.assertFalse(names&{'ship'},'a kit command is named like a built-in command of a CLI')
 def test_no_installed_text_names_the_old_ship_command(self):
  # /ship became /deliver (4.25.0): what is installed, the generated workflows and the README name no /ship.
  files=[ROOT/'README.md']+[p for d in ('commands','skills','agents','templates','context','workflows') for p in sorted((ROOT/d).rglob('*.md'))]
  self.assertEqual([p.relative_to(ROOT).as_posix() for p in files if '/ship' in p.read_text(encoding='utf-8')],[])
 def test_catalog_categories(self):
  for k,v in skill_catalog(ROOT).items():
   if 'replaced_by' not in v:self.assertIn(v['category'],('workflow','tool','domain','reference','setup'),k)
 def test_commands_installed_per_profile(self):
  self.run_kit();self.assertTrue(self.cmd('intent').exists());self.assertTrue(self.cmd('learn').exists());self.assertFalse(self.cmd('ask').exists());self.assertTrue(self.cmd('review').exists());self.assertTrue(self.cmd('spec').exists());self.assertFalse(self.cmd('design').exists());self.assertFalse(self.cmd('triage').exists())
  # the Core default commands for everyone (the analyst role adds none of its own).
  self.assertEqual(sorted(p.stem for p in (self.home/'.gemini/commands').glob('*.toml')),['build','deliver','diagnose','explain','friction','guide','intent','learn','me','research','retro','review','spec','test'])
  self.assertIn('.gemini/commands/intent.toml',read_json(self.home/'.ai-kit/state.json')['files'])
  self.run_kit('data-developer');self.assertTrue(self.cmd('design').exists());self.assertTrue(self.cmd('triage').exists());self.assertTrue(self.cmd('review').exists());self.assertFalse(self.cmd('ask').exists())
 def test_command_removed_when_skill_disabled(self):
  self.run_kit();self.assertTrue(self.cmd('learn').exists());self.overrides({'disabled_skills':['teach']});self.run_kit();self.assertFalse(self.cmd('learn').exists());self.assertTrue(self.cmd('intent').exists())
 def test_personal_command_kept_and_the_kits_renamed(self):
  # 0.36: a command of the person's with a kit command's name no longer stops the installation; the kit's takes the prefix.
  p=self.cmd('intent');p.parent.mkdir(parents=True);p.write_text('prompt = "mine"\n',encoding='utf-8')
  self.run_kit()
  self.assertEqual(p.read_text(encoding='utf-8'),'prompt = "mine"\n');self.assertTrue(self.cmd('ai-kit-intent').is_file())
 def test_modified_command_blocks(self):
  self.run_kit();self.cmd('deliver').write_text('prompt = "edited"\n',encoding='utf-8')
  with self.assertRaises(KitError):self.run_kit('data-developer')
 def test_selected_commands_requires_all_skills(self):
  m=[{'name':'x','category':'tool','skills':['a','b']},{'name':'y','category':'tool','skills':['a']},{'name':'z','category':'tool','skills':['a']}]
  self.assertEqual([c['name'] for c in selected_commands(['a'],m)],['y','z']);self.assertEqual([c['name'] for c in selected_commands(['a'],m,['z'])],['z'])
 def test_doctor_reports_commands_and_weight(self):
  self.run_kit();out=io.StringIO()
  with contextlib.redirect_stdout(out):doctor(self.home)
  text=out.getvalue();self.assertEqual([line for line in text.splitlines() if line.startswith('[Check]') and 'PATH' not in line and 'approved in Codex' not in line],[],text);self.assertIn('[OK] Command /intent: skills present',text);self.assertIn('skill descriptions injected',text);self.assertIn('[OK] .gemini/commands/intent.toml',text)
  (self.home/'.gemini/skills/teach/SKILL.md').unlink();sp=self.home/'.ai-kit/state.json';st=read_json(sp);del st['files']['.gemini/skills/teach/SKILL.md'];sp.write_text(json.dumps(st),encoding='utf-8')
  out=io.StringIO()
  with contextlib.redirect_stdout(out):doctor(self.home)
  self.assertIn('[Check] Command /learn: skills present (missing teach)',out.getvalue())
 def test_doctor_detects_agents_alias_shadowing(self):
  self.run_kit();(self.home/'.agents/skills/tdd').mkdir(parents=True);(self.home/'.agents/skills/tdd/SKILL.md').write_text('---\nname: tdd\ndescription: mine\n---\n',encoding='utf-8')
  out=io.StringIO()
  with contextlib.redirect_stdout(out):code=doctor(self.home)
  self.assertEqual(code,1);self.assertIn('[Check] No kit skill shadowed by a copy in ~/.agents/skills (shadowed: tdd)',out.getvalue())
 def test_templates_installed_with_init_skill(self):
  self.run_kit();base=self.home/'.gemini/skills/init-project-context/templates'
  for n in ('intent.md','spec.md','plan.md','REVIEW.md','AGENTS.md','GLOSSARY.md'):self.assertTrue((base/n).is_file(),n)
  self.assertIn('## Verifying your work',(base/'AGENTS.md').read_text(encoding='utf-8'));self.assertIn('never removes a pass',(base/'REVIEW.md').read_text(encoding='utf-8'))
if __name__=='__main__':unittest.main()
