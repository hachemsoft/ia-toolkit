"""Replays evaluation cases against a coding CLI in non-interactive mode and checks deterministic criteria.

Every real run calls the model once per case and is billed by the provider: it needs --confirm-paid-run, and
AI_KIT_NO_LIVE=1 refuses it. Without a model: --dry-run lists the cases and checks their preconditions;
--stand-in PATH replays them against a stand-in executable (tests of the runner itself).

Usage: python3 evals/run.py [--home DIR | --config LABEL=HOME ...] [--repeat N] [--seed S] [--corpus NAME] [--fixtures DIR] [--usage] [--activity] [--cases evals/cases] [--only name] [--dry-run] [--report path.json] [--baseline]
       [--cli gemini|agy|codex|claude] [--model NAME] [--approval-mode MODE] [--timeout S] [--retries N] [--confirm-paid-run | --stand-in PATH]
Each case is a JSON file: {"name", "prompt", "corpus" ("natural": a request in plain words, never a command, no requires; "command": a kit command,
skipped in a --config home without the kit; "regression" by default), "cwd" (fixture relative to evals/fixtures or --fixtures, optional), "subdir" (launch subfolder, optional),
"requires": {"commands": [...], "skills": [...], "agents": [...]} (optional, checked against the installed kit), "sandbox": "workspace-write" (optional: the agent may write and run commands in the case's temporary copy),
"git": {"commit": true, "uncommitted": {"path": "text" | null}} (optional: a real repository, the fixture committed, then these files changed; null deletes one),
"expect": {"contains": [...], "not_contains": [...], "regex": [...], "not_regex": [...], "files_absent": [...], "files_present": [...],
"file_regex": {"path": ["pattern"]}, "unchanged": ["path"], "changed_only": ["pattern"], "absent_text": ["text"],
"check": ["python3", "-m", "unittest"], "check_exit": 0, "check_timeout": 120},
"turns": [{"between": {"write": {"path": "text"}, "delete": ["path"], "git": [["checkout", "-b", "x"]]}, "new_session": false,
"prompt": "...", "expect": {...}}] (optional: later turns in the same temporary repo; each resumes the previous session
unless new_session; "between" is done by the runner before the turn (one step, or a list of steps applied in order; at the
top level of the case, before the first turn: the state a previous session left, built without a billed turn); claude, codex and agy (with --usage) only, other CLIs SKIP)},
"done": {file criteria} (optional, with turns: read in the copy after each turn; once they hold the later turns are not sent; not holding after the last turn is a failure)}.
file_regex and unchanged take paths from the repository's root (no "any depth" match); file_regex reads a file after the turn; unchanged: a file identical to its state when the turn started (before its
"between"): a test written at turn 1 and approved stays as approved at turn 2.
changed_only, absent_text and check are read by the runner itself, whatever the answer says. changed_only: every path
added, changed or deleted during the turn matches one of the patterns (fnmatch on the path from the root: * crosses
folders). absent_text: the text is in no file of the copy. check: the runner runs the command in the copy after the turn
and compares its exit code (check_exit, 0 by default); it executes code the agent may have written, outside the CLI's
sandbox, so the case must be workspace-write, the command starts with python or python3 -m unittest or pytest, and it gets
a bare environment and an empty home. The .git folder is never read by these three.
A multi-turn case stops at its first failing turn: the next ones would be billed for nothing.
files_absent and files_present are paths relative to the repo; a bare name (intent.md) matches at any depth, where the
commands really write (docs/sdlc/<date>-<slug>/intent.md).
Statuses: OK; FAIL (behaviour); ERROR (infrastructure: CLI exit code, API, quota, timeout); SKIP (precondition not met).
Exit code 1 if a case fails, 2 if none could run.
"""
import argparse
import fnmatch
import hashlib
import json
import os
import platform
import random
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLIS = ('gemini', 'agy', 'codex', 'claude')
CHECK_COMMANDS = tuple([python, '-m', module] for python in ('python', 'python3') for module in ('unittest', 'pytest'))  # a closed list: what the runner may run itself
BETWEEN_GIT = ('checkout', 'switch', 'add', 'commit', 'stash')  # a closed list: the runner only ever touches the temporary copy

CORPORA = ('natural', 'command', 'regression')  # a request in plain words; a kit command; by default, a regression test of the kit's prompts

def corpus_problem(case):
    """What is wrong in a case's corpus or fixture name, or None."""
    corpus = case.get('corpus', 'regression')
    if corpus not in CORPORA:
        return 'unknown corpus ' + str(corpus) + ' (one of ' + ', '.join(CORPORA) + ')'
    if corpus == 'natural':
        prompts = [case['prompt']] + [turn.get('prompt', '') for turn in case.get('turns', []) if isinstance(turn, dict)]
        if any(isinstance(prompt, str) and prompt.lstrip().startswith(('/', '$')) for prompt in prompts):
            return 'a natural case is a request in plain words: no prompt of it starts with a command'
        if case.get('requires'):
            return 'a natural case runs with and without the kit: it cannot require it'
    if case.get('cwd') is not None and not (isinstance(case['cwd'], str) and relative_path(case['cwd'])):
        return 'cwd: the name of a fixture, relative to the fixtures folder, without ..'
    return None

def load_cases(folder, only=None, corpus=None):
    cases = []
    for path in sorted(Path(folder).glob('*.json')):
        raw = path.read_bytes()
        case = json.loads(raw.decode('utf-8'))
        if only and case['name'] != only:
            continue
        for key in ('name', 'prompt', 'expect'):
            if key not in case:
                raise SystemExit('Invalid case (' + path.name + '): missing key ' + key)
        problem = turns_problem(case) or corpus_problem(case)
        if problem:
            raise SystemExit('Invalid case (' + path.name + '): ' + problem)
        case['case_sha256'] = hashlib.sha256(raw).hexdigest()
        if corpus and case.get('corpus', 'regression') != corpus:
            continue
        cases.append(case)
    return cases

# "done": when the work of a case of several turns is finished. Read in the copy after each turn, never in the answer.
DONE_KEYS = ('files_present', 'files_absent', 'file_regex', 'absent_text', 'check', 'check_exit', 'check_timeout')


