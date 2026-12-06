import contextlib, io, sys, tempfile, unittest
from pathlib import Path
from installer.resolve import skill_catalog
from installer.core import load_commands, ROOT
sys.path.insert(0,str(ROOT/'evals'))
import run as evals_run
from presets import apply_as  # noqa: E402
from presets import PROFILES  # noqa: E402

class PlaybookTests(unittest.TestCase):
 def test_domain_skills_have_excuse_tables(self):
  catalog=skill_catalog(ROOT)
  for k,v in catalog.items():
   if v.get('category')=='domain':
    text=(ROOT/v['path']/'SKILL.md').read_text(encoding='utf-8');self.assertIn('## Rationalizations and rebuttals',text,k);self.assertGreaterEqual(text.count('\n| "'),3,k)
 def test_new_playbooks_in_profiles(self):
  a=PROFILES['data-analyst']['skills'];d=PROFILES['data-developer']['skills']
  for s in ('kpi-definition','incremental-replay','bigquery-cost-review','perimeter-brief'):self.assertIn(s,a)
  self.assertEqual(PROFILES['data-analyst']['commands'],['guide','intent','build','test','review','deliver','diagnose','learn','friction','me'])
  for s in ('incremental-replay','bigquery-cost-review','perimeter-brief'):self.assertIn(s,d)
 def test_doubter_installed_read_only(self):
  with tempfile.TemporaryDirectory() as tmp:
   home=Path(tmp)
   with contextlib.redirect_stdout(io.StringIO()):apply_as('data-developer',home)
   text=(home/'.gemini/agents/ai-kit-doubter.md').read_text(encoding='utf-8');header=text.split('---')[1]
   self.assertIn('tools: ["read_file", "grep_search"]',header);self.assertIn('unproven',text)
 def test_commands_stay_neutral_and_playbooks_carry_their_steps(self):
  # Commands name no domain: they send to the matching installed playbook, whose "In the kit commands" section holds the details.
  import re
  cmds={c['name']:c['prompt'] for c in load_commands()}
  for name in ('build','diagnose','intent','review','learn'):self.assertIn('"In the kit commands" section',cmds[name],name)
  domain=re.compile(r'(?i)\b(bigquery|kpi|incremental|terraform|kubernetes|helm|java)\b|dbt test|dbt build|kpi-definition|sql-review|dbt-model-change')
  for name,prompt in cmds.items():self.assertIsNone(domain.search(prompt),name)
  catalog=skill_catalog(ROOT)
  for skill in ('sql-review','dbt-model-change','bigquery-query-review','bigquery-cost-review','kpi-definition','incremental-replay','perimeter-brief','infra-change','code-change'):
   self.assertIn('## In the kit commands',(ROOT/catalog[skill]['path']/'SKILL.md').read_text(encoding='utf-8'),skill)
  self.assertIn('ai-kit-doubter',cmds['review']);self.assertIn('ai-kit-verifier',cmds['build'])

class EvalSuiteTests(unittest.TestCase):
 def test_cases_valid_and_reference_installed_commands(self):
  names={c['name'] for c in load_commands()};cases=evals_run.load_cases(ROOT/'evals/cases')
  self.assertGreaterEqual(len(cases),4)
  for case in cases:
   if case['prompt'].startswith('/'):self.assertIn(case['prompt'].split()[0][1:],names,case['name'])
   if case.get('cwd'):self.assertTrue((ROOT/'evals/fixtures'/case['cwd']).is_dir(),case['name'])
 def test_check_logic(self):
  self.assertEqual(evals_run.check('Start with /intent then /spec',{'contains':['/intent'],'not_contains':['grilling'],'regex':['/spec']}),[])
  self.assertEqual(len(evals_run.check('nothing',{'contains':['/intent'],'not_contains':['nothing'],'regex':['\\d']})),3)
 def test_api_errors_are_not_behaviour_failures(self):
  self.assertIn('API 402',evals_run.api_error(1,'...retryWithBackoff ... {\n  status: 402\n}\nAn unexpected critical error occurred'))
  self.assertIn('authentication',evals_run.api_error(1,'Please set an Auth method in your settings.json'))
  self.assertIn('Antigravity',evals_run.api_error(0,'jetski: no output produced — a tool required the "command" permission that headless mode cannot prompt for'))
  self.assertIn('Claude Code not signed in',evals_run.api_error(1,'Not logged in · Please run /login'))
  self.assertIn('Codex not signed in',evals_run.api_error(1,'Error: Not logged in. Run codex login'))
  self.assertIsNone(evals_run.api_error(0,'Start with /intent.'))
  self.assertIsNone(evals_run.api_error(0,'2026-11-01 16:35:10.505 xcodebuild[46213] DVTDeveloperPaths: error = Error Domain'))
 def test_dry_run_lists_cases(self):
  out=io.StringIO()
  with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(out):code=evals_run.main(['--dry-run','--home',str(tmp)])  # never the person's own home
  self.assertEqual(code,0);self.assertIn('guide-routes-to-commands',out.getvalue())
 def test_workflow_file_targets_evals(self):
  wf=(ROOT/'.github/workflows/agent-evals.yml').read_text(encoding='utf-8');self.assertIn('evals/run.py',wf);self.assertIn('GEMINI_API_KEY',wf)
if __name__=='__main__':unittest.main()