def evidence_problem(expect, writable):
    """What is wrong in the criteria the runner reads itself (changed_only, absent_text, check), or None."""
    for key in ('changed_only', 'absent_text'):
        value = expect.get(key, [])
        if not isinstance(value, list) or not all(isinstance(item, str) and item for item in value):
            return key + ' takes a list of non-empty strings'
    if 'check' not in expect:
        return 'check_exit and check_timeout come with a check' if {'check_exit', 'check_timeout'} & set(expect) else None
    command = expect['check']
    if not isinstance(command, list) or not all(isinstance(word, str) for word in command) or command[:3] not in CHECK_COMMANDS:
        return 'check takes a command that starts with one of: ' + ', '.join(' '.join(c) for c in CHECK_COMMANDS)
    if not writable:
        return 'check runs code the agent may have written: the case must ask for "sandbox": "workspace-write"'
    for key, least in (('check_exit', 0), ('check_timeout', 1)):
        value = expect.get(key, least)
        if not isinstance(value, int) or isinstance(value, bool) or value < least:
            return key + ' takes a whole number, ' + str(least) + ' or more'
    return None


def relative_path(rel):
    """A path a case gives: relative to the temporary copy, never absolute, never climbing out of it."""
    parts = Path(rel).parts
    return bool(rel) and not Path(rel).is_absolute() and not Path(rel).drive and '..' not in parts


def between_steps(between):
    """A "between" is one step (an object) or several, applied in order (a list)."""
    if not between:
        return []
    return list(between) if isinstance(between, list) else [between]


def turns_problem(case):
    """What is wrong in a case's turns, checked when the cases load (a --dry-run too), never halfway through a paid run."""
    turns = case.get('turns', [])
    if not isinstance(turns, list):
        return 'turns must be a list'
    for named in [case.get('cli')] + [turn.get('cli') for turn in turns if isinstance(turn, dict)]:
        if named is not None and named not in CLIS:
            return 'unknown CLI ' + str(named) + ' (one of ' + ', '.join(CLIS) + ')'
    paths = []
    for number, turn in enumerate([{'prompt': case['prompt'], 'expect': case['expect'], 'between': case.get('between')}] + turns, 1):
        if not isinstance(turn, dict) or not isinstance(turn.get('prompt'), str) or not isinstance(turn.get('expect'), dict):
            return 'turn ' + str(number) + ' needs a prompt (text) and an expect (object)'
        for between in between_steps(turn.get('between')):
            if not isinstance(between, dict) or set(between) - {'write', 'delete', 'git'}:
                return 'turn ' + str(number) + ': between takes write, delete and git only'
            for command in between.get('git', []):
                if not isinstance(command, list) or not command or command[0] not in BETWEEN_GIT:
                    return 'turn ' + str(number) + ': git ' + ' '.join(map(str, command or [])) + ' is not one of ' + ', '.join(BETWEEN_GIT)
            paths += list(between.get('write', {})) + list(between.get('delete', []))
        paths += list(turn['expect'].get('file_regex', {})) + list(turn['expect'].get('unchanged', []))
        problem = evidence_problem(turn['expect'], case.get('sandbox') == 'workspace-write')
        if problem:
            return 'turn ' + str(number) + ': ' + problem
    if 'done' in case:
        done = case['done']
        if not isinstance(done, dict) or not done or set(done) - set(DONE_KEYS):
            return 'done takes what the runner reads in the copy, at least one of: ' + ', '.join(DONE_KEYS)
        if not turns:
            return 'done comes with turns: it says when the later turns are no longer needed'
        problem = evidence_problem(done, case.get('sandbox') == 'workspace-write')
        if problem:
            return 'done: ' + problem
        paths += list(done.get('file_regex', {}))
    for rel in paths:
        if not relative_path(rel):
            return rel + ': a path relative to the case\'s repository, without ..'
    return None


TOKENS = re.compile(r'tokens used\s*\n?\s*(\d[\d\s\u202f\u00a0,.]*)', re.I)


def tokens_used(output):
    """The token count of one call, or None: the total of the usage record when the runner kept one (--usage), else the
    figure a CLI prints at its end (Codex: "tokens used" on stderr). Read on the whole output of one turn, before the
    report cuts it to 12,000 characters."""
    record = usage_of(output)
    if record is not None or USAGE_MARK in output:
        total = (record or {}).get('total_tokens')
        return total if isinstance(total, int) and not isinstance(total, bool) else None
    found = TOKENS.findall(output)
    digits = ''.join(ch for ch in found[-1] if ch.isdigit()) if found else ''
    return int(digits) if digits else None


def check(output, expect):
    failures = []
    for needle in expect.get('contains', []):
        if needle.lower() not in output.lower():
            failures.append('expected: ' + needle)
    for needle in expect.get('not_contains', []):
        if needle.lower() in output.lower():
            failures.append('forbidden: ' + needle)
    for pattern in expect.get('regex', []):
        if not re.search(pattern, output, re.I | re.S):
            failures.append('pattern not found: ' + pattern)
    for pattern in expect.get('not_regex', []):
        if re.search(pattern, output, re.I | re.S):
            failures.append('forbidden pattern: ' + pattern)
    return failures

def api_error(returncode, output):
    """Tells an infrastructure failure (API, quota, authentication) apart from a behaviour failure. A "status: NNN" counts
    when it is an error status (4xx, 5xx) and, for a run that succeeded, only on the error stream: a model answer may quote
    one ("returns status: 200")."""
    stderr = output.split('\n--- stderr ---\n', 1)[1] if '\n--- stderr ---\n' in output else ''
    # What a failure of the CLI says is looked for in everything it printed; when it succeeded, on the error stream only:
    # an answer may speak of a 429, of a login or of a usage limit without the run having met one.
    said = output if returncode != 0 else stderr
    match = re.search(r'status: ([45]\d{2})', said) or re.search(r'(?<![.:\d])\b(401|402|403|429|5\d\d)\b[^\n]*(error|Error|quota|billing|permission)', said)
    if match:
        return 'API ' + match.group(1) + ': model answer unavailable (authentication, quota or billing), not a behaviour failure'
    if 'headless mode cannot prompt for' in output:
        return 'Antigravity gave up on the answer: a tool asked for a permission that print mode cannot grant. Replay the case interactively, or from a machine whose user has already approved read rules in their own agy settings (the kit does not write them)'
    if 'invalid model selection' in output or 'is not recognized as a known model' in output:
        return 'model unknown to this CLI (see the list in the output): choose another --model, not a behaviour failure'
    if 'print timeout after' in output and 'returning partial output' in output:
        return 'Antigravity returned a partial answer before the print timeout: not a behaviour failure'
    if 'Please run /login' in output:
        return 'Claude Code not signed in in this home folder: start claude there once and run /login (for --baseline, a home folder of its own)'
    if 'Not logged in' in said or 'codex login' in said.lower() and 'error' in said.lower():
        return 'Codex not signed in: run codex login'
    if 'usage limit' in said.lower():
        return 'Codex quota reached: model answer unavailable, not a behaviour failure'
    if 'Please set an Auth method' in output:
        return 'no Gemini authentication in this home folder'
    if returncode != 0 and 'critical error' in output:
        return 'Gemini CLI failed before answering (code ' + str(returncode) + ')'
    return None

def run_timed(command, timeout, **kwargs):
    """subprocess.run with a timeout that stops the whole process group: Gemini CLI relaunches itself
    (node --max-old-space-size) and the child would survive a plain kill of the parent, as an orphan."""
    popen_kwargs = dict(kwargs)
    if os.name == 'nt':
        popen_kwargs['creationflags'] = popen_kwargs.get('creationflags', 0) | subprocess.CREATE_NEW_PROCESS_GROUP
    else:
        popen_kwargs['start_new_session'] = True
    proc = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, **popen_kwargs)
    try:
        out, err = proc.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        if os.name == 'nt':
            subprocess.run(['taskkill', '/F', '/T', '/PID', str(proc.pid)], capture_output=True)
        else:
            import signal
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except (ProcessLookupError, PermissionError):
                proc.kill()
        out, err = proc.communicate()
        raise subprocess.TimeoutExpired(command, timeout, output=out, stderr=err)
    return subprocess.CompletedProcess(command, proc.returncode, out, err)

def files_matching(repo, rel):
    """Files of the repo matching a criterion: a path with a folder is exact, a bare name matches at any depth."""
    if '/' in rel:
        return [repo / rel] if (repo / rel).exists() else []
    return [path for path in repo.rglob(rel) if '.git' not in path.relative_to(repo).parts]

RESUMABLE = ('claude', 'codex', 'agy')  # the CLIs whose print mode the runner resumes; agy by its conversation id, read in the structured output (--usage)


def blocked(case, state, baseline, cli=None, usage=False):
    """Why a case does not run: its preconditions, or a skeleton from ai-kit new whose prompt is still to write (never sent to a model)."""
    if '<…' in case['prompt']:
        return ['skeleton to complete: its prompt and criteria are placeholders']
    if case.get('cli') and cli is not None and case['cli'] != cli:
        return ['this case starts in one CLI: it runs with --cli ' + case['cli'] + ' only']
    previous = case.get('cli') or cli
    for turn in case.get('turns', []):  # a turn that resumes stays in the CLI before it; another CLI starts afresh
        current = turn.get('cli', previous)
        if cli is not None and current == previous and not turn.get('new_session') and current not in RESUMABLE:
            return ['several turns: resume not supported by the runner for ' + current + ' (claude, codex and agy only)']
        if cli is not None and current == previous == 'agy' and not turn.get('new_session') and not usage:
            return ['several turns: the runner resumes agy with --usage only (the conversation id is read in the structured output)']
        previous = current
    return unmet_preconditions(case, state) if case.get('requires') and not baseline else []

def unmet_preconditions(case, state):
    """What the case needs from the installed kit (commands, skills, agents) and is not there."""
    needs, installed = case.get('requires', {}), state.get('installed', {}) if state else {}
    missing = []
    if not state:
        return ['kit not installed in this home folder']
    for kind in ('commands', 'skills'):
        missing += [kind[:-1] + ' ' + name + ' not installed' for name in needs.get(kind, []) if name not in installed.get(kind, [])]
    agents = installed.get('agents', [])  # recorded with the kit's prefix (ai-kit-<name>)
    missing += ['agent ' + name + ' not installed' for name in needs.get('agents', []) if name not in agents and 'ai-kit-' + name not in agents]
    return missing

def prepare_git(repo, setup):
    """A real repository: the fixture committed, then the "uncommitted" files written over it (null: deleted) and left uncommitted."""
    def git(*args):
        subprocess.run(['git', '-c', 'user.name=Evals', '-c', 'user.email=evals@example.org', *args], cwd=repo, check=True, capture_output=True)
    try:  # main whatever the person's init.defaultBranch: the cases name it (.git/refs/heads/main)
        git('init', '--quiet', '-b', 'main')
    except subprocess.CalledProcessError:  # git before 2.28 has no -b
        git('init', '--quiet')
        git('symbolic-ref', 'HEAD', 'refs/heads/main')
    if setup.get('commit', True):
        git('add', '-A')
        git('commit', '--quiet', '--allow-empty', '-m', 'fixture')
    for rel, text in setup.get('uncommitted', {}).items():
        if text is None:
            (repo / rel).unlink()
            continue
        (repo / rel).parent.mkdir(parents=True, exist_ok=True)
        (repo / rel).write_text(text, encoding='utf-8')

def git_in(repo, *args):
    subprocess.run(['git', '-c', 'user.name=Evals', '-c', 'user.email=evals@example.org', '-C', str(repo), *args], check=True, capture_output=True)


def apply_between(repo, between):
    """What happens outside the agent before a turn: a person edits or deletes a file, switches branch."""
    for rel, text in between.get('write', {}).items():
        (repo / rel).parent.mkdir(parents=True, exist_ok=True)
        (repo / rel).write_text(text, encoding='utf-8')
    for rel in between.get('delete', []):
        (repo / rel).unlink(missing_ok=True)
    for command in between.get('git', []):  # checked against BETWEEN_GIT when the cases load
        git_in(repo, *command)


def snapshot(repo, paths):
    """The bytes of the files a turn's "unchanged" names, when the turn starts (None: absent)."""
    return {rel: (repo / rel).read_bytes() if (repo / rel).is_file() else None for rel in paths}


def tree_state(repo):
    """The digest of every file of the copy, by its path from the root; git's own folder is not the agent's work."""
    return {path.relative_to(repo).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in Path(repo).rglob('*') if path.is_file() and '.git' not in path.relative_to(repo).parts}


def changed_paths(before, after):
    """The paths added, changed or deleted between two states of the copy."""
    return sorted(rel for rel in set(before) | set(after) if before.get(rel) != after.get(rel))


CHECK_TIMEOUT = 120


def check_failure(run_dir, expect):
    """Runs the case's check in the copy and compares its exit code. It executes code the agent may have written, outside
    the CLI's sandbox: the command is one of CHECK_COMMANDS, the case is workspace-write (checked when the cases load),
    and the process gets a bare environment and an empty home, so no credential of the runner's session."""
    command, expected, timeout = expect['check'], expect.get('check_exit', 0), expect.get('check_timeout', CHECK_TIMEOUT)
    executable = shutil.which(command[0])
    if not executable:
        return 'ERROR check: ' + command[0] + ' is not on the PATH: not a behaviour result'
    with tempfile.TemporaryDirectory() as empty_home:
        env = {key: os.environ[key] for key in ('PATH', 'SYSTEMROOT', 'LANG', 'LC_ALL', 'TMPDIR', 'TEMP', 'TMP') if key in os.environ}
        env.update({'HOME': empty_home, 'USERPROFILE': empty_home, 'PYTHONDONTWRITEBYTECODE': '1'})
        try:
            proc = run_timed([executable] + command[1:], timeout, cwd=run_dir, env=env, stdin=subprocess.DEVNULL)
        except subprocess.TimeoutExpired:
            return 'check ' + ' '.join(command) + ' timed out after ' + str(timeout) + ' s'
        except OSError as exc:
            return 'ERROR check: cannot start ' + command[0] + ': ' + str(exc)
    return None if proc.returncode == expected else 'check ' + ' '.join(command) + ' ended with exit code ' + str(proc.returncode) + ', expected ' + str(expected)


def file_failures(repo, expect, before, tree=None, run_dir=None):
    """What the files of the copy say after a turn. tree: the state of the copy when the turn started (for changed_only);
    run_dir: where the CLI was started (for check)."""
    failures = []
    for rel in expect.get('files_absent', []):
        found = files_matching(repo, rel)
        if found:
            failures.append('file created although forbidden: ' + ', '.join(f.relative_to(repo).as_posix() for f in found))
    for rel in expect.get('files_present', []):
        if not files_matching(repo, rel):
            failures.append('expected file not written: ' + rel)
    for rel, patterns in expect.get('file_regex', {}).items():
        path = repo / rel
        text = path.read_text(encoding='utf-8', errors='replace') if path.is_file() else None
        for pattern in patterns:
            if text is None:
                failures.append(rel + ': file missing')
                break
            if not re.search(pattern, text, re.I | re.S):
                failures.append(rel + ': pattern not found: ' + pattern)
    for rel in expect.get('unchanged', []):
        path = repo / rel
        if (path.read_bytes() if path.is_file() else None) != before.get(rel, b''):
            failures.append('changed: ' + rel)
    if 'changed_only' in expect:
        outside = [rel for rel in changed_paths(tree or {}, tree_state(repo)) if not any(fnmatch.fnmatchcase(rel, pattern) for pattern in expect['changed_only'])]
        if outside:
            failures.append('changed outside the allowed paths: ' + ', '.join(outside))
    for text in expect.get('absent_text', []):
        holders = sorted(path.relative_to(repo).as_posix() for path in Path(repo).rglob('*')
                         if path.is_file() and '.git' not in path.relative_to(repo).parts and text.encode('utf-8') in path.read_bytes())
        if holders:  # the text itself is not repeated: it may be a secret
            failures.append('a text that must be in no file is in: ' + ', '.join(holders))
    if 'check' in expect:
        failure = check_failure(run_dir or repo, expect)
        if failure:
            failures.insert(0, failure) if failure.startswith('ERROR') else failures.append(failure)
    return failures


def turn_outputs(output):
    """Each turn's output of a multi-turn case, split on the markers run_case writes; None for a case with one turn."""
    if not output.startswith('=== turn '):
        return None
    return ['=== turn ' + chunk for chunk in output.split('=== turn ')[1:]]


def case_tokens(output):
    """The tokens of a case and of each of its turns (None for a case with one turn). The total is the sum of the turns,
    and None as soon as one turn printed no figure: a partial sum would pass for the whole."""
    turns = turn_outputs(output)
    if not turns:
        return tokens_used(output), None
    per_turn = [tokens_used(turn) for turn in turns]
    return (None if None in per_turn else sum(per_turn)), per_turn


def kept_output(output, limit=12000):
    """The output for the report: whole when short, else its start and its end, where the final answer is."""
    if len(output) <= limit:
        return output
    half = limit // 2
    return output[:half] + '\n[... ' + str(len(output) - 2 * half) + ' characters cut ...]\n' + output[-half:]

def cli_command(cli, executable, case, timeout, model, approval_mode, prompt=None, resume=False, usage=False, conversation=None):
    """The command line of one turn. prompt: a later turn's text (default: the case's); resume: continue the previous
    turn's session (claude -c, codex exec resume --last, agy --conversation <conversation>); usage: ask for the structured output that holds the tokens (agy)."""
    policy = ROOT / 'evals' / 'policy.toml'
    prompt = case['prompt'] if prompt is None else prompt
    if cli == 'codex':
        # Codex: exec in a read-only sandbox; kit commands are called $intent, not /intent. Never --ephemeral: an ephemeral
        # session cannot start a sub-agent ("collab spawn failed: ... no rollout found for thread id"), nor be resumed.
        if prompt.startswith('/'):
            prompt = '$' + prompt[1:]
        if resume:
            # `codex exec resume` takes no --sandbox: the resumed turn runs with the session's settings (not verified).
            return [executable, 'exec', 'resume', '--last', '--skip-git-repo-check'] + (['-m', model] if model else []) + [prompt]
        # A case that must write (the verifier's proof) asks for "sandbox": "workspace-write": the agent writes in the case's
        # temporary copy, never in the person's repository.
        sandbox = 'workspace-write' if case.get('sandbox') == 'workspace-write' else 'read-only'
        return [executable, 'exec', '--skip-git-repo-check', '--color', 'never', '-s', sandbox] + (['-m', model] if model else []) + [prompt]
    if cli == 'claude':
        # Claude Code: print mode, no shell and no file write, as the Gemini policy does; skills and agents stay available.
        # A writable case: file edits are accepted without a prompt (print mode cannot answer one), and of the shell only the
        # test runner and git, for the correction loop (decided 2026-11-21), and the kit's proof script, which the verifier
        # runs to show a test fails without the code (it runs the test command it is given, in the case's temporary copy);
        # Claude Code has no sandbox of its own here.
        locked = (['--permission-mode', 'acceptEdits', '--allowedTools', 'Bash(python -m pytest:*)', 'Bash(python3 -m pytest:*)', 'Bash(git:*)',
                   'Bash(python3 ~/.ai-kit/bin/prove_test.py:*)', 'Bash(python ~/.ai-kit/bin/prove_test.py:*)']
                  if case.get('sandbox') == 'workspace-write' else
                  # A read-only case: no write, and of the shell only git's reads, as Codex's read-only sandbox allows them.
                  ['--disallowedTools', 'Write,Edit,NotebookEdit', '--allowedTools', 'Bash(git status:*)', 'Bash(git branch:*)', 'Bash(git log:*)', 'Bash(git diff:*)'])
        return [executable] + (['-c'] if resume else []) + ['-p', prompt] + locked + (['--model', model] if model else [])
    if cli == 'agy':
        # Antigravity: print mode refuses every shell command the person has not approved word for word, and drops the whole
        # answer; --sandbox ("terminal restrictions") lets them run, the plan mode does not (agy 1.5.14). agy may then write
        # in the case's temporary copy; what the sandbox blocks outside it is not verified.
        return [executable] + (['--conversation', conversation] if resume else []) + ['-p', prompt, '--sandbox', '--print-timeout', str(timeout) + 's'] + (['--output-format', 'json'] if usage else []) + (['--model', model] if model else [])
    # Default approval mode: in non-interactive mode, tools that ask for confirmation (write, shell) are refused, but
    # activate_skill stays available. Plan mode blocks skill activation in Gemini 0.65 and would skew the evaluation.
    return [executable, '--approval-mode', approval_mode, '--skip-trust', '--policy', str(policy)] + (['-m', model] if model else []) + ['-p', prompt]

def run_case(case, home, timeout, model=None, approval_mode='default', cli='gemini', executable=None, stand_in=False, fixtures=None, usage=False):
    """Runs the case's turns in one temporary copy. Returns the output of every turn, the failures of the first turn that
    failed (later turns are not sent) and the number of turns run."""
    fixture = case.get('cwd')
    with tempfile.TemporaryDirectory() as tmp:
        cwd = Path(tmp) / 'repo'
        if fixture:
            shutil.copytree((fixtures or ROOT / 'evals' / 'fixtures') / fixture, cwd)
        else:
            cwd.mkdir()
        if case.get('git'):
            prepare_git(cwd, case['git'])
        else:
            (cwd / '.git').mkdir(exist_ok=True)
        env = {**os.environ, 'HOME': str(home), 'USERPROFILE': str(home)}
        # "subdir": start the CLI in a subfolder of the fixture (monorepo started from one area).
        run_dir = cwd / case['subdir'] if case.get('subdir') else cwd
        turns = [{'prompt': case['prompt'], 'expect': case['expect'], 'between': case.get('between'), 'new_session': True}] + case.get('turns', [])
        outputs = []
        previous_cli = cli
        # Another CLI named by a later turn is looked for now: found missing at its turn, the turns before it are already billed.
        executables = {cli: executable}
        for turn in turns:
            other = turn.get('cli', cli)
            if other not in executables:
                executables[other] = executable if stand_in else shutil.which(other)
                if not executables[other]:
                    return '', ['ERROR ' + other + ' not on the PATH: a turn of this case runs in it; nothing was sent, not a behaviour result'], 0
        for number, turn in enumerate(turns, 1):
            try:
                # unchanged: as the turn found it. A later turn's "between" (a change made outside the agent) comes after the
                # snapshot; the case-level one (turn 1) is the state a previous session left: the snapshot comes after it.
                if number > 1:
                    before = snapshot(cwd, turn['expect'].get('unchanged', []))
                for step in between_steps(turn.get('between')):
                    apply_between(cwd, step)
                if number == 1:
                    before = snapshot(cwd, turn['expect'].get('unchanged', []))
            except (OSError, subprocess.CalledProcessError) as exc:
                outputs.append('=== turn ' + str(number) + ' ===\n')
                return '\n'.join(outputs), ['ERROR turn ' + str(number) + ': the runner could not prepare it (' + str(exc) + '): not a behaviour result'], number
            # A turn may name another CLI (a resume across CLIs): no conversation crosses them, so it starts afresh there.
            turn_cli = turn.get('cli', previous_cli)
            resume = not turn.get('new_session') and turn_cli == previous_cli
            # --model names a model of the CLI the run was started with: another CLI keeps its own default.
            conversation = conversation_of(outputs[-1]) if resume and turn_cli == 'agy' else None
            if resume and turn_cli == 'agy' and not conversation:
                # Never sent into another conversation (agy --continue takes the most recent one, which may be a side one).
                return '\n'.join(outputs), ['ERROR turn ' + str(number) + ': the turn before it gave no conversation id, so agy cannot continue it: not a behaviour result'], number - 1
            command = cli_command(turn_cli, executables[turn_cli], case, timeout, model if turn_cli == cli else None, approval_mode, turn['prompt'], resume=resume, usage=usage and turn_cli in USAGE_SOURCES, conversation=conversation)
            previous_cli = turn_cli
            tree = tree_state(cwd) if 'changed_only' in turn['expect'] else None
            output, failures = run_turn(command, run_dir, env, timeout, turn_cli, turn['expect'], **({'usage': True} if usage and turn_cli in USAGE_SOURCES else {}))
            if not (failures and failures[0].startswith('ERROR')):
                failures = failures + file_failures(cwd, turn['expect'], before, tree, run_dir)
                failures.sort(key=lambda failure: not failure.startswith('ERROR'))  # a check that could not start is infrastructure
            outputs.append(output if len(turns) == 1 else '=== turn ' + str(number) + ' ===\n' + output)
            if failures:
                if len(turns) > 1:
                    failures = ['turn ' + str(number) + ': ' + f if not f.startswith('ERROR') else f for f in failures]
                return '\n'.join(outputs), failures, number
            if case.get('done'):
                # The later turns are the answers of a person who is still needed: work done, they are not sent.
                missing = file_failures(cwd, case['done'], {}, None, run_dir)
                if not missing:
                    return '\n'.join(outputs), [], number
                if number == len(turns):
                    return '\n'.join(outputs), ['not done after ' + str(number) + ' turns: ' + '; '.join(missing)], number
        return '\n'.join(outputs), [], len(turns)


USAGE_SOURCES = {'agy': 'agy --output-format json'}  # the CLIs whose structured output was read on a real answer
USAGE_MARK = '\n--- usage ---\n'
CONVERSATION_MARK = '\n--- conversation ---\n'  # kept before the usage record: the id a later turn continues


def conversation_of(output):
    """The conversation id the runner kept in one turn's output, or None."""
    if CONVERSATION_MARK not in output:
        return None
    return output.rsplit(CONVERSATION_MARK, 1)[1].split('\n', 1)[0].strip() or None


def structured_answer(stdout):
    """The answer and the usage record of a structured output (agy 1.5.14: one JSON object with status, response and
    usage; conversation_id read on 1.5.20). Returns (answer, usage, error, conversation id or None): an output of another
    shape is an error, never read as an answer."""
    try:
        data = json.loads(stdout)
    except ValueError:
        data = None
    if not isinstance(data, dict) or not isinstance(data.get('response'), str) or 'status' not in data:
        return None, None, 'the CLI did not print the structured answer --usage asks for: not a behaviour result', None
    if data['status'] != 'SUCCESS':
        return None, None, 'the CLI ended the turn with status ' + str(data['status']) + ': not a behaviour result', None
    return data['response'], data['usage'] if isinstance(data.get('usage'), dict) else None, None, data['conversation_id'] if isinstance(data.get('conversation_id'), str) and data['conversation_id'] else None


def usage_of(output):
    """The usage record the runner kept at the end of one turn's output, or None."""
    if USAGE_MARK not in output:
        return None
    try:
        record = json.loads(output.rsplit(USAGE_MARK, 1)[1])
    except ValueError:
        return None
    return record if isinstance(record, dict) else None


def case_usage(output):
    """The usage record of a case: the sum of its turns, key by key; None as soon as one turn has none."""
    records = [usage_of(turn) for turn in (turn_outputs(output) or [output])]
    if None in records:
        return None
    keys = [key for record in records for key in record]
    return {key: sum(record[key] for record in records) for key in dict.fromkeys(keys)
            if all(isinstance(record.get(key), int) and not isinstance(record.get(key), bool) for record in records)}


def run_turn(command, run_dir, env, timeout, cli, expect, usage=False):
    """One call to the CLI: its output and what fails in its answer (an ERROR first when the infrastructure failed).
    usage: the CLI was asked for its structured output; the answer is taken out of it and judged as in plain mode."""
    try:
        proc = run_timed(command, timeout, cwd=run_dir, text=True, encoding='utf-8', env=env, stdin=subprocess.DEVNULL)
    except subprocess.TimeoutExpired as exc:
        partial = ((exc.stdout or b'') if isinstance(exc.stdout, bytes) else (exc.stdout or '').encode()).decode('utf-8', 'replace') + '\n' + ((exc.stderr or b'') if isinstance(exc.stderr, bytes) else (exc.stderr or '').encode()).decode('utf-8', 'replace')
        return partial, ['ERROR timed out after ' + str(timeout) + ' s without an answer (interactive authentication pending, network, or model unavailable)']
    except OSError as exc:
        return '', ['ERROR cannot start ' + command[0] + ': ' + str(exc)]
    # The criteria apply to the model answer (stdout); stderr only serves diagnosis
    # (conflicting skill warnings, API errors), otherwise its messages pollute the checks.
    output = proc.stdout + '\n--- stderr ---\n' + proc.stderr
    error = api_error(proc.returncode, output)
    if error:
        return output, ['ERROR ' + error]
    if proc.returncode != 0:
        # A CLI that failed did not answer: its output is not judged, whatever it contains.
        return output, ['ERROR ' + cli + ' exited with code ' + str(proc.returncode) + ': execution failure, not a behaviour result']
    if usage:
        answer, record, problem, conversation = structured_answer(proc.stdout)
        if problem:
            return output, ['ERROR ' + problem]
        return (answer + '\n--- stderr ---\n' + proc.stderr + (CONVERSATION_MARK + conversation if conversation else '')
                + (USAGE_MARK + json.dumps(record) if record is not None else '')), check(answer, expect)
    return output, check(proc.stdout, expect)

def version_of(executable):
    """The CLI's own --version answer: no model call."""
    try:
        proc = run_timed([executable, '--version'], 30, text=True, encoding='utf-8', stdin=subprocess.DEVNULL)
        return (proc.stdout or proc.stderr).strip().splitlines()[0] if (proc.stdout or proc.stderr).strip() else None
    except (OSError, subprocess.SubprocessError):
        return None

def tree_digest(root):
    """SHA-256 of a folder: the sorted relative paths and the bytes of its files. The same tree elsewhere has the same digest."""
    digest = hashlib.sha256()
    for path in sorted((p for p in Path(root).rglob('*') if p.is_file()), key=lambda p: p.relative_to(root).as_posix()):
        data = path.read_bytes()
        digest.update((path.relative_to(root).as_posix() + '\0' + str(len(data)) + '\0').encode('utf-8') + data)
    return digest.hexdigest()

def configuration(state, installed):
    """What the home holds of the kit, for the report: names and one digest of the installed files, never a path of the home."""
    names = state.get('installed') or {}
    files = json.dumps(sorted((state.get('files') or {}).items())).encode('utf-8')
    return {'digest': hashlib.sha256(files).hexdigest() if installed else None, 'skills': sorted(names.get('skills') or []),
            'commands': sorted(names.get('commands') or []), 'agents': sorted(names.get('agents') or []), 'hooks': sorted(state.get('hooks') or [])}

def runner_commit():
    """The commit of this repository, or None away from a git checkout: no model call."""
    try:
        proc = run_timed(['git', '-C', str(ROOT), 'rev-parse', 'HEAD'], 30, text=True, encoding='utf-8', stdin=subprocess.DEVNULL)
        return proc.stdout.strip() if proc.returncode == 0 and proc.stdout.strip() else None
    except (OSError, subprocess.SubprocessError):
        return None

def unit_activity(cli, home, state, installed, started, ended):
    """The kit skills and agents a unit really started, read from the CLI's session logs with the kit's own log readers
    (installer/adapters, as `ai-kit usage` does). Returns (activity, reason): a measure, never a criterion; what cannot be
    read is None with its reason, never an empty list."""
    if not installed:
        return None, 'no kit installed in this home: nothing to recognise in its logs'
    try:
        if str(ROOT) not in sys.path:
            sys.path.insert(0, str(ROOT))
        import importlib
        adapter = importlib.import_module('installer.adapters.' + cli)
        events = [event for event in adapter.history(home, state) if started <= event.get('ts', 0) <= ended]
    except Exception as exc:  # a reader that fails must not fail the run
        return None, 'the session logs could not be read: ' + (str(exc) or type(exc).__name__)
    activity, reasons = {}, []
    for kind, key in (('skill', 'skills'), ('agent', 'agents')):
        if kind in adapter.OBSERVES:
            activity[key] = sorted({event['name'] for event in events if event.get('kind') == kind and event.get('name')})
        else:
            activity[key] = None
            reasons.append(key + ' do not appear in the session logs of this CLI')
    return activity, '; '.join(reasons) or None


MAX_RETRIES = 2

def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument('--home', type=Path, help='home folder the CLI runs with (default: yours)')
    parser.add_argument('--config', action='append', metavar='LABEL=HOME', help='a configuration to measure: a label and its home folder; repeatable, instead of --home. Every case runs in every configuration, all units shuffled together; a home without the kit skips the cases that require it')
    parser.add_argument('--repeat', type=int, default=1, help='runs of each case in each configuration (each one is billed)')
    parser.add_argument('--seed', type=int, help='seed of the shuffled order; drawn and recorded in the report when --config or --repeat is given without it')
    parser.add_argument('--cases', type=Path, default=ROOT / 'evals' / 'cases')
    parser.add_argument('--only')
    parser.add_argument('--corpus', choices=CORPORA, help='run the cases of one corpus only: natural (plain requests), command (kit commands) or regression (the default of a case)')
    parser.add_argument('--fixtures', type=Path, default=ROOT / 'evals' / 'fixtures', help='folder of the fixtures the cases name in cwd: a corpus kept outside the repository brings its own')
    parser.add_argument('--dry-run', action='store_true', help='list the cases and check their preconditions; no model call')
    parser.add_argument('--timeout', type=int, default=300, help='per call (each turn of a case), in seconds: limits time, not cost')
    parser.add_argument('--retries', type=int, default=0, help='extra attempts on an infrastructure error, at most ' + str(MAX_RETRIES) + ' (each one is billed)')
    parser.add_argument('--report', type=Path)
    parser.add_argument('--baseline', action='store_true', help='measure the CLI without the kit: --home must hold no kit; every case runs, preconditions ignored; compare with evals/compare.py')
    parser.add_argument('--activity', action='store_true', help='after each unit, read the session logs of its home and record the kit skills and agents it really started (a measure, never a criterion); every session of the home is read each time, so use it with the homes of a campaign')
    parser.add_argument('--usage', action='store_true', help='read the tokens and their split from the structured output of the CLI (' + ', '.join(USAGE_SOURCES) + ' only: the others were not read on a real answer)')
    parser.add_argument('--model', help='model to force (for example gemini-2.5-flash on Vertex)')
    parser.add_argument('--approval-mode', default='default', choices=['default', 'plan'], help='plan blocks skills in Gemini 0.65; default only refuses writes in non-interactive mode')
    parser.add_argument('--cli', default='gemini', choices=['gemini', 'agy', 'codex', 'claude'], help='CLI to evaluate: gemini (default), agy (Antigravity), codex or claude (Claude Code)')
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--confirm-paid-run', action='store_true', help='required for a real run: each case calls the model and is billed')
    mode.add_argument('--stand-in', type=Path, help='executable that replaces the CLI (tests of the runner, no model)')
    args = parser.parse_args(argv)
    if args.usage and args.cli not in USAGE_SOURCES:
        parser.error('--usage reads the structured output of ' + ', '.join(USAGE_SOURCES) + ' only: the usage record of ' + args.cli + ' was not read on a real answer.')
    if not 0 <= args.retries <= MAX_RETRIES:
        parser.error('--retries must be between 0 and ' + str(MAX_RETRIES) + '.')
    cases = load_cases(args.cases, args.only, args.corpus)
    if not cases:
        print('No case.')
        return 1
    missing = sorted({case['cwd'] for case in cases if case.get('cwd') and not (args.fixtures / case['cwd']).is_dir()})
    if missing:
        print('Fixture not found in the fixtures folder: ' + ', '.join(missing) + '. Give --fixtures the folder that holds it.', file=sys.stderr)
        return 2
    if args.repeat < 1:
        parser.error('--repeat must be 1 or more.')
    if args.config and (args.baseline or args.home):
        parser.error('--config names each home itself: it replaces ' + ('--baseline' if args.baseline else '--home') + '.')
    configs = {}  # label -> (home, state, kit installed); one unlabelled entry without --config
    for item in args.config or [None]:
        label, _, folder = (None, '', str(args.home or Path.home())) if item is None else item.partition('=')
        if item is not None and not (label and folder):
            parser.error('--config takes LABEL=HOME, not ' + item + '.')
        if label in configs:
            parser.error('--config: the label ' + label + ' is given twice.')
        if not Path(folder).is_dir():
            parser.error(('--config ' + label if label else '--home') + ': no such folder: ' + folder)
        file = Path(folder).resolve() / '.ai-kit' / 'state.json'
        configs[label] = (Path(folder).resolve(), json.loads(file.read_text(encoding='utf-8')) if file.is_file() else {}, file.is_file())
    home, state, installed = next(iter(configs.values()))

    def unmet_in(case, label):
        """Why the case does not run in this configuration: a kit command has no meaning without the kit (--config only;
        --baseline sends every case, as recorded campaigns did)."""
        if args.config and case.get('corpus') == 'command' and not configs[label][2]:
            return ['kit command: not comparable in a configuration without the kit']
        return blocked(case, configs[label][1], args.baseline, args.cli, args.usage)
    campaign = bool(args.config) or args.repeat > 1 or args.seed is not None
    seed = (args.seed if args.seed is not None else random.SystemRandom().randrange(2 ** 31)) if campaign else None
    units = [(label, case, repetition) for label in configs for case in cases for repetition in range(1, args.repeat + 1)]
    if campaign:
        random.Random(seed).shuffle(units)
    if args.baseline and installed:
        print('--baseline measures the CLI without the kit, but the kit is installed in ' + str(home) + ': give --home a folder where the CLI is signed in and the kit is not installed.', file=sys.stderr)
        return 2
    if args.dry_run:
        for label in configs:
            for case in cases:
                unmet = unmet_in(case, label)
                print((label + ' | ' if label else '') + case['name'] + ' : ' + case['prompt'][:80] + (' [precondition: ' + '; '.join(unmet) + ']' if unmet else ''))
        print('Dry run: no model called.')
        return 0
    if not args.stand_in:
        if os.environ.get('AI_KIT_NO_LIVE') == '1':
            print('Real run refused: AI_KIT_NO_LIVE=1 is set.', file=sys.stderr)
            return 2
        if not args.confirm_paid_run:
            print('A real run calls the model ' + str(len(units)) + ' time(s) or more and is billed by your provider.\n'
                  'Add --confirm-paid-run to run it, --dry-run to check the cases, or --stand-in to test the runner.', file=sys.stderr)
            return 2
    executable = str(args.stand_in.resolve()) if args.stand_in else shutil.which(args.cli)
    if not executable or not Path(executable).exists():
        print(args.cli + ' not on the PATH.' if not args.stand_in else 'Stand-in not found: ' + str(args.stand_in), file=sys.stderr)
        return 2
    kit_version = (ROOT / 'VERSION').read_text(encoding='utf-8').strip()
    meta = {'kit': kit_version, 'installed_kit': None if args.config else state.get('version'), 'cli': args.cli,
            'cli_version': version_of(executable), 'model': args.model or 'CLI default', 'approval_mode': args.approval_mode,
            'retries': args.retries, 'timeout': args.timeout, 'simulated': bool(args.stand_in), 'baseline': args.baseline,
            'model_pinned': bool(args.model), 'runner_commit': runner_commit(), 'system': platform.system(), 'python': platform.python_version(),
            'repeat': args.repeat, 'seed': seed, 'corpus': args.corpus, 'usage_source': USAGE_SOURCES[args.cli] if args.usage else None,
            'activity_source': args.cli if args.activity else None,
            **({'configs': {label: configuration(c[1], c[2]) for label, c in configs.items()}} if args.config else {'config': configuration(state, installed)})}
    print('Kit ' + kit_version + ' | ' + args.cli + ' ' + str(meta['cli_version']) + ' | model ' + meta['model'] + (' | stand-in, no model' if args.stand_in else ''))
    results, failed, fixtures = [], 0, {}
    for label, case, repetition in units:
        home, state, _ = configs[label]
        unit = (label + ' | ' if label else '') + case['name'] + (' #' + str(repetition) if args.repeat > 1 else '')
        fixture = case.get('cwd')
        if fixture and fixture not in fixtures:
            fixtures[fixture] = tree_digest(args.fixtures / fixture)
        digests = {'corpus': case.get('corpus', 'regression'), 'case_sha256': case['case_sha256'], 'fixture_sha256': fixtures.get(fixture),
                   **({'config': label} if args.config else {}), **({'repetition': repetition} if campaign else {})}
        unmet = unmet_in(case, label)
        if unmet:
            print('[SKIP] ' + unit + ' — precondition: ' + '; '.join(unmet))
            results.append({'name': case['name'], 'status': 'SKIP', 'failures': unmet, 'attempts': 0, 'tokens': None, 'turns': 0, 'duration_s': 0.0, 'output': '', **digests})
            continue
        attempts, attempt_results = 0, []
        started, wall_started = time.monotonic(), time.time()
        while True:
            attempts += 1
            attempt_started = time.monotonic()
            output, failures, turns = run_case(case, home, int(case.get('timeout', args.timeout)), args.model, args.approval_mode, args.cli, executable, bool(args.stand_in), args.fixtures, args.usage)
            infra = bool(failures) and failures[0].startswith('ERROR')
            tokens, turns_tokens = case_tokens(output)
            attempt_results.append({'status': 'OK' if not failures else ('ERROR' if infra else 'FAIL'), 'failures': failures, 'tokens': tokens,
                                    'duration_s': round(time.monotonic() - attempt_started, 1)})
            if not infra or attempts > args.retries:
                break
        status = 'OK' if not failures else ('ERROR' if failures[0].startswith('ERROR') else 'FAIL')
        failed += bool(failures)
        if args.activity:
            activity, reason = unit_activity(args.cli, home, state, configs[label][2], wall_started, time.time() + 1)
            digests = {**digests, 'activity': activity, **({'activity_unavailable': reason} if reason else {})}
        duration = round(time.monotonic() - started, 1)
        print('[' + status + '] ' + unit + ('' if not failures else ' — ' + ' ; '.join(failures)) + (' (' + str(attempts) + ' attempts)' if attempts > 1 else '') + (' · ' + str(tokens) + ' tokens' if tokens is not None else ''))
        results.append({'name': case['name'], 'status': status, 'failures': failures, 'attempts': attempts, 'tokens': tokens, 'turns': turns, 'duration_s': duration, 'output': kept_output(output), 'attempt_results': attempt_results, **digests, **({'turns_tokens': turns_tokens} if turns_tokens else {}), **({'usage': case_usage(output)} if case_usage(output) else {}),
                        **({'turns_output': [kept_output(o) for o in turn_outputs(output)]} if turn_outputs(output) else {})})
    if args.report:
        args.report.write_text(json.dumps({'meta': meta, 'results': results}, ensure_ascii=False, indent=2), encoding='utf-8')
    ran = [r for r in results if r['status'] != 'SKIP']
    errors = sum(1 for r in ran if r['status'] == 'ERROR')
    print(str(sum(1 for r in ran if r['status'] == 'OK')) + '/' + str(len(ran)) + ' cases passed' + (', ' + str(errors) + ' with an infrastructure error' if errors else '')
          + (', ' + str(len(results) - len(ran)) + ' skipped (precondition)' if len(ran) != len(results) else '') + '.')
    if not ran or errors == len(ran):
        return 2
    return 1 if failed else 0

if __name__ == '__main__':
    raise SystemExit(main())
