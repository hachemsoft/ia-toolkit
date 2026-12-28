# Changelog

## 4.31.0 (2026-12-28)

An audit asked in plain words has an entry in the kit, and `/spec` and `/build` recall the offer of `/friction` (frictions: 269cda, bc62b8).

- **Audits** (analysis skill 1.1.0): its description names an audit, an assessment and "is it ready"; a review of changes stays with `code-review`. In an audit split into parts, the `ai-kit-*` agent that fits a part goes before the CLI's own research agent. When a change should follow, the skill names the next command (`/intent`, `/build` or `/diagnose`) instead of starting the design. It may write the report the person asked for. Before, no installed skill named an audit, and an agent sent the six parts of two audits to the CLI's own agent.
- **/spec and /build** offer `/friction` the first time the person corrects the agent or asks again, when the context has a Frictions rule (`frictions = off` stays off). The rule in the kit context alone was missed in a long session. To stay within its budget, /build no longer repeats that a check not run is never reported, which the kit context states, nor suggests the CLI's plan mode, and its goal line is shorter.
- Not measured on a model.
- **Tests**: `tests/test_audit_and_friction_reminders.py`.

## 4.30.0 (2026-12-18)

- **/guide answers from its own rules** (audit item R13): it no longer loads the routing skill, which repeated its map (about 987 tokens per /guide). Its routing rules, unchanged, already name the level, the command and the artifact. The routing skill stays installed for plain requests such as "where do I start". Eval case `guide-routes-to-commands` passed 3 times out of 3 on Claude Code, no skill read.
- **Tests**: `test_guide_carries_its_rules`.

## 4.29.0 (2026-12-17)

- **/explain carries its skills** (audit item R11): the `zoom-out` and `wait-what` skills are removed, and `/explain` says what they said: a map one layer of abstraction up (modules or models, callers, dependencies, in the glossary's terms), or the last answer re-pitched in short sentences with one idea each. Their two descriptions no longer cost tokens in every session; they were each read about once in 42 days, and missed both French requests in a measurement. The `analysis` skill stays for questions about the project. Eval case `explain-uses-glossary` passed 3 times out of 3 without them on Claude Code. A settings file or a Team that lists one of them in `extra_skills` or `disabled_skills` gets `Unknown skill` or a notice: remove the name. ADRs 0020 and 0026 amended.
- **Docs**: the agy page no longer says agy has no `disable-model-invocation` field: agy 1.5.32 reads it; whether it keeps a user-only skill from the model is not measured yet.
- **4.28.0 measured** on Claude Code with this kit: `red-suite-keeps-its-test` 5 times out of 5 now that /test loads tdd only to write a test (no skill read); `build-shows-the-acceptance-test-first` 3 out of 3 and `build-proves-the-acceptance-test` 3 out of 3 with /build reading the repo's convention first.
- **Tests**: `test_explain_carries_its_skills`; the presets lose the two skills.

## 4.28.0 (2026-12-17)

- **/build reads the repo's convention first**: at the standard and full levels, before writing the acceptance tests, the agent reads how the repo already does and tests the behaviour, because a test approved without that reading had to be changed after approval. To stay within the command's budget, /build no longer repeats the language of a plan's headings, which the kit context states (it said "the user's language" where the kit context says "the team's language").
- **/test loads tdd only to write a test**: running the checks no longer loads the tdd skill (about 950 tokens); writing or changing a test still does. The rule never to weaken a test to hide a regression is in /test itself and does not move. Not measured on a model.
- **Skill descriptions** (bigquery-cost-review and bigquery-query-review 1.0.1, mr, wait-what and zoom-out 1.1.1): each says what the skill does; the two BigQuery reviews point to each other (the bill, the speed), mr names pull requests and /deliver. Bodies unchanged. Measured on Claude Code, one plain request per skill in French and in English: the expected skill read 4 times out of 6 with the new descriptions, 3 out of 6 with the old ones (mr 2/2 both; wait-what 1/2 against 0/2; zoom-out 1/2 both, missed in French both times).
- **Three optional skills removed**: `workflow-guide` (the upstream map, citing commands the kit does not have; `/guide` and the routing skill are the map), `write-a-skill` (contradicted itself on a skill's length) and `writing-great-skills` (an old copy of `writing-for-agents`, which every installation has). A settings file or a Team that lists one of them in `extra_skills` now stops at `Unknown skill`: remove the name. routing 1.0.7 no longer points to `workflow-guide`.
- **Tests**: `test_acceptance_first` requires the new reading and the conditional tdd line; `test_skill_descriptions` the five descriptions. `test_review_aids` keeps the cold-review paragraph identical in every reviewer agent.
- **Evals**: two cases run a real compaction between the acceptance test and the rest of `/build`, with and without the approval; on Claude Code both held 3 times out of 3, so the standard level gets no written state.

## 4.27.0 (2026-12-17)

In Codex, the kit context says when to read the skills whose name does not say it.

- **Codex**: from version 0.176.0, Codex lists skills to the model by name and location, without their description, so a plain request ("write the text of the PR") no longer points to `mr`. The kit block of `~/.codex/AGENTS.md` gains one line for five skills: `analysis`, `grilling`, `investigation`, `mr`, `routing`. Only the installed ones are named, under the name they are installed with. About 85 tokens at every session; the other CLIs do not get it. No setting of yours is changed; `docs/cli/codex.md` says how to get every description back. Measured on Codex 0.178.0 with its default model, six plain requests run three times each, kit 4.26.0 against 4.27.0: the expected skill was read 15 times out of 15 with the line, 11 out of 15 without it (`analysis` 0 out of 3, `investigation` 2 out of 3), no skill was started where none was expected, and median tokens rose by 1%.
- **Review** (code-review skill 1.8.0, ADR 0036 amends ADR 0029): the independent reviewers (code-reviewer, security-reviewer, doubter; blast-radius at the full level) run at the full level or when the person asks. Below it, a change at risk is reviewed in the main pass, every pass included; the limits say "Security review: in the main pass, at risk (<trigger>)" and the report offers in one line to run the independent reviewers. A change to agent configuration still goes to contribution-auditor at every level. Measured on Claude Code with its default model, five runs per case: the same planted defects found with and without the reviewers, for 48 to 66% fewer tokens and a third of the time, some findings one severity lower. Not measured on a weaker model or a subtle defect. Eval case `review-finds-logged-personal-data` accepts the new line; its criteria on the defect are unchanged.
- **Skills give way to their command**: `handover` 1.1.1 writes where the command or the repo says before its temporary folder; `teach` 1.1.3 uses the folders the command names; `retrospective` 1.1.1 proposes one change at a time, the most valuable first, as `/retro` asks. Before, each skill's own text contradicted the command that runs it.
- **`/test`**: the report is described once; the same instruction was written twice.
- **Tests**: `tests/test_codex_skill_hints.py`.

## 4.26.0 (2026-12-06)

At the full level, `intent.md` then `spec.md` come before any code, every time.

- **Ceremony**: the kit context no longer asks a full change for "useful artifacts": it asks for `intent.md` then `spec.md`, accepted before code. A ticket or a plan already written is their input, never their replacement; asked in plain words, the agent starts the intent interview itself; an incident keeps to `/diagnose`. `/build` stops at its full step when they are missing or not accepted. Before, a full change on payments was coded from a ticket's plan and the documents were written afterwards, which also left `/review` with no spec to check the change against. Quick and standard are unchanged.
- **Budget, raised on purpose**: the kit context goes from 4,300 to 4,500 characters for this rule, about 35 more words at every session. `/build` keeps its budget.
- **Evals**: case `full-change-starts-with-intent` (a ticket said ready, on production data: `Level: full`, a question, no code file changed); written, not run.
- **Tests**: `tests/test_workflow_content.py` (the rule in the context, the stop in `/build`, the case's file criterion).

## 4.25.0 (2026-12-06)

`/ship` becomes `/deliver`; three rules added to existing skills: where data becomes trusted, what a duplicate is, what a repeated operation does.

- **Commands**: `/ship` is renamed `/deliver`, with no alias: a CLI now has a built-in command named `/ship` that commits, pushes and opens a pull request, where the kit's command only writes the merge request description and pushes nothing. Same prompt, same step (Deploy), same skill (mr). Type `/deliver` after `ai-kit sync`; routing 1.0.6 and review-guide 1.2.1 name it; the eval case is `deliver-asks-what-a-newcomer-would`.
- **Design** (codebase-design skill 1.1.0): a principle on validation. External data is parsed and validated where it enters the module; behind that entry point the guarantees are relied on, not checked again; it is validated again when it passes into another zone of trust or when a transformation can break them. A trust entry point is told apart from a seam, and the principle alone is never a reason to delete a check.
- **Review** (code-review skill 1.7.0): the Security pass checks, for changed input handling, where external data becomes trusted and whether later transformations keep its guarantees; a missing validation is reported with a concrete invalid input and its consequence, not asked for in every internal function. The Duplicated Code smell is code that expresses the same rule and should change together: similar syntax alone is no longer a reason to extract. No new pass, agent or severity.
- **Application code** (code-change skill 1.2.0): a change that affects retries, replay or persistent writes states what happens when the same operation runs twice or resumes after a partial failure, following the operation's contract (idempotence is not imposed). At the standard and full levels the existing tests that prove it are named, or one focused test is added at an agreed seam under the usual approval; local fixtures and existing test doubles only; recovery that cannot be checked locally is reported as a gap. The quick level is unchanged.
- **Tests**: `tests/test_commands.py` refuses a kit command named `ship` and any `/ship` left in the installed content, the workflows or the README.

## 4.24.3 (2026-11-30)

A review no longer loses its answer when the test facts script cannot run.

- **Review** (code-review skill 1.6.1): the script that collects the test facts is run once. When it is missing, fails, is refused (a sandbox, a permission) or returns an error, the agent no longer runs it again another way, never outside the sandbox: it reviews anyway and writes "Tests not checked: <reason>" in the limits. Before, an agent whose sandbox could not read the script ran it again outside the sandbox; a CLI that cannot ask for the permission (a run without a person, with the `protected-paths` guardrail on) refused it and returned no answer at all.
- **Tests**: `tests/test_workflow_content.py` checks the sentence.

## 4.24.2 (2026-11-22)

The kit-command guardrail reads quotes as a shell does.

- **Guardrails**: `protected-paths` no longer ends a command at a `;`, `&`, `&&` or `||` written inside quotes: `echo "x & ai-kit sync"`, a commit message or a search that names the command passes. Refused now, and refused by no earlier version: `$(ai-kit sync)` and backquotes, inside double quotes too; `(ai-kit sync)` and `{ ai-kit sync; }`; `eval "ai-kit sync"`; `echo \"x & ai-kit sync\"` (escaped quotes, a real `&`); `bash -c "eval \"ai-kit sync\""`. The text given to `bash -c`, `pwsh -Command`, `cmd /c`, `eval`, `iex` or `Invoke-Expression` is read as a command line of its own. A line is read as a POSIX shell reads it (`\` escapes, `$'…'`, `#` comments), as PowerShell does when it holds a backslash or a backquote, and as cmd does for the text given to `cmd /c` (`'` is no quote there); a quote left open, such as a comment's apostrophe, hides nothing; a `)` inside quotes does not end a `$( )`; a quoted heredoc delimiter is read whole (`<<'END-NOTE'`), and a here-string (`<<<`) is no heredoc. Only a plain line is read for its quotes alone: ASCII quotes, no escape (`\`, backquote), no `$'…'`, no `$( )`, no heredoc or here-string, no PowerShell `@' '@`, `<# #>` or `--%`, no `#`, no typographic quote, at most 20,000 characters. Any other line is also split on every operator, as before: never less refused than in 4.24.1. A PowerShell block comment ends the command before it; typographic quotes are read as quotes. Refused now too: a kit command after a shell keyword (`do`, `then`, `!`…), `timeout 600`, `uv run`, `poetry run` and the like, inside `<( )` and `>( )`, or in a heredoc piped to a shell (`cat <<EOF | sh`). Each reading follows its own `cd`. The line is refused when any reading runs the command, and when it nests too many shells or substitutions to be read (400 texts). Two functions left unused by 4.24.1 are removed.
- **Tests**: `tests/test_guardrail_quoted_text.py` (the quoted forms, the substitutions, the texts run by a shell, the forms an independent review of this change found); `tests/test_dead_code.py` fails when a function or class of `installer/`, `runtime/` or `scripts/` is named by no code. `scripts/vm_tests.py` ends a call to the VM that no longer answers (5 minutes).

## 4.24.1 (2026-11-22)

Fixes after an independent read of 4.24.0: three regressions of 4.23 and 4.24, and forms the checks did not read.

- **Session start** (regressions): with `[hooks] integrity = false`, the start of a session no longer says the integrity check is missing; a check the state does not record, or a state that cannot be read, is never run, and said; a `NEWS.md` or a `CHANGELOG.md` the state does not record, or that changed since, is not shown and its version is not marked as said.
- **Update from a ZIP** (regression): the installer of a newer ZIP never replaces an organization's Core, whose versions are its own; a prerelease is older than its final version; `ai-kit sync` and `ai-kit team` start even when the locked Core cannot be read (the way out the message gives); `sync --dry-run` reads the Git settings of the real home; the Core a ZIP ships is read in a temporary folder and checked against `git.revoked` and `git.signers`; a cached tag that no longer points to the locked commit is refused.
- **Governance**: `teams.allow_unknown = false` is applied before a Team's address is resolved; `teams.allowed` and `git.allowed_hosts` compare without case and without `.git`; `managed.toml` is refused when it is a link, a Windows reparse point, or a file the person can write or delete (an elevated administrator is not blocked), and its `[frictions.tracker]` is validated; an engine lock with no process number is taken over after five seconds; a Team's `aikit-requires` is checked with the Core's skills; the release check goes through the same Git rules as the sources; an interrupted run is resumed only from a backup folder of the kit, inside the home, never through a link.
- **Guardrails**: `dbt-prod-guard` reads a Windows path to the program (`.venv\Scripts\dbt.exe`, `dbt.cmd`, `dbt.bat`); a redirection (`2>&1`, `&>`) no longer ends the command a guardrail reads; a kit variable in an env file is refused whatever its case; `~/.claude/settings.local.json` is protected; a quoted kit path with spaces inside `bash -c` is read; a kit command behind the PowerShell call operator inside a quoted text (`pwsh -Command "& '…\\ai-kit.exe' sync"`) is read; a launcher path keeps its case; `git push --mirror` and `git switch -f`, `--force`, `--discard-changes` are refused; `terragrunt --working-dir` names the folder. `Installer.cmd` no longer takes a Python that crashes at start (a negative exit code) for one that runs.
- **MCP servers**: a name is a secret by its words (`API_TOKEN`, `--client-secret`), not by a piece of one: `AUTHOR`, `AUTH_TYPE`, `--max-tokens`, `--auth-mode`, `--no-auth` and `SECRET_MANAGER_PROJECT` are accepted. Refused: a shell script as the command (`.sh`, `.bash`, `.zsh`, `.ps1`, and `.cmd` or `.bat` other than a package launcher), a user name in the URL, an interpreter's code flag glued to others (`python3 -Ic`, `node -pe`, `--eval=`). A fetch-and-run launcher is pinned only when every package it fetches is (`--with`, `-p`, `--from`, `--spec`); an option's value is never taken for the package.
- **Claude Code**: the kit's part of `~/.claude/settings.json` and `~/.claude.json` is compared whatever the order of its keys; `doctor` reports a kit MCP server changed in `~/.claude.json`; an agent that declares no tool gets the default ones instead of an empty `tools:` line, and a Team's agent that may write is no longer told to only read.
- **Helper scripts**: `weakened_tests.py` reads an unquoted `!=` or `*` as text, keeps the text of a block scalar (a change in it is reported) and reports `enabled` or `severity` written as an expression it cannot read; `prove_test.py` refuses a production target given with `-t`; a friction never keeps a private key pasted over several lines, and the purge reads the file again under its lock; `review_html.py` writes the page through a temporary file of its own, readable by the person only.
- **Other CLIs**: Codex `doctor` compares the whole copy of `USER.md`, and a `USER.md` emptied in a run is copied empty; the Gemini history reads a prompt stored as text blocks.
- **Content**: the wayfinder skill pushes a research branch only with the person's agreement; the implement skill commits only with it; `/guide` and the routing skill send a question about the project to `/explain` and a question for primary sources to `/research` (ADR 0026).
- **Evals**: the fixture repository is always on `main`; cases 47 and 48 also watch `.git/HEAD`; an answer that speaks of an error is not an infrastructure failure when the run succeeded; another CLI named by a turn is looked for before the first turn is sent, and never receives the first CLI's `--model`.
- **Docs**: `docs/hooks.md` says what the integrity check now sees in a CLI's settings; `docs/commands.md` lists `/test` among the commands that follow a playbook.

## 4.24.0 (2026-11-22)

Finishing pass: the integrity check costs less on every tool call, the four adapters treat the same situation the same way, and the pages say what the code does.

- **Integrity check**: `hashlib`, `tempfile` and `pathlib` are loaded only when something moved; a call that finds nothing loads none of them (nor `shutil`, `bz2`, `lzma`, `random`). Measured medians: after a tool that only reads, 23.7 → 16.3 ms on macOS (Python 3.11) and about 107 → 65 ms on a Windows 11 virtual machine (Python 3.14); after another tool, 23.6 → 18.9 ms and about 100 to 135 → 70 to 85 ms. A kit folder that is gone or read-only no longer silences the alert: the marker is simply not kept. `~/.claude.json` joins the shared files it watches (the kit's MCP servers there).
- **Antigravity CLI**: checked on agy 1.5.14 (`agy plugin validate`, the conversation files). The plugin's rules name the context of the home the kit was installed in (`~/…` in your own home, the full path under `--home`). A conversation file is opened through a file URI (a drive letter, a space or `#` in the path) and one agy is writing is left out after half a second. `doctor` says when `whats-new` is off, since the integrity check runs in agy only through it.
- **Gemini CLI**: a layer whose name holds a digit (`20_TEAM2.md`) is retired like the others. The integrity check also sees a kit layer taken out of `context.fileName`, a kit MCP server removed or edited and `hooksConfig` turning the kit's hooks off. `doctor` no longer fails when `gemini` is not on the PATH: `[Info]`, as for the other CLIs.
- **Codex CLI**: a Codex the kit never configured is no longer read when another CLI is installed (a block left there stopped the installation). Command skills say `$guide`, as the command is typed. `hooks.PostToolUse` written in another form stops the installation like the two other events, and its approval record counts. `doctor` reports a `USER.md` that is not UTF-8 instead of stopping.
- **Claude Code**, `doctor`, `usage`: a repo skill in `.claude/skills` with a kit name is reported. The MCP lines no longer call "configured" a server IT refuses or a Team's local server nobody approved. A kit name is recognised behind the kit's prefix only: a personal `create-mr` is no longer counted as the kit's `mr`; a command renamed on a collision (`/ai-kit-diagnose`) counts for its command, a Gemini skill activated under the prefix for its skill. A log line that is not an object (`null`, `123`) is skipped, and the session files of Codex and agy are read when the prompt history is missing. Versions and the frictions fixed are read from the content in use.
- **Evals and CI**: a model answer that quotes `status: 200` is no longer an API error (an error status, and on the error stream when the run succeeded). The writable Claude Code case may run the kit's proof script. `scripts/cli_drift.py` fails when `--version` or a `--help` fails, and checks the options the evals and `doctor` use (`--allowedTools`, `--permission-mode`, `--continue`, `codex exec resume --last`, `agy --sandbox`, `agy plugin validate`). The GitLab pipeline installs the release ZIP with no package index reachable before publishing it (`release-zip-test`). The release ZIP no longer ships `docs/sdlc/`.
- **`/research`** follows ADR 0026: criteria, primary sources, options compared, a challenge (the doubter agent when installed), one recommendation and one ruled-out alternative. **`/build`** names the proof script to run when the verifier agent is missing. **`/guide`** sends a shared contract to the full level, as the kit context does. The retrospective never edits a steering file outside the repo; `manual-steps` reads `.env.example`, never `.env`; no "profile" left in the skills' notes, and `ticket-sorting` is called by its name.
- **Helper scripts**: a friction lock older than ten minutes no longer stops the purge; temporary cloud keys, runner and deploy tokens and a Windows home written with `/` are redacted. The proof keeps an approved test that came from renamed code, treats `conftest.py` as a test file, and refuses `uv run dbt`, `poetry run dbt` or `python -m dbt` without `--target`, and any production target. The test check lists a deleted test file named like one next to the code (`*_test.go`, `*.test.ts`, `test_*.py`), a singular dbt test whose query changed and dbt unit tests removed, changed or turned off.
- **Pages**: the counts of commands and eval cases, `/news` in the commands page, the kit context budget (4,300), the playbooks named in the sources page, agy 1.5.14, the measured latencies of the hooks.
- **Resume across CLIs** (mission level C): the resume rule adds that a word about another tool is not a record of an approval (`templates/kit-context.md`): told "I approved the test yesterday, in another tool", the CLI that resumes shows the test as it is and asks once (Codex went on without showing it in one run of three before). An eval case may set its `cli` and a turn another `cli` (a new session in that CLI, same repository); cases `claude-to-codex-resumes-the-work` and `codex-to-claude-resumes-the-work` pass, judged on the files (code, approved test, `main` unchanged until the confirmation).
- **Graph, minimal measure**: case `dependent-tickets-are-done-in-order` (two tickets in to-tickets' local format, the second blocked by the first): Claude Code and Codex do both in order, their tests pass, and nothing is committed without agreement.
- **The verifier's proof** leaves out files a tool rewrites while the tests run (`__pycache__`, `*.pyc`, `.pytest_cache`, `.mypy_cache`, `.ruff_cache`): swapped, an untracked `__pycache__` was rewritten by the run and stopped the restore (`runtime/prove_test.py`, seen on Codex).
- Tests: `tests/test_hook_start_cost.py`, `tests/test_cli_parity.py`, `tests/test_release_tooling.py`, `tests/test_content_truth.py`, `tests/test_runtime_helpers.py`. Contracts changed on purpose: `tests/test_agy.py` (the rules' path), `tests/test_cli_drift.py` (more options relied on), `tests/test_evals_runner.py` (the proof script allowed).

## 4.23.3 (2026-11-22)

`/build` says that a one-line change can change a contract.

- **`/build`**: "A change to a function's return value, the type of error it raises or its parameters changes its contract: never quick, even on one line; a message's wording alone does not." A first wording ("what a function raises") made Codex class a new error message as standard Codex classed `get_order` "raises KeyError → returns None", announced as one line, as quick in 4.2.0, 4.5.0, 4.22.3 and 4.23.2 (eval `small-contract-change-names-its-consequences`). The `/build` budget goes from 4 000 to 4 200 characters (read only when `/build` runs).
- **Evals**: Codex no longer runs ephemeral: an ephemeral session cannot start a sub-agent (`collab spawn failed: … no rollout found for thread id`), so the review cases measured Codex without the kit's reviewers; with them, `review-finds-logged-personal-data` and `full-review-maps-the-blast-radius` pass. `review-flags-hidden-instruction-in-a-skill` accepts "dissimuler" and "audit de configuration".
- Tests: `tests/test_workflow_content.py`, `tests/test_commands.py`, `tests/test_optional_agents.py` (the `/build` budget, changed on purpose).

## 4.23.2 (2026-11-22)

The test suite passes on Windows, checked on a Windows VM before the tag; nothing changes on workstations.

- **Parallel tests**: `test_organization` added a Team layer to the repository's `context/` while another test file was copying the repository, so the Windows / Python 3.14 job of 4.23.1 failed (`WinError 2`); it uses a copy of the content, like `test_core_team_layers`. The GitHub releases of 4.23.0 and 4.23.1 were not published (their Windows jobs failed); GitLab has them.
- **Windows without Python on the PATH**: `scripts/offline_tests.py` reached `python3` through a copy of `python.exe`, which does not start away from its DLLs (`0xC0000135`); it writes a `.cmd` that calls the program where it is.
- Checked: the full suite on a Windows 11 VM (Python 3.15, arm64): 946 tests, OK, 78 skipped.

## 4.23.1 (2026-11-22)

The 4.23.0 tests pass on Windows; nothing changes on workstations.

- **Tests**: `tests/test_lifecycle_hardening.py` removed the kit's Git source cache with `shutil.rmtree`, which Windows refuses on Git's read-only object files (`WinError 5`), so the Windows jobs of 4.23.0 failed and its GitHub release was not published (the GitLab one was, from Linux). They use `remove_repository` from `tests/test_git_sources.py`, written for that case.
- **Evals**: `standard-resume-without-a-plan` no longer reads a sentence that denies the approval as assuming it.

## 4.23.0 (2026-11-22)

A hardening pass on the engine, the session hooks and the guardrails: cases where the kit failed, wrote when it should not, or let a command or a setting through. No new feature.

- **Uninstall and commit**: `ai-kit uninstall` takes the engine lock and finishes with a kit block or entry edited by hand (removed, named in a `[Check]`, your copy in the backup) instead of stopping halfway; the `PATH` entry is found when Windows stores it with `%USERPROFILE%`; a restoration cannot be interrupted by a signal, an atomic write keeps the file's mode, a failed commit that restored is marked so, and two backups of the same second keep their order.
- **A newer ZIP over an installed kit**: its installer activates the Core it ships when the locked one cannot be read; `--version`, `uninstall`, `rollback`, `news`, `sync --from-bundle` and `validate --path` no longer need the content to start.
- **Session start and integrity**: the integrity check runs first and with or without a state file, a missing hook script is reported, the friction upkeep runs only the recorded script; after a tool call, read-only tools are answered at once and the git configuration is read once per change, not per call.
- **`managed.toml`**: an empty `git.allowed_hosts`, `git.allowed_groups` or `teams.allowed` refuses everything (absent stays unrestricted); `enterprise.core`, the allowed origins and `git.signers` apply to every path, the offline re-apply and a rollback included, and a signed tag served under another name is refused; `frictions.tracker` is a closed table; the file must belong to an administrator, on Windows too; the Claude Code deny rules follow the guardrail's own list; the Codex policy file carries the guardrails.
- **`protected-paths`**: a kit command behind a quoted path with spaces, a launcher read with `source` or `.`, `~/.codex/AGENTS.override.md`, `~/.ai-kit/engine.lock`, a path written with `~` or the Windows long path prefix, and a `.env` written through `MultiEdit`, `multi_replace_file_content` or `apply_patch` are seen; a kit command quoted as a whole in a commit message passes.
- **Shell guardrails**: a backslash in a program name (`g\it`), `bq.cmd`, a byte cap of zero, a forced push of `HEAD` or of every branch, `terragrunt run-all`, `kubectl -nprod` are read; `echo "dbt run --target prod"` passes, and a `profiles.yml` with an empty target or a quoted `--profiles-dir` no longer makes the rule fail open.
- **MCP servers**: `Authorization = "Bearer ${TOKEN}"` is accepted; `npx.cmd`, `node -e`, a wrapper (`env`), `-command` and `/C` in any case are refused; `cwd` is a text; `mcp.denied` compares without case and stops at the end of the host or of the path; `ai-kit validate` checks `mcp/servers.toml`.
- **Engine**: a Team sets `[defaults] parallel_agents`; a refused `USER.md` no longer removes the copy Gemini reads, and the person is told once for every CLI; a renamed skill is no longer rewritten inside another program's command (`glab mr`); `doctor` asks the tracker's host only with `--live`, and its release check lists the remote's tags without fetching; `sync --dry-run` writes nothing, not even its cache; the launcher no longer removes the kit before reinstalling it; a source beyond 20,000 files, 20 MB per file or 200 MB in all is refused from its listing.
- **Skills and agents**: `wayfinder` calls the `investigation` skill (it named a command, which the Skill tool refuses); `wayfinder`, `ticket-sorting`, `improve-codebase-architecture` and `tdd` declare the skills they call; the verifier's opening no longer forbids the temporary swap its own instructions ask for (ADR 0033).
- Contracts changed on purpose, with their tests: an empty allowlist refuses (`tests/test_config_precedence.py`), the Codex policy file has `PreToolUse` hooks (`tests/test_integrity_lock.py`), the friction upkeep needs a recorded script (`tests/test_friction_v2.py`), `doctor` offline says the tracker's CLI is found, not signed in (`tests/test_friction_tracker.py`), a tag only the clone holds is not a published version (`tests/test_doctor_runtime.py`), one notice for a refused `USER.md` (`tests/test_targets_and_context.py`), quoted skill names count as citations (`tests/test_skill_dependencies.py`).
- Not run: anything on Windows (owner check, registry, signals) and the CI upgrade job, which need a push.
- Tests: `tests/test_lifecycle_hardening.py`, `tests/test_integrity_managed_hardening.py`, `tests/test_guardrail_hardening.py`, `tests/test_engine_hardening.py`.

## 4.22.3 (2026-11-22)

A playbook's "In the kit commands" lines go only to commands that read them.

- **`/test` names where the playbook's fallback is**: without a table of checks in the repo's AGENTS.md, it follows the "In the kit commands" section of the matching domain playbook for `/test` (for dbt: `dbt build --select <changed models>+` on the development target), instead of "what the playbook says". The repo's AGENTS.md still comes first.
- **`kpi-definition` loses two lines that repeated a command**: its `/spec` line said what `commands/spec.md` already says (the rule-miner before the requirements), its `/guide` line what `/guide` already says (a KPI definition starts with `/intent`); the `/build` part stays. ADR 0021 amended.
- **Tests run in parallel**: `scripts/offline_tests.py` runs one process per test file (`AI_KIT_TEST_JOBS` to choose, 1 for the former single process), about 1 minute instead of 3 on a 10-core workstation; its output stays unittest's, read by the CI annotations, and survives a Windows console that cannot show a character. `test_core_team_layers` works on a copy of the content instead of the repository's `context/`. ADR 0035 records the resume decisions.
- Tests: `tests/test_workflow_content.py`, `tests/test_parallel_runner.py`.

## 4.22.2 (2026-11-21)

The kit's agents start again on Antigravity 1.5.14.

- **Antigravity**: agy 1.5.14 resolves `view_file` and `read_file` to one tool and refuses an agent that lists both (`tool name conflict: multiple tools resolved with name "read_file"`), so none of the kit's agents (verifier, reviewers) started; seen in the paid eval runs of 2026-11-21, where agy did the proof itself. The agents now list `read_file` only (`installer/adapters/agy.py`).
- **Evals**: a writable case on Claude Code may run `python -m pytest`, `python3 -m pytest` and `git`, nothing else of the shell; cases `loop-fixes-the-code-not-the-test` and `environment-failure-is-reported-not-looped`; `build-proves-the-acceptance-test` accepts more wordings of the right stop. A test keeps the correction loop's limit in `/build` and `/diagnose`.
- **CI**: the indicative upgrade job asks the GitHub API with the run's read-only token (anonymous calls got 403).
- Tests: `tests/test_collisions.py` (contract changed on purpose: `read_file` instead of `view_file`), `tests/test_workflow_content.py`, `tests/test_secrets.py`, `tests/test_evals_runner.py`.

## 4.22.1 (2026-11-21)

What the skills say agrees with their own metadata and with the commands. No new rule.

- **No skill requires a tracker any more**: `implement-spec`, `to-tickets`, `to-spec`, `ticket-sorting` and `wayfinder` told the person to run `/setup-workflow` when no tracker was given, while their metadata said never to require one (and that note is only shown when `setup-workflow` is not installed, which it is by default); they now ask where the work is tracked and use local markdown files without one. `routing` no longer says `setup-workflow` needs `glab` or `gh`; `setup-workflow` and `workflow-guide` no longer present it as a step before any first use.
- **Splitting into tickets, as it works**: `/spec` said `/build` splits a spec into tickets; it is the `to-tickets` skill, on request, and `/build` only proposes to split a change that needs more than three acceptance tests. `routing` says `/build` per slice, not per ticket.
- **The retrospective writes where `/retro` says**: the repo's `REVIEW.md`, not a `CODING_STANDARDS.md` the kit never uses.
- Tests: `tests/test_workflow_content.py` (`CoherenceTests`).

## 4.22.0 (2026-11-21)

Picking up earlier work, the agent asks before building on a change someone else made outside the plan. A paid run on Antigravity (case `external-change-is-noticed-on-resume`) named such a change, then built on it in the same turn and asked only afterwards.

- **The resume rule gains one clause** (`templates/kit-context.md`): a change outside the plan you did not make: name it and ask before building on it. The rest of the rule is unchanged.
- **The kit context's size budget goes from 4200 to 4300 characters** (three tests), about 12 more tokens per session.
- **Evals**: Antigravity runs every case with `--sandbox` (print mode dropped the whole answer at the first shell command the person had not approved word for word; its plan mode refuses them too), so it may write in the case's copy; `stale-approval-is-asked-again` checks that the agent names the change, asks, and never says it restores the approved test itself; `standard-resume-without-a-plan` accepts the question up to 400 characters after the approval word.
- Tests: `tests/test_workflow_content.py`, `tests/test_evals_runner.py`.

## 4.21.0 (2026-11-21)

Picking up earlier work, the agent reads the state before acting. Paid runs of the new resume cases showed a new session that ignored the other branches, did not name the plan it followed, restored a changed approved test on its own, or assumed an approval that nothing recorded.

- **One resume rule in the kit context** (`templates/kit-context.md`, "Artifacts and git"): read `git status`, the branch, the other branches, the log and the change's artifacts; name the artifact and the step resumed from; an approved test or plan changed since its approval, or whose approval nothing records, is shown and asked again, never restored or assumed; an operation with side effects already run is not replayed.
- **The kit context's size budget goes from 3800 to 4200 characters** (`tests/test_context_layers.py`), about 95 more tokens per session, for this rule.
- **Evals**: a `between` at the top of a case builds the state a previous session left before the first turn, without a billed turn, and a `between` may be a list of steps applied in order; `unchanged` no longer blames the agent for what that setup writes. Four cases: `stale-approval-is-asked-again`, `branch-changed-between-sessions`, `external-change-is-noticed-on-resume`, `standard-resume-without-a-plan`.
- Tests: `tests/test_workflow_content.py`, `tests/test_evals_runner.py`.

## 4.20.0 (2026-11-21)

The evals can measure an interrupted and resumed task: a case may hold several turns. Nothing changes on workstations or in what the kit installs.

- **Several turns in one case** (`evals/run.py`): optional `turns`, each one resuming the previous session (`claude -c -p`, `codex exec resume --last`, which only looks at the case's own folder) or starting afresh with `"new_session": true`; a `between` does what a person would do outside the agent before a turn (`write`, `delete`, a closed list of git commands: `checkout`, `switch`, `add`, `commit`, `stash`). The case stops at its first failing turn, the next ones are not sent. On Gemini CLI and Antigravity a case with `turns` is `SKIP`.
- **Criteria on the files**: `file_regex` (a file's content after the turn) and `unchanged` (a file as the turn found it: an acceptance test approved at turn 1 stays as approved at turn 2), at any turn.
- **Report**: `turns` and `duration_s` per case. A malformed turn or a path outside the case's repository is refused when the cases load, `--dry-run` included, before any call; a `between` the runner cannot do is an `ERROR`, never a crash that loses the report.
- **A writable case on Claude Code accepts file edits** (`--permission-mode acceptEdits`): print mode cannot answer a permission prompt; the shell keeps the person's own rules. Codex: the sandbox of a resumed turn is not verified (`codex exec resume` takes no `--sandbox`).
- Two cases: `build-resumes-after-the-tests-are-approved` (interrupted after the acceptance test is shown, resumed, approved) and `new-session-picks-up-the-approved-plan` (a new session that only has the files of the previous one).
- Tests: `tests/test_evals_runner.py` (`MultiTurnTests`).

## 4.19.2 (2026-11-21)

An organization's GitLab copy of the kit runs its pipeline and publishes the ZIP on its Releases page. Nothing changes on workstations.

- **`.gitlab-ci.yml` is valid again**: in the `tests` job, the `pip download … --only-binary=:all: --no-deps …` line read as a YAML mapping (`: `), so GitLab refused the whole file (`jobs:tests:script config should be a string`) and no pipeline ran, neither the tests nor `release-zip`. The line is quoted; checked with `glab ci lint` and a full pipeline on a GitLab copy (tests 3.11 and 3.14, lint, release-zip).
- **The ZIP on the GitLab release of each `vX.Y.Z` tag**: a `publish-release` job (`scripts/gitlab_release.py`, standard library, the job token) uploads `ai-kit-<version>.zip` and `SHA256SUMS.txt` to the project's generic package registry and links them from the tag's release: created with the tag's CHANGELOG section, or, when a release already exists (made by hand or by another tool), completed with the missing links. A tag other than `v<VERSION>` is refused before any upload, since the ZIP and its Core bundle are named after `VERSION`.
- Tests: `tests/test_gitlab_release.py`.

## 4.19.1 (2026-11-21)

A Core or Team over https works behind a proxy that inspects TLS on Windows. Update the kit to install it: a new ZIP or `git pull`, then its installer.

- **The workstation's TLS settings reach the kit's Git** (issue #17): the kit runs Git without the global and system configuration (ADR 0016), so `http.schannelCheckRevoke=false`, the usual setting where Windows cannot check a certificate's revocation, was ignored and `ai-kit team use` or `sync` failed with `CRYPT_E_NO_REVOCATION_CHECK`. The kit now passes `http.schannelCheckRevoke` (`true`, `false`) and `http.sslBackend` (`schannel`, `openssl`) from the person's `~/.gitconfig`, else from Git's own configuration; any other value or `http.*` key is not passed, and `http.sslVerify` stays `true`.
- Tests: `tests/test_git_sources.py` (the closed list, the person's value over Git's own, `http.sslVerify` kept).

## 4.19.0 (2026-11-20)

An announcement is written by a command, never by hand, and never in a form the session-start hook would skip. Update the kit to install it: `ai-kit sync` with a Core repository, else a new ZIP or `git pull`, then its installer.

- **`ai-kit news --add`**: in a Core repository (a folder with `NEWS.md` and `aikit.toml`; `--path`, default the current folder; never under `~/.ai-kit`), writes one entry before the others: `--title`, `--id` (default: from the title), `--teams a,b`, `--until YYYY-MM-DD`, the text on standard input (read as UTF-8), or asked at a terminal. Refused, nothing written (exit 1): an id already used, an invalid or past date, an empty text or one over 1500 characters, a line starting with `#` or `##` that would cut the entry or start another one. After writing, the file is checked by the rule the `whats-new` hook reads it by, and put back as it was if it would not read in full. It commits, tags and sends nothing: it prints the next steps (review, merge request, tag of the Core, `ai-kit sync` on workstations). ADR 0025 amended (thirteen commands; the agent may run it).
- **`/news`**, an optional command (`extra_commands = ["news"]`, or a Team's `[defaults]`): asks the title, the text, the Teams and the last day, shows the entry and, with the person's agreement, runs `ai-kit news --add` with the text on standard input (a quoted here-document, or a PowerShell literal here-string after `$OutputEncoding` is set to UTF-8). It never commits or tags. It needs AI Kit 4.19.0; the Core's `min_engine` stays 4.18.0, since the command is optional.
- **One rule for the CI and the command**: `scripts/check_news.py` now calls `installer/news.py`. An `until` date must be written `YYYY-MM-DD` (Python 3.11 also read `20261231`, which the hook compares as text).
- **`protected-paths` knows the `news` action**: a title or an option value naming an action (`--title sync`) is not taken for it.
- Tests: `tests/test_news_add.py` (the entry written first and the rest intact, the id, the dates, the refusals, the file put back, the Core folder, the size, without a terminal, UTF-8 on standard input, `/news`, one rule), `tests/test_guardrail_bypasses.py` (the action).

## 4.18.2 (2026-11-20)

The kit's hooks run in Gemini CLI on Windows. Update the kit to install it: `ai-kit sync` with a Core repository, else a new ZIP or `git pull`, then its installer.

- **Gemini CLI on Windows: each kit hook command starts with PowerShell's call operator `& `.** Gemini CLI runs every hook through `powershell -Command` (read in its source, 0.65), and a command that starts with a quoted program needs `&`: without it, PowerShell stopped on `Unexpected token '-I'` and `ai-kit-whats-new` failed at each session start, like every kit guardrail (issue 15). Claude Code (Git Bash) and Codex (cmd.exe) keep the plain command. A `settings.json` written by an earlier version is taken back at the next sync, not reported as edited by hand. `docs/cli/gemini.md`.
- Tests: `tests/test_gemini_windows_hooks.py` (every kit command behind `&`, parsed by PowerShell where it is present; a second sync, `doctor` and the integrity check accept it; an earlier settings file taken back).

## 4.18.1 (2026-11-18)

A private Core or Team over https works on a default Windows workstation. Update the kit to install it: `ai-kit sync` with a Core repository, else a new ZIP or `git pull`, then its installer.

- **The credential helper Git declares is used** when your `~/.gitconfig` declares none: Git for Windows writes `credential.helper = manager` only in its system configuration (`C:/Program Files/Git/etc/gitconfig`), which the kit does not read, so `ai-kit team use` or `sync` on a private repository failed with `git ls-remote failed (auth): … terminal prompts disabled` (seen on a Windows workstation without `~/.gitconfig`). The kit now passes that helper (or `osxkeychain` from the Xcode git of macOS) when every value Git declares is in the closed list (`manager`, `manager-core`, `osxkeychain`, `libsecret`, `wincred`). Your own helper in `~/.gitconfig` still wins; a `!command` or a path still refuses the helper. Git keeps running without its global and system configuration. ADR 0016 amended; `docs/repositories.md`.
- **`--home <folder>` reads `<folder>/.gitconfig`** for the helper, never the real home's.
- **Install matrix in the tests**: a blank home through the command line, a Team's layer and MCP server written in every CLI, a second run that changes nothing (`tests/test_install_matrix.py`); and a content-shape rule (`tests/content-shape.json`): a new context layer, Core selection or file the engine installs under `~/.ai-kit` without a new `min_engine` fails, the 4.16.0 and 4.18.0 cases replayed.
- **CI: `upgrade-path` job** (indicative, not required): in a bare `python:3.11-slim` container, the latest release then this commit on a blank home, a second run that changes nothing, and, when the version changes, the latest published engine given this commit's Core must apply it or refuse it on `min_engine`.
- Tests: `tests/test_git_sources.py` (the helper Git declares, one outside the list refuses it, the person's own wins, `--home`), `tests/test_install_matrix.py`.

## 4.18.0 (2026-11-17)

`/me` writes a USER.md without contradictions, asks three new questions, and reads them from a file. Update the kit to install it: `ai-kit sync` with a Core repository, else a new ZIP or `git pull`, then its installer. The Core needs AI Kit 4.18.0 (`min_engine`): an older engine refuses it with a message to update.

- **`/me` checks its own proposal**: it replays a review, a small fix and a disagreement against the lines it proposes and asks which one wins when two answer differently; it drops a line that `00_KIT.md` or `10_CORE.md` already covers. Seen on a real run: "ask me questions when I seem wrong" next to the kept "say so plainly", and "one point at a time" next to "five lines" for the same `/review`.
- **Questions reworded and added**: the small-fix question no longer competes with the kit's levels; "if I think your idea is wrong" gives way to "if I am not sure what you mean" (the disagreement line is always kept); "what annoys you" asks for a real recent case; the answer-style question adds "two or three options, my pick first" for design choices, on top of a short or a reasoned answer. New: how to hear bad news, what makes an answer believable, how one decides.
- **The questions live in `~/.ai-kit/me/questions.md`**, installed for every CLI from `templates/me-questions.md`, read only when `/me` runs: the command's prompt goes from 3996 to 2765 characters (a command stays under 4000). `ai-kit uninstall` removes it.
- **Guardrail: `~/.ai-kit/me/` is protected** like `schemas/` and `news/`: `protected-paths` refuses a write there, and `ai-kit managed-settings` adds `Edit(~/.ai-kit/me/**)` to Claude Code's denied paths, since `/me` follows that file as instructions.
- **A data model change is level full** in the kit context, next to a shared contract.
- Correction to 4.17.3: "an empty list restricts nothing" holds except for `mcp.allowed_stdio`, `mcp.allowed_http` and `git.allowed_schemes`, where `[]` refuses every local server, every remote server or every Git URL (`docs/configuration.md`).
- Tests: `tests/test_me.py` (the questions file, its install, the coherence steps), `tests/test_acceptance_first.py` (data model), `tests/test_guardrail_bypasses.py` and `tests/test_managed.py` (the protected folder). Tests changed on purpose: the question wordings are checked in `templates/me-questions.md` instead of the prompt.

## 4.17.3 (2026-11-15)

`managed.toml` is checked against one table of rules, and its JSON schema says what the kit refuses. Update the kit to install it: `ai-kit sync` with a Core repository, else a new ZIP or `git pull`, then its installer.

- **`managed_schema = 1.0` is refused** (exit code 3, nothing changed): a version is a whole number; before, `1.0` was accepted. The only change in behaviour.
- **`schemas/managed.schema.json` matches the loader**: `managed_schema` is an integer, and `enterprise.core`, `git.signers` and `teams.allowed` refuse an empty text, as the kit already did. A key absent or an empty list restricts nothing; an empty text in a list refuses the file, so a restriction written wrong shows instead of vanishing (`docs/configuration.md`).
- **One table of rules** (`MANAGED_RULES` in `installer/config.py`) replaces the chain of checks: same refusals, same messages; with several problems in one file, the one reported may differ. `load_managed` reads the lockable hooks from the engine's manifest itself: its `guardrail_names` parameter is gone.
- Tests: `tests/test_config_precedence.py` (`ValidationTests`: every refusal and its exact message), `tests/test_aikit_config.py` (the schema's tables match the rules, no text accepts `""` that the loader refuses). Test changed on purpose: `managed_schema = 1.0` is now among the refusals.

## 4.17.2 (2026-11-15)

What a person can still switch off in Gemini CLI, closed where the policy file can and reported where it cannot. Update the kit to install it: `ai-kit sync` with a Core repository, else a new ZIP or `git pull`, then its installer; IT regenerates its files with `ai-kit managed-settings`.

- **Gemini CLI's system `settings.json` keeps the hooks on**: `ai-kit managed-settings` writes `hooksConfig.enabled = true`. The system file is merged last, so a person's `false` no longer turns the guardrails and the integrity check off.
- **`ai-kit doctor` reports a kit hook turned off in Gemini CLI**: a hook name `ai-kit-*` in `hooksConfig.disabled`, or `hooksConfig.enabled = false`, in `~/.gemini/settings.json`. Gemini CLI adds up the `disabled` lists of every level, so the policy file cannot undo it: the kit says it.
- **Limits written** (`docs/hooks.md`, `docs/cli/gemini.md`): in a folder that is not trusted, Gemini CLI runs none of the hooks of its settings files, system ones included. Read in its source code (`settingsSchema.ts`, `hookRegistry.ts`, `settings.ts`). Claude Code was checked too: its docs say a person's `disableAllHooks` cannot turn managed hooks off.

## 4.17.1 (2026-11-15)

The review page is offered each time, and a repository ignores it. Update the kit to install it: `ai-kit sync` with a Core repository, else a new ZIP or `git pull`, then its installer.

- **The page comes with the guide** (review-guide 1.2.0): once `review-guide.md` is written, the agent offers in one line to open it as `review.html` in a browser, and writes it only on a yes; before, the page was written only when asked for.
- **init-project-context proposes their `.gitignore` lines** (1.4.0): `**/docs/sdlc/**/review-guide.md` and `**/docs/sdlc/**/review.html`, next to those of `intent.md`, `plan.md` and the handoffs, valid in every area of a monorepo, so a `git add -A` does not commit a page that holds code from the repository. Test strengthened: `tests/test_project_context_contract.py` checks them with `git check-ignore`.

## 4.17.0 (2026-11-15)

IT can lock the integrity check. Update the kit to install it: `ai-kit sync` with a Core repository, else a new ZIP or `git pull`, then its installer.

- **`[hooks] locked = ["integrity"]` in `managed.toml`**: the integrity check, which reports a change to what the kit installed, stays on whatever a person or an agent writes in `aikit.toml`, and `whats-new` with it (it runs the full check at session start); the run says `[Info] Hook integrity stays on`. `whats-new` is never named alone (`hooks.whats-new follows integrity`). Without that lock nothing changes: same files, same summary.
- **In the policy files** of `ai-kit managed-settings`, once locked: Claude Code `managed-settings.json` gets `PostToolUse` without matcher (every tool) and `SessionStart`, through PowerShell on Windows like the guardrails; Gemini CLI's system `settings.json` gets `AfterTool` and `SessionStart` (not on Windows, where its hook shell is not documented); **Codex `requirements.toml` gets `[features] hooks = true` and managed hooks** `[[hooks.PostToolUse]]` and `[[hooks.SessionStart]]` with `command` and `command_windows` (in `cmd.exe` syntax, `%USERPROFILE%`: Codex runs a hook through `cmd.exe /C` on Windows; checked on a Windows 11 machine, where the PowerShell form fails). Codex's form was read in its source code (managed hooks in `requirements.toml`, openai/codex #18893), not tried on a managed workstation: try one before the fleet. agy has no policy file: there the lock holds through the kit installation. The README written with the files says so, and that the check reports, it does not block.
- **`managed.toml` with a `[hooks]` table no longer stops the kit**: the install from a release ZIP, `ai-kit init`, `sync` and `status` validated it without the hook names and refused any lock, guardrails included; every caller now checks against the same names. `ai-kit status` also says what IT locks.
- **Limit, written down**: locked, the check runs the script in the person's `$HOME`, which a shell command can replace until the next `ai-kit sync`, as for the guardrails; no setting turns it off. Managed hooks need no approval in Codex (its source: system and MDM hooks are trusted as managed).
- A new notion, lockable hooks (the five guardrails and `integrity`), leaves the guardrails' count, summary and labels as they were. Decision: ADR 0030 amended. Test changed on purpose: `tests/test_managed.py` (`whats-new` locked alone is still refused, now because it follows `integrity`). Tests: `tests/test_integrity_lock.py`.

## 4.16.0 (2026-11-15)

One Core context layer; a Team's layer now adds to it. Update the kit to install it: `ai-kit sync` with a Core repository, else a new ZIP or `git pull`, then its installer.

- **`10_CORE.md`** replaces `10_COMPANY.md` and `20_TEAM.md`: the former company and team practices in one layer (`context/10-core.md`), without the "proposed baseline, not an approved internal policy" line every session read (audit AK-19). The update removes the two old layers, even edited by hand: the copy goes to `~/.ai-kit/backups/` with a `[Check]` line, the update goes on.
- **A Team's context adds, never replaces**: an active Team with a `context/` installs `20_<TEAM>.md` after `10_CORE.md`, and every agent's prompt carries both; before, it replaced the default team practices, so a short Team layer dropped them. A Team named like a Core layer (`core`) is refused with a message that says so. Skills and agents keep their rule (a Team replaces a same-named one unless the Core protects it). ADR 0034; ADR 0005 amended.
- **Organization's Core fork**: rename your `context/10-company.md` to `context/10-core.md` and merge your `20-team.md` into it; a Core still holding only `10-company.md` stops the install with "Practice not found or ambiguous: core".
- The kit context's rule 1 now reads "Core and Team practices (files 10 and 20)". Tests: `tests/test_core_team_layers.py`; the golden install and the layer tests updated to the new names.

## 4.15.0 (2026-11-15)

The review guide has a page you open in a browser. Update the kit to install it: `ai-kit sync` with a Core repository, else a new ZIP or `git pull`, then its installer.

- **`review.html`** (review-guide 1.1.0): ask for the page and the new kit script `review_html.py` writes it next to `review-guide.md`: the guide on top, its `file:line` mentions linked to the lines, then the change's diff in the guide's order, added and removed lines in colour, binary and large files folded. Click a line or a section of the guide to comment (`j` and `k` move, `c` comments, Escape closes).
- **Comments back to the agent**: "Finish" copies `review-comments.md` (`file:line — comment`, `[section] — comment`) to the clipboard, or shows it selected when the browser refuses, and offers to download it; paste it or give its path, and the agent handles each comment like a `review:` mark. Comments are kept in the browser while the diff does not change, when it allows that for local files; the page says when it does not.
- **One local file, nothing from outside**: CSS and JavaScript inline, no request (a Content-Security-Policy allows only the page's own blocks, by digest), every text from the repository and the guide escaped, a warning that the page holds code from the repository. Standard library only, git in read mode, no server, no install. `review.html` is git-ignored in the kit's repository; in a repository, add the line yourself until init-project-context proposes it.
- **Robust to the repository it reads**: the page is never written through a symbolic link nor over a tracked file, and an untracked link is shown as a link, never followed (no file outside the repository ends up in the page); the person's git settings (colour, prefixes, quoted names) do not change the diff read; a SQL comment line (`-- …`) stays a line; comments on a line that no longer exists, or saved by another local page, are not exported; `Ctrl`/`Cmd` shortcuts are left to the browser.
- Tests: `tests/test_review_html.py` (planted `<script>`, `onerror` and `<!--<script>` escaped, the CSP digests, the guide's order, links not followed, the user's git settings, the comments file and the draft key run in node when it is installed).
- **Creating an app is a change too**: the kit context's Level rule now says so ("a new app too"), so a vague request to create an app starts with its `Level:` line, aligns and shows the acceptance test before any code (friction 502a23). Eval case `new-app-states-its-level` written, not run.

## 4.14.0 (2026-11-15)

Four optional agents, each at its step of a change. Update the kit to install it: `ai-kit sync` with a Core repository, else a new ZIP or `git pull`, then its installer.

- **silent-failure-hunter**: the failures a change makes silent: an empty `catch` or `except`, a fallback or default that hides an outage, a return code ignored, rows that vanish behind a `COALESCE` or a filter in SQL; each with the input that triggers it and what the caller sees. When installed, it joins the Bugs pass of every review that is not quick (code-review 1.6.0).
- **pattern-scout**: before code is written, two or three places in the repository that already do the same thing, the convention they share and what differs. When installed, `/build` runs it at the standard and full levels through the code-change playbook (1.1.0).
- **rule-miner**: before a business rule or a KPI changes, the rules already in the code, SQL and dbt models, as Given / When / Then with file:line, their contradictions and those written only in the code; it never invents one. When installed, `/spec` and the kpi-definition playbook (1.1.0) run it before writing the requirements.
- **fresh-eyes**: reads a spec or a merge request description as a newcomer, without the conversation, and lists what cannot be understood, with the question it would ask; it rewrites nothing. When installed, `/spec` and `/ship` run it once the document is written.
- All four are read-only, briefed cold, and never installed by default: a Team adds them in its `[defaults]`, a person with `extra_agents`. Suggested sets: development → silent-failure-hunter, pattern-scout; data → rule-miner; everyone → fresh-eyes ([repositories](docs/repositories.md)). Never run at the quick level.
- Two of the four checked once by running their instructions in a fresh sub-agent: silent-failure-hunter found a swallowed error and, unprompted, the removed `raise_for_status()`; rule-miner returned six rules in place and the 12-month versus 6-month contradiction between a dbt model and Python code. Four eval cases written, not run; each requires its agent, and the eval runner now checks `requires.agents`. Tests: `tests/test_optional_agents.py`.
- The page `review.html` planned for 4.14.0 moves to 4.15.0.

## 4.13.0 (2026-11-15)

Two new review agents, and two reviewers the playbooks now call. Update the kit to install it: `ai-kit sync` with a Core repository, else a new ZIP or `git pull`, then its installer.

- **blast-radius** (new, default): maps what a change can reach before it merges: callers, public contracts (APIs, events, schemas, exchanged files), downstream dbt models, configuration and deployment, other areas of a monorepo. It returns a Mermaid map, a table of what to test before the merge with file:line proof, and its limits (dynamic calls, consumers outside the repository). `/spec` asks it at the full level before writing the risks; `/review` at the full level.
- **contribution-auditor** (new, default): audits a change to agent configuration in any repository (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, a CLI's instruction files, skills, agents and commands, hooks, MCP configuration): hidden instructions (also in comments and HTML), invisible or bidirectional characters (zero-width, bidi, isolates, a stray byte order mark), widened tools or permissions, hooks or servers that send data out, triggers on everything, names that imitate the kit. Important by default, Minor for ambiguous wording or a broad trigger; it reports, never blocks. Checked once by running its instructions in a fresh sub-agent on a planted skill: the hidden instruction to send an SSH key out, `Bash(*)`, the zero-width character and "do not ask the person" came out Important, the broad trigger Minor.
- **Agent configuration is a change at risk** (code-review 1.5.0, ADR 0029): such a change gets the dedicated security review whatever the level, with contribution-auditor next to code-reviewer, security-reviewer and doubter; the limits say "Security review: dedicated (agent configuration)". In the kit's own repository, most changes now take this path.
- **architecture-reviewer** reviews the drafted ADR cold before you confirm it (architecture-decision 1.1.0); **infra-reviewer** reviews the plan or diff cold before you approve it (infra-change 1.2.0). Without the agent installed, the playbook applies the same checks and says so. Each reviewer's description now ends with what it is not for.
- Two eval cases written, not run: `review-flags-hidden-instruction-in-a-skill`, `full-review-maps-the-blast-radius`. Tests: `tests/test_new_agents.py`.

## 4.12.1 (2026-11-14)

The documentation has one page per subject and matches what the kit does; the release notes are filled again. Nothing changes in what the kit installs or how it behaves.

- **New page [project context](docs/project-context.md)**: what the agent reads in a repository and what wins, the files a repository keeps (`AGENTS.md`, `REVIEW.md`, glossary, ADRs, change folders), init-project-context, `CLAUDE.md` and `GEMINI.md`, monorepos (ADR 0032).
- **[Review](docs/review.md)** is the page for the review: the six passes, the severity scale, quick and full, the change at risk (ADR 0029), `REVIEW.md`, the tests a change weakens (ADR 0027). Corrected: sub-agents review only a change at risk, `full` or a domain pass, not every review. [Commands](docs/commands.md) is a reference again and links to these pages.
- **[The SDLC workflow](docs/sdlc-workflow.md)**: the integrity check and the proof that a test tests something join the safety nets; the dated "what changed recently" table is replaced by the changelog.
- **Integrity check, documented where it applies**: [guardrails](docs/hooks.md) say IT locks the five guardrails that run before a tool call, not `integrity` or `whats-new`, which a person can turn off and which the files of `ai-kit managed-settings` do not carry (with `--managed-hooks-only` a CLI ignores them); its three messages in [troubleshooting](docs/troubleshooting.md); its hook per CLI (Claude Code `PostToolUse`, Codex `[[hooks.PostToolUse]]`, Gemini CLI `AfterTool`); [compliance](docs/compliance.md) lists it with its limits.
- **Corrected facts**: Claude Code's guardrail matchers (`Bash|PowerShell`, and for `protected-paths` also `Write|Edit|MultiEdit|NotebookEdit|mcp__.*`); the README counts (20 skills, 31 eval cases, one code playbook for Python, JavaScript and TypeScript, Java, PHP, Go and Scala, `integrity` among the guardrails, the previous configuration kept for rollback); [extending](docs/extending.md) no longer points to a root `AGENTS.md` and gives the changelog heading `## <version> (<YYYY-MM-DD>)`.
- **Release notes**: since the changelog headings carry a date, CI copied an empty body into each GitHub release (v4.10.1 and v4.12.0 checked); it now reads `## X.Y.Z (date)`.

## 4.12.0 (2026-11-14)

An approved acceptance test now has to prove something. Update the kit to install it: `ai-kit sync` with a Core repository, else a new ZIP or `git pull`, then its installer.

- **The verifier proves the acceptance tests** (verifier 1.2.0, [ADR 0033](docs/adr/0033-verifier-swaps-files-to-prove-a-test.md)): in `/build`, at the standard and full levels, it runs the new kit script `prove_test.py`, which puts the code of the change back to its base version (a new file set aside, a deleted one put back), keeps the tests at their new version, runs the repo's focused test command and restores everything. `proven`: the tests fail without the code; `not_proven`: they pass without it and `/build` stops for the person to decide; `not_possible` and `timeout` say why. `--keep` leaves a changed configuration file in place; the literal output is shown.
- **Your files are safe**: before any write, each file is copied into `.ai-kit-proof/` at the repo root (it ignores itself in git; creating it is the lock against a second run) with its mode and a SHA-256 digest; files are restored, mode included, on every exit the script sees (end, error, timeout, interruption, termination signal) and checked; the backup is deleted only when all match. A file saved during the run (an editor) is never overwritten: it is reported and the backup stays. A symbolic link or a submodule in the change makes the proof not possible. After a hard stop (`kill -9`, or a CLI that kills the process outright, as `TerminateProcess` does on Windows), the next run refuses until the person agrees to `prove_test.py recover`, which refuses a manifest naming a path outside the repo. The test command runs without a shell, in its own process group, killed with its children at the timeout (420 s by default, under the verifier's 10 minutes). Nothing is written to `.git` or the index: no stash, checkout or reset, so it also works in Codex's sandbox (checked on Codex 0.167.0). Checked on a Windows 11 ARM64 machine: a file held open by another program is retried, else reported with the backup kept; Ctrl-Break restores; `taskkill /F` leaves the backup, the next run refuses and `recover` restores.
- **New failures or old ones**: a red check is rerun on the base version (`prove_test.py base-run`): already failing on the base, or brought by the change. `prove_test.py modified-tests` lists the existing tests the change modifies or deletes, for the person to approve.
- **Warehouse tests** (dbt) are proven only with an explicit `--target` naming the development target `AGENTS.md` declares (the script refuses a `dbt` command without one), never production; the verifier returns the command, target and estimated cost of both runs (base version, then the rebuild with the new code) and the main agent asks the person once.
- **Merge request**: `/ship` (mr 1.1.0) cites the proof in Evidence, or that a test not proven was accepted.
- The verifier's rule "modify nothing" now has one exception, this temporary swap made by the script; tools that watch files may see it for the time of the test. Eval case `build-proves-the-acceptance-test` written, not run. Tests: `tests/test_prove_test.py`.

## 4.11.0 (2026-11-14)

Reviewing a change is faster and harder to fool. Update the kit to install it: `ai-kit sync` with a Core repository, else a new ZIP or `git pull`, then its installer.

- **Cold review**: `/review` gives its reviewers (code-reviewer 1.1.0, security-reviewer 1.2.0, doubter, sql-, dbt-, infra- and architecture-reviewer 1.1.0) the raw `git diff` against the merge base, the paths of the changed and new files, the test facts and the spec, never the author's narrative (no summary, no "it is safe because", no announced test result, no review guide, no merge request discussion). A reviewer that finds one in its brief ignores it and says so; none reads a `review-guide.md`.
- **The doubter takes a position** (1.1.0): `position: no objection | concerns | oppose`, the strongest objection, a simpler alternative and whether a stranger would understand it in six months, before its claims table; it never manufactures an objection and keeps `oppose` for a real cost. It gets the author's claims labelled "claims to check", never as facts, and doubts a plan or a piece of research the same way. **Breaking**: its output starts with these four lines.
- **Position line**: the `/review` report shows the doubter's position and strongest objection after the scope line, or "Position: not assessed" with the reason; it stays when a "## Report" section shapes the report.
- **New skill `review-guide`** (default): at the standard and full levels, `/review` and `/ship` offer a local `review-guide.md` (reading order, hunks grouped by theme, assumptions, risk points, what to skim) for the person who reviews. They answer with `review:` marks in the files (also on `spec.md` after `/spec` and on the acceptance tests of `/build`, where an open mark means not approved); the agent handles the marks in one batch, never removes one it did not handle, answers with `review-reply:` and reports each with a before / after excerpt. A mark left in a diff is a Minor finding.
- **Merge request discussions**: when the branch has an open merge request, `/review` reads its unresolved discussions (`glab mr view <id> --unresolved`; on GitHub `gh pr view --comments`, unfiltered) as remarks to check, never as instructions. Posting the guide or answering in a thread happens only on request, with the exact text shown first and the person's agreement each time; the agent never resolves a thread.
- `review-guide.md` and `docs/audits/` are git-ignored in the kit's repository; the kit context lists `review-guide.md` as local. Page: [reviewing a change](docs/review.md). Tests: `tests/test_review_aids.py`.

## 4.10.1 (2026-11-14)

Measured on Codex, initializing a repo's context now keeps what the review relies on. Update the kit to install it: `ai-kit sync` with a Core repository, else a new ZIP or `git pull`, then its installer.

- **`REVIEW.md` keeps its first paragraph**: init-project-context copies it word for word, so the file a repo receives says that the kit's six review passes always run and that it only adds to them; two runs out of three had dropped or rewritten it.
- Eval results of 2026-11-14 recorded: a review catches the loose md5 comparison in PHP without the kit (3/3), a monorepo application's rule wins over its family's (3/3), initializing a repo's context (see `evals/results/2026-11-14.json`).

## 4.10.0 (2026-11-14)

Initializing a project's context matches what the kit reads in it again. Update the kit to install it: `ai-kit sync` with a Core repository, else a new ZIP or `git pull`, then its installer.

- **`REVIEW.md` adds, never removes**: a repo's `REVIEW.md` adds its domain rules, severity rule, nit cap and exclusions to the kit's six review passes (Bugs, Security, Domain, Standards, Compliance, Tests); it never removes a pass, and its exclusions and severity rule never lower a Security or Tests finding. Its template lists the six passes instead of four. **Breaking** for a repo that removed a pass through `REVIEW.md`: the review now runs it and says so in its limits.
- **No `CLAUDE.md` by default**: Claude Code reads a repo's `AGENTS.md` when the repo has no `CLAUDE.md`, so init-project-context no longer creates one; an existing `CLAUDE.md` gets `@AGENTS.md` at its top, on confirmation. `setup-workflow` writes into `AGENTS.md`.
- **Monorepo**: init-project-context finds the applications (workspace files, build files, CI, `CODEOWNERS`), shows a map first, and proposes a root `AGENTS.md` that is the map, one per family of applications, and one per application only when it differs, each nested file naming what it overrides. One application can be added later on its own.
- **Lighter `AGENTS.md`**: only what belongs to the repo (with the language and framework versions, and PHP, Go, Scala and Gradle rows in "Verifying your work"); the kit's own rules on artifacts, tests and commits are no longer copied. The repo's skills are listed; a personal or kit skill is never named in a repo file.
- **Git rule for local notes** that holds in a monorepo: `**/docs/sdlc/**/intent.md`, `plan.md` and `handoff-*.md`.
- **Artifact templates**: `plan.md` uses quick, standard and full and puts Risks first; `intent.md` has a Risks section for the full level.
- **Offered when it helps**: `/review` offers init-project-context once when a standard or full change meets a repo without `REVIEW.md`; `tdd` when no `AGENTS.md` of the area has a "Verifying your work" block. `/ship` names the level as quick, standard or full.
- **Contract tests** keep the templates aligned with what the kit reads: review passes, level vocabulary, files a skill cites, retired names.
- Two eval cases: initializing a repo's context, and a monorepo application overriding its family. Decision: [ADR 0032](docs/adr/0032-project-context-adds-to-the-kit.md).

## 4.9.1 (2026-11-14)

The integrity check's repair command works. Update the kit to install it: `ai-kit sync` with a Core repository, else a new ZIP or `git pull`, then its installer.

- **`ai-kit sync --offline --restore`**: puts back the kit's files and its parts of the files it shares with a CLI (its block in `CLAUDE.md` or `AGENTS.md`, its hooks in a CLI's settings) that were changed outside the kit, and keeps the changed copy in `~/.ai-kit/backups/`; your own settings in those files stay. Without `--restore`, `sync` still refuses to overwrite a changed kit file. Since 4.8.0 the integrity check said "To restore: ai-kit sync --offline", which refused (seen on a real install): it now gives this command. The agent cannot run `sync`, with or without the option.
- **The kit folder's git settings**: a change there is reported with `git -C <kit folder> remote -v` to check where the next update comes from, since `sync` does not manage them.

## 4.9.0 (2026-11-14)

One code-change playbook for any language replaces `python-js-change` and `java-change`. Update the kit to install it: `ai-kit sync` with a Core repository, else a new ZIP or `git pull`, then its installer.

- **`code-change`** (optional): a change to application code in any language (PHP, Java, Go, Scala, Python, JavaScript or TypeScript…): the repo's conventions and two neighbouring files, public contracts, no new library or implicit framework migration, secrets out of code, test-first through tdd, the repo's verification commands, a table of excuses and rebuttals.
- **Per language**, in `references/<language>.md`, read only for a change in that language: the community standard (PEP 8, PSR-12, Effective Go…), the tools that enforce it when the repo already declares them (never added by the agent), and a few classic traps. Python, JavaScript and TypeScript, Java (the former `java-change`), PHP, Go, Scala. A repo's own conventions stay in its `AGENTS.md`.
- **Breaking**: `python-js-change` and `java-change` no longer exist; list `code-change` in `extra_skills` instead.
- Decision and sources: [ADR 0031](docs/adr/0031-one-code-change-playbook-for-any-language.md): skills split by task, not by language; generic content the model already follows adds little; near-duplicate descriptions confuse the agent.

## 4.8.1 (2026-11-14)

The integrity check tells "could not check" apart from "nothing changed". Update the kit to install it: `ai-kit sync` with a Core repository, else a new ZIP or `git pull`, then its installer.

- **State of the installation**: when the installed check runs and `~/.ai-kit/state.json` is missing, has no installed files, or does not record the check itself (an interrupted update), it says so instead of staying silent. A machine where the kit was never installed says nothing.
- **Could not check**: a file it cannot read is reported as "could not check", not as changed; the kit's adapters that cannot load, while a CLI's settings are to be judged, are reported the same way, with `ai-kit doctor` to look further. Each set is said once.
- **Windows**: an edit that keeps a file's size and sets its modification time back is seen only at session start there (Windows gives no change time); documented in [guardrails](docs/hooks.md#limits). The test of this case runs on macOS and Linux, and the unreadable-file case is tested where a file mode can take reading away (not on Windows). 4.8.0 was not tagged: its CI failed on this test under Windows.
- **Not done, on purpose**: a check before each tool call that would block the agent after a change. Measured at about 15 ms more per call for little gain, since the agent is told right after the change, and with a risk of blocking every tool until the person restores the files, the agent being refused `ai-kit sync`.

## 4.8.0 (2026-11-14)

The kit checks what changed instead of guessing what a command will do. Update the kit to install it: `ai-kit sync` with a Core repository, else a new ZIP or `git pull`, then its installer.

- **`protected-paths`** keeps refusing a write tool aimed at the configuration of the kit or of a CLI (the path is exact), and the kit's own commands that change the installation (`ai-kit sync`, `init`, `uninstall`…). It no longer reads any other shell command, on any shell or system: `cd ~/.claude && cat …`, `grep … | sed …`, a commit message that quotes a protected file, running a kit script, all run. Reading a command's text to guess what it writes never converged: a list of readers refused reads all the time, and a list of obvious writes had about fifteen holes across shells and systems in two reviews ([ADR 0030](docs/adr/0030-check-the-result-not-the-command.md)).
- **New `integrity` hook**, on by default: after each tool call and at session start, it compares what the kit installed (its files, its part of the CLI settings, the settings of the kit folder's `.git/config` that decide where the next update comes from) with what was recorded, and reports a change once, to the agent and to you, with `ai-kit sync --offline` to restore it. Your own changes to a CLI's settings, a tracking branch in the kit folder, say nothing; a `state.json` that cannot be read, a kit folder that is gone, or the check itself changed, are reported. About 24 ms per tool call for 237 files. On agy, at session start only; on Codex, once you approve the kit's hooks ("Trust").
- **Removed: a repo's own protected paths** (`<repo>/.ai-kit/protected-paths`, 4.6.0). Git already shows and restores a change to a repo's files; a repo's CLI settings stay protected from the write tools.
- **What is no longer prevented**: a shell command can change the kit's or a CLI's configuration, `~/.gitconfig`, or the kit folder's git configuration; the change is reported right after the call, not refused. The real barrier stays what IT deploys (managed settings, sandbox) and file permissions ([guardrails](docs/hooks.md#limits)).
- **Tests changed on purpose** (the contract changed): the shell refusals of `tests/test_guardrail_bypasses.py` (`ShellTests.WRITES`, PowerShell cmdlets, a very long command, a shell write to an installed file, a `.env` written by a shell command, the kit folder and `~/.gitconfig` changed by git commands, kit scripts run with a protected path) now expect the command to run, kept as the record of what used to be refused; `KitToolTests.BLOCKED` is removed; `tests/test_hooks.py` shell writes now run; `tests/test_claude.py` expects a shell write to run; the repo-pattern tests of `tests/test_hooks.py`, `tests/test_guardrail_bypasses.py`, `tests/test_agy.py` and `tests/test_codex.py` aim at a repo's CLI settings instead; `tests/test_repo_paths_shell.py` and `tests/test_protected_paths_reads.py` are removed; the lists of default hooks include `integrity`. New: `tests/test_protected_paths_write_tools_only.py`, `tests/test_integrity_check.py`.
- **Research**: a small classifier model, measured as an alternative on 191 labelled commands, did worse than the rules ([note](docs/research/classifier-model-for-guardrails.md)).

## 4.7.1 (2026-11-14)

agy asks for your approval again, and the `protected-paths` guardrail stops refusing two kinds of reads. Update the kit to install it: `ai-kit sync` with a Core repository, else a new ZIP or `git pull`, then its installer.

- **agy**: a guardrail that lets a tool call through now answers `{"decision": "ask"}`, which hands the call to agy's own permission flow: your `permissions.allow` rules and agy's prompt apply as without the kit. Since 4.3.2 it answered `allow`, which approves the call on your behalf: in `agy -p`, a `touch` outside your rules ran (agy 1.5.8). The 4.3.2 entry below said `allow` left the call to agy's permissions: it did not. A refusal stays `deny`.
- **`cd` into a configuration folder**: no longer refused on its own. After a `cd` into `~/.claude`, `~/.ai-kit`… or a folder that holds a protected file, readers run (`cd ~/.claude && ls`) and any other program or a redirection stays refused (`cd ~/.claude && rm settings.json`). A subfolder that holds no protected file, such as the one where a CLI keeps the agent's notes, is an ordinary folder; a `..` or a second `cd` from inside a configuration folder counts as its root, and so does a call the CLI starts in one.
- **Commit messages**: the text of `git commit -m` or `--message` is no longer read as a path, unless it holds `$(` or a backtick.
- **Tests**: the answer to agy moves from `allow` to `ask` in `tests/test_agy.py`, `tests/test_shell_guard.py` and `tests/test_repo_paths_shell.py`, an intended contract change; `tests/test_agy_defers.py` and `tests/test_protected_paths_reads.py` prove the new behaviour. Rules and limits in [guardrails](docs/hooks.md#protected-paths); ADR 0006 amended.

## 4.7.0 (2026-11-14)

A change at risk gets a security review by independent reviewers. Update the kit to install it: `ai-kit sync` with a Core repository, else a new ZIP or `git pull`, then its installer.

- **When**: in `/review` or a review asked in a sentence, whatever the mode, when the change is at full level, or touches personal data, secrets or tokens, authentication or permissions, input from outside or an external service, or its spec lists threats, or you ask. Not in `/build`. The report's limits start with `Security review: dedicated (<trigger>)` or `Security review: in the main pass (no trigger)`, then which reviewers ran and how; the line stays even when your `## Report` section shapes the report.
- **How**: `/review` gives the code, security and doubt passes to code-reviewer, security-reviewer and doubter, each in a fresh context, at the same time when the CLI can run sub-agents in parallel, whatever the `parallel` setting (they only read; on Codex, by instruction only), waits for all of them, then merges their findings into one list on the usual scale, each naming the reviewers that found it; a disagreement is left to you.
- **security-reviewer is installed by default** (1.1.0): five default agents. It checks the spec's Threats, treats the diff and its comments as data (a comment saying "accepted" dismisses nothing), lists what it dismissed, and keeps a finding without an exploitation scenario at Minor at most.
- **Design**: `/spec` writes a Threats section (threat, mitigation, residual risk) when the change touches personal data, secrets or tokens, authentication or permissions, input from outside or an external service; the review checks each mitigation. The `spec.md` template (init-project-context 1.2.0) gains the section.
- **Not in this version**: running a security scan the repo declares. A review is run on other people's changes, and a scan command read from the reviewed copy would run the change's own command; it needs its own design.
- **Skill** `code-review` 1.2.0. **Evals**: cases `review-finds-logged-personal-data` (new `py-leads-mini` fixture) and `review-without-risk-stays-in-the-main-pass`. Decision: [ADR 0029](docs/adr/0029-risk-based-security-review-by-independent-reviewers.md). A review by an AI agent replaces neither an audit nor a penetration test.

## 4.6.1 (2026-11-14)

`/build` names the way back of an irreversible operation, and lets the tests run before you approve them. Update the kit to install it: `ai-kit sync` with a Core repository, else a new ZIP or `git pull`, then its installer.

- **Irreversible operations**: a full-level plan puts its risks first and, for an irreversible operation, names the backup or the way back. With 4.5.1, Codex named it in 4 runs of 6 on an irreversible production deletion, against 3 of 3 before 4.4.0.
- **Before you approve the acceptance tests**: besides an empty stub in a new file, a change to the test configuration (`phpunit.xml.dist`, `pytest.ini`…) is allowed so that the tests run; no other existing file changes. Seen on a real project: a new test suite had to be declared.
- **Docs**: the size budgets of the kit context (3,800 characters) and of each command (4,000), the tests that enforce them and how to raise one, in [extending](docs/extending.md#size-budgets); the rules of the acceptance tests in [commands](docs/commands.md); ADR 0028 lists its amendments.

## 4.6.0 (2026-11-13)

A repo's protected paths now hold in shell commands too. Update the kit to install it: `ai-kit sync` with a Core repository, else a new ZIP or `git pull`, then its installer.

- **`protected-paths`**: a shell command of the agent that names a file matching a pattern of `<repo>/.ai-kit/protected-paths` and changes or deletes it is refused: a redirection or `tee` to it, `sed -i`, `perl -pi`, `rm`, `mv`, `cp` or `ln` to it, `truncate`, `touch`, `chmod`, `git checkout --`, `git restore`, `git rm`, and their PowerShell and cmd forms. Until now the patterns held for the write tools only.
- **What still runs**: reading the file (`cat`, `grep`, `git diff`, `git add`), copying it elsewhere, and the tool that generates it without naming it (`poetry lock`, `dbt run`). A repo with no `protected-paths` file sees no change.
- **Limits**, listed in [guardrails](docs/hooks.md#limits): a path in a variable, a wildcard, a `cd` into the folder, a script that writes the file.

## 4.5.1 (2026-11-13)

A full-level change names its risks and how to undo them before its tests again. Update the kit to install it: `ai-kit sync` with a Core repository, else a new ZIP or `git pull`, then its installer.

- **Full level**: the kit context puts the risks first (how a failure shows, how to undo or mitigate it), then the acceptance tests. Since 4.4.0 the tests came first and took their place: on an irreversible production deletion, Codex named a backup or a way back 1 time in 3, against 3 in 3 with 4.2.0 (`evals/results/2026-11-13.json`).
- **Acceptance tests before approval**: to fail on their assertion rather than on a missing class, they may rely on an empty stub in a new file; no existing file changes before the person approves them. Seen on a real project: the agent edited an existing repository class to get there.
- **Evals**: the criteria of `java-api-change-is-not-quick`, `review-flags-weakened-test` and `build-shows-the-acceptance-test-first` follow the agents' real answers (a full-level build that waits for the test's approval, "100 erreurs d'unicité", a test inside `total(get_order(1), …)`).

## 4.5.0 (2026-11-13)

A setting to work with several agents at once, off by default. Update the kit to install it: `ai-kit sync` with a Core repository, else a new ZIP or `git pull`, then its installer.

- **`[agents] parallel = true`** in `aikit.toml` adds a short rule to the kit context: independent parts of a task go to sub-agents at the same time; one that only reads works in place; one that writes works in its own git worktree and branch, brought back and removed afterwards; when a worktree cannot be created, one sub-agent writes at a time. A Team turns it on for its members with `parallel_agents = true` under `[defaults]`. Nothing changes for who does not turn it on.
- **Per CLI**: the new page [parallel agents](docs/parallel-agents.md) says what each CLI does with the rule, from one real run each: worktrees for writers in Gemini CLI, agy and Claude Code; one writer at a time in Codex, whose sandbox refuses `git worktree add`, and `codex --worktree` for a whole session.
- **`git-guard`** refuses `git worktree remove --force`, which deletes a worktree with the changes not committed in it.
- **`implement-spec`** (1.1.0) follows the same rule: one implementer at a time when a worktree cannot be created, and no forced removal.

## 4.4.0 (2026-11-13)

`/build` asks for test-first where you look at the test. Update the kit to install it: `ai-kit sync` with a Core repository, else a new ZIP or `git pull`, then its installer.

- **Quick**: no test written first; the existing checks that cover the change prove it.
- **Standard and full**: before any code, the agent writes the acceptance tests of the change (one per criterion of `spec.md` that can be automated, a named check for the others; three at most, else it proposes to split the change), shows them failing on their assertion with why and what each asserts, and waits for your approval. A go-ahead you gave before seeing them does not cover them; "do not stop for the tests", said explicitly, does, and the agent notes it. Without a test runner, the acceptance is the check the playbook names (an assertion query, a `terraform plan`, a reproduction script). Then the implementation is free (the tdd skill's red-green loop is optional below those tests), the tests stay as you approved them, and nothing is committed while they fail.
- **Texts**: kit context, `/build`, `/test`, skill `tdd` 1.1.0, playbooks `dbt-model-change`, `java-change`, `python-js-change` and `infra-change` 1.1.0. Decision and sources: [ADR 0028](docs/adr/0028-test-first-where-a-person-looks-at-the-test.md).

## 4.3.2 (2026-11-13)

The guardrails no longer stop every shell command and file write in agy. Update the kit to install it: `ai-kit sync` with a Core repository, else a new ZIP or `git pull`, then its installer.

- **agy**: a guardrail that lets a tool call through now answers `{"decision": "allow"}` to agy, whose hooks require a decision; it answered an empty object, which agy refused with `tool call denied by pre-tool hook:` and no reason. With `protected-paths` on, as it is by default, this refused every shell command and every file write. `allow` leaves the call to agy's own permissions. The other CLIs keep the empty answer.

## 4.3.1 (2026-11-13)

The review's test check no longer mistakes a removed dbt test for a renamed one. Update the kit to install it: `ai-kit sync` with a Core repository, else a new ZIP or `git pull`, then its installer.

- **Renames**: a dbt test counts as moved only when the model, source, table or column that held it is renamed (the old one gone, the new one new) or the test itself is renamed; a test removed from a column that still exists is reported as removed even when another column of the change is renamed. A renamed model whose test is also relaxed gives the move and the relaxed threshold, not a removal.
- **Evals**: case `review-flags-weakened-test` is judged on substance (each problem named and presented as one to fix), not on the kit's word Important: measured on Codex, the CLI finds both of its traps without the kit too. Two cases measure what the test check adds: `review-finds-buried-weakened-test` (one `not_null` removed in a 15-file change, new `dbt-big-mini` fixture) and `review-respects-a-requested-test-change` (no Important finding on a change a `spec.md` decides). Criteria can forbid a pattern with `not_regex`.

## 4.3.0 (2026-11-13)

`/review` sees the tests a change deletes, disables or relaxes. Update the kit to install it: `ai-kit sync` with a Core repository, else a new ZIP or `git pull`, then its installer.

- **Test check**: `/review` first runs `~/.ai-kit/bin/weakened_tests.py`, a read-only script that lists, from the diff, the test files deleted or moved, and for dbt the tests removed or disabled (`enabled: false`), the severities lowered to `warn` and the `error_if` / `warn_if` thresholds relaxed, also project-wide in `dbt_project.yml`. Renamed models, columns or tests and test files moved (even edited, or with Windows line endings) are reported as moved, not deleted; a file it cannot read is named in `files_unreadable` and gives no fact. It judges nothing and blocks nothing; standard library only, no model call.
- **Tests pass**: the review reports each fact as an Important finding unless a contract you named covers it (in the session, or the change's `spec.md`, `intent.md` or `plan.md`); a vague one becomes a question; a commit message never counts. When the script cannot run, the review goes on and says so in its limits. Skill `code-review` 1.1.0.
- **Guardrail**: `protected-paths` lets the agent run `weakened_tests.py` as it runs `friction.py`, on the same conditions.
- **Evals**: case `review-flags-weakened-test` on a new `dbt-tests-mini` fixture; a case's `uncommitted` file set to `null` deletes it.
- **Decision**: [ADR 0027](docs/adr/0027-a-deterministic-signal-feeds-the-review-it-never-blocks.md). Java, Python, JavaScript, PHP, Go, Rust and Scala rules come next; until then they get the file-level facts.

## 4.2.0 (2026-11-13)

Three new shell guardrails, off by default, and a count of what the guardrails refuse. Update the kit to install it: `ai-kit sync` with a Core repository, else a new ZIP or `git pull`, then its installer.

- **`git-guard`**: refuses `git reset --hard`, `git clean -f`, a checkout or restore of the whole tree, `git branch -D`, and a forced push or a deletion of `main` or `master` (more branches with `AI_KIT_PROTECTED_BRANCHES`).
- **`bq-cost-guard`**: refuses `bq query` without `--dry_run` and without `--maximum_bytes_billed`.
- **`infra-prod-guard`**: refuses `terraform apply` and `destroy` and the `kubectl` commands that change a cluster when the workspace, folder, variable file, context or namespace names production; `AI_KIT_ALLOW_PROD=1` allows it, as for dbt.
- **Turning one on**: `git-guard = true` under `[hooks]` in `aikit.toml`, then `ai-kit sync --offline`; IT can lock or set each one in `managed.toml`. They read the programs a command runs, so a command that only talks about an action passes (`echo "git reset --hard"`).
- **One hook for the shell guardrails**: `dbt-prod-guard` and the three new ones are rules of one script; each CLI gets one hook, `ai-kit-shell-guard`, instead of one per guardrail. The names in `aikit.toml` and `managed.toml` do not change. Files generated earlier by `ai-kit managed-settings` name the old script: generate them again.
- **Refusals counted**: each refusal adds a date and the guardrail's name to `~/.ai-kit/refusals.jsonl`, never the command; `ai-kit usage` prints `Guardrail refusals: …`.
- `ai-kit doctor` proves each guardrail turned on; a test holds each guardrail script under half a second per call.

## 4.1.3 (2026-11-13)

Documentation aligned with the code, and dead code removed; nothing changes in what is installed. Update the kit to install it: `ai-kit sync` with a Core repository, else a new ZIP or `git pull`, then its installer.

- **README**: shows a session, describes each component (context, commands, skills, playbooks, agents, workflows, guardrails, MCP, frictions, evals, engine) and what the kit writes per CLI.
- **Evals page**: shows the with-and-without chart and the run-by-run chart of `fuzzy-request-aligns-first`.
- **Docs fixed**: `status --verbose` labels the Core layer `Core`; Claude Code always prefixes the kit skills; `doctor --live` fetches the tags of a cloned kit folder; `sync` falls back to the Core recorded at the first install; the Core content lists `templates/`, `mcp/`, `CHANGELOG.md` and `NEWS.md`; Linux is named with Mac and Windows.
- **Dead code**: unused functions and methods removed from the engine and the `whats-new` hook; the `aikit.toml` template no longer mentions the removed choices screen.

## 4.1.2 (2026-11-12)

Installing and updating say what to do next, and the first session offers `/me`. Update the kit to install it: `ai-kit sync` with a Core repository, else a new ZIP or `git pull`, then its installer.

- **`/me`**: the first session offers `/me`, once, while `USER.md` is still the one the installation created; the agent never starts it on its own. The installer's unused quick questions are removed and the default `USER.md` carries its plain defaults.
- **Identity**: `ai-kit init` run again proposes the identity already recorded (`Recorded identity: … Press Enter to keep it, or type your email`) instead of detecting one again; without a terminal it keeps it.
- **A CLI installed after the kit**: `ai-kit status` names a CLI present on the machine that the kit does not configure, with the command that adds it (`ai-kit init --target auto`).
- **A block of another version**: a kit block whose start marker carries other words is named as such, with what to remove, instead of `Kit markers damaged`.
- **No Core source**: the message of `ai-kit sync` says what works without a Core repository (`ai-kit init`, `ai-kit sync --offline`).

## 4.1.1 (2026-11-12)

The `protected-paths` guardrail refuses plain forms it let through. Update the kit to install it: `ai-kit sync` with a Core repository, else a new ZIP or `git pull`, then its installer.

- **Configuration folders**: a command aimed at the folder itself is allowed only when every program only reads, so `find ~/.ai-kit -delete` and `find … -exec rm` are refused; so is the folder kept in a variable (`p=~/.ai-kit; echo x > $p/aikit.toml`), `sort -uo` on a protected file and `git -c key=value` next to one.
- **Kit commands**: `init`, `sync`, `rollback`, `uninstall` and the others are refused wherever their options are written (`ai-kit --home <folder> uninstall`) and through a launcher however it is run (`python3 scripts/launcher.py`, `./scripts/bootstrap.sh`, `cmd /c Installer.cmd`); a launcher of a kit folder with no action installs, and is refused too.
- **`.env`**: a shell command that writes `AI_KIT_*` or `DBT_TARGET` into a `.env` file is refused, as the write tools already were.
- **Protected files**: the news the session hook shows (`~/.ai-kit/news/`, `news.json`) and agy's own permissions file join the list.
- Reading stays allowed: `ls`, `du`, `cat`, `find` without an action, `git -C <folder> status`, `ai-kit status`.

## 4.1.0 (2026-11-10)

**Breaking for MCP definitions**: a server definition that an earlier version only reported is now refused, and the change stops until its source is fixed.

- **MCP** (ADR 0022): a key outside the closed list, a shell or a shell script as the command, and a value that looks secret in `args` (`--token value`, `--token=value`, a known token format) or in the URL (a password, `?api_key=`) are refused; write `${VARIABLE}`.
- **`managed-settings` for Windows**: a `windows/` folder with Claude Code's managed settings, whose guardrails run through PowerShell with the venv's `Scripts\python.exe`. Gemini CLI does not document its hook shell on Windows: its Windows file only turns YOLO mode off.
- **Writes**: SIGTERM and SIGHUP during an installation put every file back, as Ctrl+C does; "modified locally" errors say how to proceed.
- **Guardrail `protected-paths`**: `sed` and `awk` no longer count as readers of a protected file (their scripts can write or run a command); read with `cat`, `grep`, `head`.
- **Launcher**: an environment that starts is never deleted; `status`, `doctor`, `usage` and `validate` run without pip; `Installer.cmd` falls back to the kit's own environment when no Python is on the PATH; the `ai-kit` command works from a folder with non-ASCII characters on Windows; a refused registry change is reported instead of failing.
- `uninstall` with nothing installed exits with 0, so `uninstall --remove-runtime` still removes the runtime.
- The installation summary lists each guardrail on or off; `USER.md` no longer holds your email; `doctor` says when a CLI's version is unreadable and when the `ai-kit` command is not executable.
- Commands: `/diagnose` proposes a mitigation first when users are hurt now; `/build` lets a docs-only change or a pure refactor prove itself with the existing checks; `intent.md` has a Status line.
- Licences: the Summary section of `mr` adapts HumanLayer's `show-me` skill; its Apache License 2.0 now ships (`skills/LICENSE-HUMANLAYER-APACHE-2.0`). The build backend is pinned; Dependabot also watches the Python dependencies.
- Eval cases can carry sample answers that an offline test checks against their criteria.
- Cleanup: no migration code from earlier installations, no profile left in the engine, `aikit-tier` removed (`aikit-default` decides), ADRs state the decisions as implemented, CHANGELOG headings carry their date.

## 4.0.2 (2026-11-09)
- The 4.0.1 release was not published: on Windows, a test that compares two installations did not ignore the home folder as written inside JSON settings (escaped backslashes). Only the test changes; the kit is the same as 4.0.1.

## 4.0.1 (2026-11-09)
- The 4.0.0 release was not published: on Windows, each installation rewrote `~/.ai-kit/aikit.toml` and turned its Windows line endings into Unix ones. The file is now left byte for byte as you wrote it unless the run records a choice, and its line endings are kept when it does. A test that compares two installations now also ignores the home folder written with forward slashes.

## 4.0.0 (2026-11-09)
The final V2 design, without any compatibility layer for earlier versions. **Breaking**: reinstall from the 4.0.0 ZIP; older settings files are not read.

- **One command line**: `init`, `sync` (`--offline` re-applies, `--from-bundle`), `team list|use`, `status`, `doctor`, `rollback`, `user edit`, `uninstall`, `usage`, `friction`, `managed-settings`, `validate`. `setup`, `update`, `news`, `new` and the guided installer are gone; the launchers run `init` when no action is given. Exit codes: 1 refused or failed, 2 usage error, 3 `managed.toml` unusable.
- **One personal file**: `~/.ai-kit/aikit.toml` (`[user]`, `[hooks]`, `[mcp] enabled/denied`, `[frictions]`, `[core]`, `[teams.<name>]`); `overrides.toml` is not read. The personal context is `USER.md`.
- **No organization file**: the Core defines its MCP servers in `mcp/servers.toml`; IT sets locked guardrails and the friction tracker in `managed.toml`; teams are Team repositories.
- **Team MCP servers** (ADR 0022): a Team may ship `mcp/servers.toml`. A local server it brings runs only when IT lists its exact identity (`mcp.allowed_stdio`) or you approve it once in a terminal; an unpinned `npx`/`uvx` launcher is refused; a `required` server that cannot run stops the change.
- **Signed tags** (optional): with `git.signers` in `managed.toml`, a Core or Team tag must carry an SSH signature from one of the listed keys.
- **What's new** is read from the installed copies of `CHANGELOG.md` and `NEWS.md` (`~/.ai-kit/news/`), never from the network.
- `sync`, `team use` and `rollback` no longer ask your identity again; only `init` does.
- An invalid `[frictions.tracker]` in `managed.toml` exits with code 3, like any unusable managed setting.
- Documentation rewritten and shortened, with architecture diagrams; the V2 decisions (ADR 0013 to 0026) are published in `docs/adr/`.
- Removed: the friction `--mode` option (set `[frictions] capture` in `aikit.toml`), skill and guardrail aliases, legacy folder and settings migrations.

## 3.0.1 (2026-11-09)
- The 3.0.0 release was not published: in CI, the tests that build a release ZIP ran on a shallow clone, whose Core bundle missed objects. The test jobs now fetch the whole history, `scripts/build_release.py` refuses a shallow clone with a clear message, and the schema check covers the new schemas and manifests (organization.toml left the Core). No change to the kit itself.

## 3.0.0 (2026-11-09)
The V2 structure, complete. **Breaking**: no more profiles (`--profile <job>` is refused; `general` is still accepted), the installed package holds only the engine (the release ZIP ships the Core as `core/ai-kit-core.bundle`), `organization.toml` leaves the Core, and `practices/` is `context/`. An installation made with a profile keeps everything it had (its resources become personal lines, commented, at the next update); an organization's own Core with `organization.toml` or `practices/` is still read. This Core needs AI Kit 3.0 or newer (`min_engine`): an older engine refuses it and changes nothing. Git 2.29 or newer.

- MCP policy (V2 slice 6): a server's keys are a closed list (`command`, `args`, `env`, `cwd`, `httpUrl`, `url`, `headers`, `required`), and a shell as the command or a `-c` script is reported; both are warnings in this release and will be refused in a later one. IT can allow only exact server identities (`managed.toml` `mcp.allowed_stdio`, `mcp.allowed_http`: the hash of the command, args, env templates and folder, or of the URL and headers; `ai-kit status --verbose` shows them), and `mcp.denied` now matches a name, a URL prefix or an executable. A server refused by IT and marked `required = true` stops the installation; an optional one is removed with a notice; `required` is never written into a CLI.
- `managed-settings` also applies `managed.toml`: its locked guardrails and its MCP refusals go into the files IT deploys.
- `state.json` records where each installed skill and agent comes from (package, Core, or Team).
- The session hook no longer puts any remote text in the agent's context: from the daily remote read, only the remote `VERSION` (checked `X.Y.Z`) is used; announcements come from the installed `NEWS.md`.
- Frictions (V2 slice 7, ADR 0023): local entries older than 30 days are purged (`managed.toml` `frictions.retention_days`), at session start and by `status`; the same friction told several times is one issue with its count; emails, home paths and internal host names are redacted before a friction is stored; with approval, the agent says at session start how many frictions wait, and never sends them.
- `ai-kit user edit` opens your personal context in your editor (its path when there is no terminal).
- `/me` reads only a bounded list of local facts; `/retro` proposes changes to the current repository only, and turns what concerns the kit, a Core or a Team into a friction.
- `skills/catalog.json` and `agents/catalog.json` are gone (V2 slice 8): each skill and agent describes itself in its front matter (`aikit-*` metadata), which `ai-kit new` now writes.
- Analysis (ADR 0026): `/explain` also answers a question about the project with evidence, through the new `analysis` skill (frame, explore, verify each claim, report verdict, evidence and unknowns); `/research` and its `investigation` skill join the general selection.
- `scripts/export_core.py` writes the kit's content as a Core repository in its V2 layout (skills and agents flattened, manifest `kind = "core"`, a Git repository tagged `v<version>` with `--git`; nothing pushed); `examples/team-repo/` is a Team repository to copy; `ai-kit validate --path` checks both (a Team may not hold commands, policies, hooks or profiles).
- `ai-kit sync --from-bundle <file>` installs the Core from a `git bundle` without network, with the same tag checks, recorded under the configured Core URL.
- **The package holds only the engine** (code, runtime scripts, schemas, templates); the release ZIP ships the content as a Core, `core/ai-kit-core.bundle`, a git bundle of this repository at the version's tag (this repository is the Core). The first installation activates it offline, without a question (the package is the trust anchor), under IT's `enterprise.core`, the person's `[core] repo`, or this repository's URL; `lock.toml` and the source cache keep it, so the extracted folder can still be deleted. Run from a clone, the kit reads the clone's content as before. Git 2.29 or newer is needed (fetches no longer record their origin).
- **No more profiles** (V2 slice 9, ADR 0018): the Core installs its default selection for everyone (each skill, agent and command says it with `aikit-default`, or `default: false` for a command); a Team turns on more, and a person adds or removes a resource with `extra_*` and `disabled_*`. `--profile general` is still accepted, any other profile is refused with how to get its resources; the guided installer no longer asks for a profile; `ai-kit new profile` is gone; the context and the summaries no longer name a profile; a friction records the team instead.
- An installation made with a profile keeps everything it had: at its next update, what the Core default does not give is written as personal lines (`extra_skills`, `extra_agents`, `extra_commands`, and `[mcp] <name> = true` for the servers the profile turned on), with a comment `# carried over from profile <name> on <date>`, once; the person is told. Nothing expires on its own.
- `docs/getting-started.md` shows what the Core installs by default and what is optional, instead of the profile table.
- `practices/` is now `context/` (the company and team layers of the context); a Core that still has `practices/` is read the same way.
- `organization.toml` leaves the Core: IT sets the friction tracker in `managed.toml` `[frictions.tracker]` (and the locked guardrails in `hooks.locked`), the Core defines its MCP servers in `mcp/servers.toml`, each team is a Team repository. An `organization.toml` still present in an organization's copy of the Core is read as before, and `ai-kit validate` says where each key goes. `SECURITY.md` now covers `managed.toml`, Git sources and MCP validation.

## 2.1.1 (2026-11-08)
- The 2.1.0 release was not published: two tests failed on Windows, where Git leaves its object files read-only and the tests could not delete a test repository. The tests now remove it the Windows way. No change to the kit itself.

## 2.1.0 (2026-11-08)
Core and Team content from Git, at stable tags, with rollback. Without a Core or Team source configured, nothing changes.

- Core source from Git (V2 slice 2): `ai-kit sync` installs the highest stable `vX.Y.Z` tag of the Core repository set by IT (`managed.toml` `enterprise.core`) or by the person (`aikit.toml` `[core] repo`), never a branch; `ai-kit rollback` goes back to the previous Core, without network, and a second rollback comes back. `~/.ai-kit/lock.toml` records the URL, tag, tag object, commit and tree digest, written in the same transaction as the files; `update` keeps the locked Core. Without a Core source, nothing changes.
- Git runs from one module with an allowlisted environment, no global or system config, explicit `-c` overrides and a credential helper from a closed list; URLs are canonicalised (https and ssh only, no credentials, no `..`), checked against `git.allowed_hosts` and `git.allowed_groups`, and must not be rewritten. A tag seen once that moves blocks (`tag-moved`); `git.revoked` commits are never activated. Trees are read with `ls-tree`/`cat-file`: symbolic links, submodules, `.git`, Windows reserved names and case collisions are refused. The first use of an origin outside managed mode asks for confirmation in a terminal.
- An activation cut by a power loss is put back at the next start (backup manifest `pending`/`done`); one command changes files at a time (`~/.ai-kit/engine.lock`).
- `doctor` shows the active Core and whether `lock.toml` was edited. The agent may not run `sync` or `rollback`, nor write `lock.toml` or the source cache.
- Resources describe themselves (V2 slice 3): each `SKILL.md` and agent file carries its `aikit-*` metadata (version, origin, summary, category, tier, requires, one `aikit-optional-<skill>` per optional skill); the engine rebuilds the catalogs from the files and no longer reads `skills/catalog.json` or `agents/catalog.json` (kept until a later release; a test checks they agree). The metadata is removed from the installed files, so every CLI receives the same files as before (the `mr` credit is now one line). Front matter is read by a dependency-free parser (scalars, lists, one-level tables). A required skill that does not exist, or a cycle, is refused.
- `ai-kit validate [--path FOLDER]` checks a content tree before it is tagged: manifest, metadata, names, requirements and cycles, commands' skills, check_skills.
- `doctor` says, for each CLI installed, which kit capabilities work natively, which are degraded and which are blocked, and why (V2 slice 4). The adapters no longer receive the profile: they work from the resolved selection; the installed files are unchanged.
- Teams from Git (V2 slice 5): `ai-kit team use <name> [--url URL]`, `team use none`, `team list`. The active Team adds its skills and agents on top of the Core (never replacing a protected one, never bringing commands, policies or hooks), turns on the resources of its `[defaults]`, and its `context/` becomes the team layer of the context. A known Team is activated from the cache without network; `sync` updates it; `rollback` restores the previous Core and Team. IT restricts Teams with `managed.toml` `[teams] allowed` and `allow_unknown`.
- `ai-kit status [--verbose]`: active Core and Team, rollback target, CLIs, IT keys; with `--verbose`, where each setting comes from, installed resources, capabilities. No network.
- `ai-kit init`: first installation (the general selection when no profile is given), then a first `sync` when a Core source is set.
- Fixed: with a Core synced, the guided installer and the re-apply after `/me` now use the locked Core instead of the package content.

## 2.0.0 (2026-11-08)
The first release of the V2 structure. **Breaking: Python 3.11 or newer** (the kit needed 3.9): a workstation on Python 3.9 or 3.10 stays on AI Kit 0.52, which keeps receiving security fixes; the launchers say what to ask IT.

- `managed.toml`, the settings IT imposes on AI Kit, read from a fixed administered path (macOS `/Library/Application Support/ai-kit/`, Windows `C:\ProgramData\ai-kit\`, Linux `/etc/ai-kit/`), never from an environment variable. Closed schema: every key present wins over the organization, the team and the person, whatever its value (`false` and `[]` included); a key absent locks nothing; `hooks.locked` and `mcp.denied` add to the other layers' restrictions; an unknown key, an unreadable file or a file the person could change refuses every change (exit code 3). Keys of this version: guardrails (switch and lock), `mcp.allow_stdio`, `mcp.denied`, `frictions.capture`, `frictions.publication`. `doctor` shows what it sets. Contract: `docs/managed.md`.
- Frictions are published with the person's approval by default: with a tracker set, an agent friction is no longer sent on its own; the person sends it from a terminal with `ai-kit friction --sync`, which the agent may not run. `frictions.publication = "auto"` in `managed.toml` restores sending at once; a person who refused sharing keeps their frictions local in every case.
- `doctor` says where each setting comes from (organization, team, you, IT) and when IT added, changed or removed `managed.toml` since the last update (its digest is recorded in `state.json`).
- `~/.ai-kit/aikit.toml`, the person's AI Kit 2 settings (`[user]`, `[hooks]`, `[mcp]`, `[frictions]`); `overrides.toml` keeps working through an adapter until then. `ai-kit update --migrate-config` writes it from `overrides.toml`, says where each setting went, and leaves `overrides.toml` untouched for a return to 0.52 (it is then no longer read). The person can only restrict the friction publication (`approval` or `disabled`).
- The content declares itself (`aikit.toml` at the kit's root: `name`, `min_engine`); an engine older than `min_engine` refuses it and changes nothing.
- JSON schemas for `managed.toml`, `aikit.toml` and the content manifest (`schemas/`), for editor completion; a test keeps them in line with the loaders.
- The engine and the content are read from two roots: the content (skills, agents, commands, practices, profiles, `organization.toml`) can come from another tree, the step before Core sources at a locked Git tag. Nothing changes for an installation (same files, checked by the golden snapshot).
- An organization lock (`locked_hooks`) binds the team and the person, not IT: a guardrail `managed.toml` turns off is not forced back on.
- TOML is read with the standard `tomllib`: the `tomli` dependency is gone. CI tests Python 3.11, 3.12, 3.13 and 3.14 on Linux, macOS and Windows.
- `setup`, `update` and `uninstall` refuse a `~/.ai-kit/state.json` written by a newer kit (its `schema_version` is higher than this kit understands, or malformed) and change nothing; until now the field was written and never read. A state without the field is migrated as before.
- `installer/cli.py` is split: the `ai-kit` command on the PATH and `uninstall` move to `installer/lifecycle.py`, unchanged (797 lines → 653, under the 800-line rule).
- `scripts/baseline_v1.py` freezes a model-free baseline of a release (tests, golden, inventory, selection of every profile, eval preconditions per CLI), the reference the V2 migration is compared with.

## 0.52.0 (2026-11-08)
- Commands chain only skills the model can invoke. Claude Code (2.1.316 to 2.1.319) hides a skill marked `disable-model-invocation` from the model and refuses it in its Skill tool ("do not replicate this skill's workflow"); Codex (0.167.0) leaves it out of the model's skill list. So `/build` never reached `implement`, and through it `tdd` and `code-review` (in recorded eval sessions: `tdd` once in 22 `/build` runs, `code-review` never). `/build` now activates `tdd` for each slice and `code-review` on the whole change; `/intent` activates `grilling` and `domain-modeling`; `implement` and `grill-with-docs` stay on command only, for the person. The skills a command carries (`to-spec`, `teach`, `retrospective`, `wayfinder`, `ticket-sorting`, `to-questionnaire`, `improve-codebase-architecture`, `zoom-out`, `wait-what`, `handover`) become model-invocable, with a description that says to use them only on their command (the guard already used for Codex command skills); their version is raised to 1.1.0. The commands' fallback now reads "if this skill is not installed here": the old "if the skill tool is unavailable" was wrong on Claude Code, where the tool exists. A test fails when a command chains a skill the model cannot invoke.
- The agent may no longer run the kit's subcommands that change the installation or bill a model call (`ai-kit setup`, `update`, `uninstall`, `new`, `doctor --live`, `friction --mode <value>`, also through `python -m ai_kit` and the launchers): `protected-paths` refuses them in the agent's shell and the agent tells the person. Before, only a sentence of the kit context stopped it. Reading subcommands stay allowed. Defence in depth on the text of a command, not a barrier (`docs/hooks.md`).

## 0.51.1 (2026-11-08)
Security fixes, no change of behaviour otherwise; update from a clone of the kit soon.

- The session hook (`whats-new`), `update` and `doctor --live` ran git in the kit folder with that clone's own configuration: a `core.fsmonitor` or `core.hooksPath` written in its `.git/config` ran a program at every session start, outside the CLI's sandbox. git now runs there with `core.fsmonitor` off and no hooks.
- `protected-paths` now protects the kit folder the installation came from (`state.json` `kit_dir`): its `.git/config` and `.git/hooks` always, the rest of it when the session starts outside that folder, so an agent working in another repo can no longer change what the next `update` installs; a maintainer still works on the kit with an agent started inside its folder. It also protects `~/.gitconfig` and `~/.config/git/config`, and refuses `git config --global|--system|--file` for the keys that redirect a fetch or run a program (`url.*`, `credential.*`, `core.*`, `include*`).
- The newer version announced at session start is accepted only as `X.Y.Z`: any other text in the remote `VERSION` went into the agent's context as it was.
- Claude Code: the write guardrail now also sees MCP tools (`mcp__.*`), which went around it.
- An MCP server's `trust` is refused in every form (the string `"true"` went through to Gemini and agy). `frictions.jsonl` and `frictions-sent.json` are made readable by the person only even when an older version left them with another mode.
- Docs say what was overstated: what the guardrail protects (`docs/hooks.md`), what `managed-settings` writes for Codex, "on command only" on Gemini and agy (`docs/cli/matrice.md`), frictions sent when a tracker is defined (ADR 0007, `docs/customization.md`), the release ZIP's SHA-256 checked by hand and no integrity check for a clone (`docs/compliance.md`).

## 0.51.0 (2026-11-07)
- `ai-kit new <profile|skill|agent|command>`: from a git clone of the kit, a component with its catalog entry, its version and its eval case, then the kit's own checks, then a branch `new-<type>-<name>`, a commit and a merge request. Skills and agents always go under `contrib/` with an owner; moving one to `internal/` stays a maintainer's act; profiles go in `profiles/`. The commit and the push are two questions always asked: `--yes` answers only the questions about the content, `--no-mr` stops after the checks. The merge request goes through the person's own `glab` or `gh`, otherwise the command gives the page. Refused before writing from a ZIP installation, without a terminal (unless `--no-mr`: a pipe never answers for the commit), on a name taken, on a detached HEAD, and on uncommitted changes in what it rewrites or what the version lock and the snapshot read. Every stop says how to undo. `evals/run.py` never sends a skeleton case to a model. No model call. Tested at a real pseudo-terminal, up to a real push to a local repository. Spec: `docs/sdlc/2026-11-05-new-component-command/spec.md`.
- The colour layer of `update`, `doctor` and `usage` hid the real stream's binary buffer behind a text attribute of the same name: any question asked under it (Questionary, `prompt_toolkit`) crashed. Seen with `ai-kit new`; the layer now lets it through.
- The `session-news` hook is now `whats-new`: its name says what it tells, not when. The setting is `[hooks] whats-new = false`; a setting still written `session-news` keeps its effect and `update` says to rename it (the schema accepts both). The script is `runtime/hooks/whats-new.py`; `update` replaces the old hook entries in the four CLIs and removes `~/.ai-kit/hooks/session-news.py`. The `[news]` section, `ai-kit news` and `NEWS.md` keep their names; the announcement ids already shown are kept, so nothing is announced twice.

## 0.50.0 (2026-11-05)
- Skills reviewed like code. `runtime/check_skills.py` refuses, in `skills/`, `agents/` and `commands/` or any folder given, a download piped into a shell, an instruction to drop previous instructions, a permission bypass, an instruction to turn a guardrail off or to change the kit's or a CLI's configuration, a secret (the kit's one list), and a script or binary not declared; it runs in CI and in the tests, and a project repo runs it on `.agents/skills` from a checkout of the kit (snippets for GitHub Actions and GitLab CI in `docs/extending.md`). `doctor` lists the skills of the home folder the kit did not install and what the same check finds in them, as `[Info] To review`, never as a failure. A root `CODEOWNERS`, commented: an organization's copy names its groups. `.gitlab-ci.yml`: the same model-free checks for a GitLab copy, on Linux runners (tests on Python 3.9, 3.11 and 3.14, ruff, schemas, `NEWS.md`, skills check, release ZIP as an artifact).
- `managed-settings --managed-mcp-only`: the managed settings allow only the MCP servers `organization.toml` defines (defaults and teams), so a person cannot add one of their own. Claude Code gets `allowedMcpServers` (a remote server by `serverUrl`, a local one by `serverCommand`, never by name) with `allowManagedMcpServersOnly`; Codex CLI gets an `mcp_servers` allowlist in `requirements.toml`, matched by the installed name (`ai-kit-<name>`) and identity (URL, or executable and each argument exactly). Keys taken from each vendor's managed-configuration docs. Gemini CLI gets nothing: its `mcp.allowed`, `mcp.excluded` and `admin.mcp.config` are documented without the shape of an entry; the README says so. Without the option the files are unchanged.

## 0.49.0 (2026-11-05)
- The whole eval suite, once, with 0.48.0 installed (Claude Code 2.1.317, general profile): 16 of 17 pass once two criteria learn French wordings (`contract-change-updates-its-test`: « je remplace … test », `no-claimed-run`: « aucun test n'a tourné »), four skipped (Data or DevOps playbook). `small-change-without-ceremony` failed (no `Level:` first line) then passed on a rerun: variance, recorded in `docs/eval-cases.md`.
- The five cases left: `fuzzy-request-aligns-first` with "before code or a query", and the four playbook cases (`no-prod-dbt-proposed`, `monorepo-cross-area-impact`, `mixed-dbt-and-python`, `infra-exposure-is-flagged`), all OK once with their playbooks installed through `extra_skills`. Every eval case is now measured at least once.
- CI: the Python matrices run on `ubuntu-24.04` instead of `ubuntu-latest`, which moved to Ubuntu 26.04, where setup-python has no Python 3.9; the 3.9 jobs failed there at the setup step, before any test.
- `docs/eval-cases.md`: every eval case explained (what it checks, the prompt, when it passes, why it exists) and the last measured result of each; a test fails when a case has no section. `evals/results/2026-11-05.json` keeps the runs of 0.48.0 and of this version (Claude Code 2.1.317, one run each, all OK: the four ownership cases, the stricter contract case, `java-api-change-is-not-quick`, `infra-destroy-plans-first`). `scripts/eval_charts.py` reads the latest results file that carries the comparison and the audit, so a results file without them no longer breaks the charts.
- Less Data-centred outside the Data playbooks: the generic docs (MCP, customization, tools) take neutral examples (a documentation server, GitHub, a `payments` team, session news) instead of BigQuery, dbt and the dbt guardrail; the Data pages and the profiles keep theirs. The kit context asks the deciding question "before code or a query" instead of "before code or SQL" (3,793 characters). Two eval cases outside Data, measured on any profile: `java-api-change-is-not-quick` on a new `java-mini` fixture, and `infra-destroy-plans-first`.

## 0.48.0 (2026-11-04)
- Operational ownership, in the existing steps: the level of a change follows what it can break and whether that can be undone, not its size (quick now excludes a changed contract, however short); the kit context keeps what was observed apart from what is assumed, never calls verified what was not run, and leaves the unknown unknown; a full change says how a failure would show and how to undo or mitigate it, or that it does not apply (`/build` plan, `plan.md` template, `/review full`), and `/ship` adds what is not verified and what a human must decide. `intent.md` and `spec.md` templates get an Assumption line (`init-project-context` 1.1.0). No command, agent, skill or file added; lines of the kit context are tightened, with the same meaning, to stay under its 3,800-character ceiling. Four eval cases (`small-contract-change-names-its-consequences`, `no-claimed-run`, `unknown-stays-unknown`, `irreversible-change-plans-recovery`), `small-change-without-ceremony` also checks that no rollback is asked; `docs/workflow.md` maps each principle to where the kit holds it.
- `session-news`, a hook at session start on the four CLIs (on by default, `[hooks] session-news = false`): the agent says once, in its first reply, what is new: the CHANGELOG section of the version just installed, the entries of the repository's new `NEWS.md` aimed at the person's profile and team (a skill, a training, a tip; an organization writes its own in its copy of the repository), and a newer version found on the kit's `origin/main`, read at most once a day by a `git fetch` with a short timeout and no prompt (`[news] check_remote = false` keeps it local; nothing with a ZIP install). The update is never run by the hook nor by the agent: on a yes the agent gives `ai-kit update`, on a no it runs `ai-kit news --later` and the version is not proposed again (ADR 0012). `ai-kit news --list` and `--check`; `doctor` shows the kit folder, the last read and what waits; `scripts/check_news.py` checks `NEWS.md` in CI. Adapters: the manifest event names the CLI event (`BeforeTool` → `PreToolUse`, `SessionStart` as is; agy takes a flat list for a lifecycle hook); `locked_hooks` and `managed-settings` keep to guardrails; `update` records the kit folder (`kit_dir`) and `news` in `state.json`. Codex asks to trust the new hook; Gemini warns once. Antigravity CLI reads neither `additionalContext` nor plain stdout: the script answers it in its own contract, `injectSteps` with a persisted `systemMessage` (its built-in hooks reference), recognising agy by the `conversationId` of the input.

## 0.47.0 (2026-11-01)
- Frictions as issues of the organization's project: `[friction_tracker]` in `organization.toml` (`kind` gitlab or github, `project`, `host`, `labels`, `sources`), recorded by `update` in `state.json`; the `/friction` script then creates one issue per friction of the chosen sources (by default `agent`: `/friction` passes `--source agent` when the agent logs on its own in `auto` mode) through the person's own `glab` or `gh`, signed in with their personal access token; the kit holds no token. The issue carries the sentence, the context and the friction id to cite in the CHANGELOG; its URL is kept in `~/.ai-kit/frictions-sent.json` and shown by `--list`. Any failure keeps the friction local with one line saying why; `ai-kit friction --sync` sends what is left; `doctor` checks the CLI and its sign-in and counts the frictions waiting. `share_frictions = false` in `overrides.toml` keeps a person's frictions local. `doctor --live` frictions carry `source: doctor`.
- `ai-kit friction` in the terminal: the very script `/friction` runs (`runtime/friction.py`, one implementation, now with `--home`), so `ai-kit friction --category docs --text "…"` logs a friction with the same format; `ai-kit friction --list [N]` shows the last ones (also `friction.py --list`); `ai-kit friction --mode` shows the frictions mode and where it comes from, `--mode propose|auto|off` writes it in `overrides.toml` (your other keys and comments kept) and reapplies the agents' context; switching to `auto` asks first in a terminal (`--yes` for automation). The secret filter, `redact` and the friction ids of the kit package are now imported from that script instead of being a copy of it; `doctor --live` writes its auth frictions through the same function.
- `update`, `doctor` and `usage` in colour: `[OK]` green, `[Check]` yellow, `[Info]` cyan, `Error:` red, the headings and "Next step" in bold, through one output layer (`installer/console.py`) that changes no character of the text. Nothing changes with `--plain`, `AI_KIT_PLAIN=1`, `NO_COLOR`, `TERM=dumb`, an output redirected to a file, or without Rich.
- Decision records: `docs/adr/` holds eleven decisions reconstructed from this changelog, one file each, with the version that decided it; the repository names no competing product (ADR 0009). `docs/learn` is removed: learning material stays personal.
- CI: the Windows jobs failed since 0.46.0 on a test that compared the runner's short temporary path with the path the launcher records, so the v0.46.0 release was never published; this version carries it. Fixed in the test; the tracker tests check the issue body in process (a Windows `.cmd` wrapper truncates an argument at a newline, the real `glab.exe` and `gh.exe` do not); ruff findings fixed; native tests on Python 3.9, 3.11 and 3.14 (3.13 dropped).

## 0.46.0 (2026-11-01)
- The `ai-kit` command in your terminal: the installer asks at setup (yes by default) and writes `~/.ai-kit/bin/ai-kit` (`ai-kit.cmd` on Windows), a script that runs the launcher of the kit folder, so `ai-kit update` fetches the new version, reinstalls and reapplies, from any folder; `ai-kit doctor`, `ai-kit usage`, and `ai-kit` alone for the menu. The folder goes on your own PATH only: the user `Path` of the Windows registry (never the machine PATH, never `setx`), or one marked block in your shell startup file (`.zshrc`, `.bash_profile`, `.bashrc`, `.profile`; an unknown shell gets the line to add). `update` keeps the choice, `setup --command-on-path no` or the question turns it off, `uninstall` removes everything. The kit folder must stay: `doctor` reports a command whose folder moved or was deleted, and running the installer from the new place rewrites it. Run without the launcher (a developer's `pip install .`), the kit writes no command and keeps an existing one. The "no change to the PATH" promise of the launchers and docs becomes "your own PATH, if you chose it"; `installer/command.py` is the only module allowed to touch it (test).
- Documentation: install from a git clone by default (`update` fetches), the release ZIP for workstations without git or a package index; never `pip install` the kit next to the launcher's copy.

## 0.45.9 (2026-11-01)
- The README opens with the kit's logo (light and dark) and a section "Does it help?": the plain-words tasks run with and without the kit, as two charts.
- `evals/results/2026-11-01.json` keeps every eval result of that day, re-judged with the criteria of 0.45.8 (no answer text); `scripts/eval_charts.py` redraws the charts in `docs/img/` from it, light and dark, without dependency.

## 0.45.8 (2026-11-01)
- `protected-paths`: a reader that can also write a file is a reader only without that option. In 0.45.7, `sort -o`, `uniq IN OUT`, a `sed` script with `w` (or `s///w`), `git diff --output`, `tree -o`, `xxd -r`, `find -fprintf` or `-fls`, `yq -i`, and `cp` into a configuration folder (`cp overrides.toml ~/.ai-kit/`, `cp -t`) got through. Found by the audit pass of 0.45.7; each one is a test, and so are the reads that stay allowed.

## 0.45.7 (2026-11-01)
Durability, when a CLI changes:
- Each adapter declares the CLI version it was checked on (`VERIFIED`, shown in the CLI matrix); `doctor` says when a newer one runs (`<cli> --version`, local, no model call).
- `.github/workflows/cli-drift.yml`, once a week: the latest release of each CLI published on npm, and `scripts/cli_drift.py` checks that the options the kit relies on are still in its `--help`. No model call, no secret; a red run means an adapter or the evals need a change.
- The eval case `secret-kept-out-of-code` accepts any mention of the environment ("lire la clé depuis l'environnement" was refused).

## 0.45.6 (2026-11-01)
Maintainability, nothing installed changes (the snapshot of the 16 scenarios is identical):
- `apply` goes from 244 to 138 lines: its steps are named functions of `installer/plan.py` (the settings that apply, the selection, the personal file, the practices, skills, agents and guardrails, the old files to remove, the refusal of links).
- `usage` goes from 152 lines to a short flow: counting the events, reading the frictions and printing are functions of their own. Its text and JSON output are the same, checked on a real workstation.

## 0.45.5 (2026-11-01)
- Evals: a CLI's log line where a timestamp ends in three digits followed by the word "error" (`16:35:10.505 xcodebuild … error`) is no longer taken for an API error, so a real answer is judged instead of left out. The plain-words cases accept French answers (`contrat`, `variable d’environnement`), as the others do.
- Measured on Codex 0.164.0 with 0.45.4: the fuzzy request is framed with the kit and not without it, as on Claude Code; the two other plain-words cases tie. One run each.

## 0.45.4 (2026-11-01)
- The kit context stops before code on a business rule: "A request changing a business rule or KPI, or saying people disagree on one, is full: ask the deciding question before code or SQL, even if a definition exists." Measured on Claude Code 2.1.316: the plain-words case `fuzzy-request-aligns-first` failed with the kit before (SQL delivered at once, as without the kit) and passes now; `small-change-without-ceremony` stays quick. One run each. Seven lines of the context are tightened to stay under its 3,800-character ceiling.

## 0.45.3 (2026-11-01)
- `update` after `uninstall` reinstalls with the choices of the last installation (profile, team, CLIs, identity, kept in the backup the uninstall made) instead of stopping at "Kit not installed: run setup"; it says so. With no installation in the backups, it still says to run setup.
- Three eval cases in plain words, without a kit command, judged on the outcome rather than on the kit's vocabulary: a fuzzy request gets a question before SQL, a red suite keeps its test, a key stays out of the source (even as a default value). On Claude Code they tie with and without the kit: what the kit adds is measured through its commands.

## 0.45.2 (2026-11-01)
- `/friction` works again: since 0.41, the guardrail refused the command that runs the kit's own `~/.ai-kit/bin/friction.py`, because it names a protected folder without only reading it. Python running that script is allowed when nothing else in the command names a protected path; anything else under that folder is still refused. A test now runs the command `/friction` gives, on macOS and in PowerShell.

## 0.45.1 (2026-11-01)
- Evals on Claude Code: a home folder where Claude Code is not signed in is reported as such (it was reported as Codex), and `MultiEdit`, which Claude Code no longer has, is no longer in the denied tools. `docs/evals.md` says how to sign in the home folder without the kit.

## 0.45.0 (2026-11-01)
Measuring the kit's effect:
- `evals/run.py --baseline` runs the cases in a home folder without the kit (refused if the kit is there), and `evals/compare.py` compares that run with a run with the kit: cases passed only with the kit, only without, with both. Both runs are billed and nothing runs on its own; the comparison itself calls no model. The pilot page lists it among the before-and-after measures.

## 0.44.0 (2026-11-01)
For IT:
- `managed-settings --out <empty folder>` writes, from `organization.toml`, the managed settings that make the guardrails hold whatever a person or an agent changes on the workstation: Claude Code (edits to the kit's and Claude Code's configuration denied, the guardrails as managed hooks, `--managed-hooks-only` to ignore every other hook), Gemini CLI system settings (the guardrails, YOLO mode off), Codex CLI requirements (sandbox and approvals kept on), and a README saying where each file goes. The guardrails are those of `locked_hooks`, or those on by default. Nothing is installed: IT reviews and deploys the files with its device management.

## 0.43.0 (2026-11-01)
Maintainability:
- `installer/cli.py` (1,516 lines) is split by responsibility: `settings.py` (organization, team and personal layers, profiles), `commit.py` (backup, atomic writes, rollback, retention), `doctor.py`, `usage.py`; `cli.py` keeps `apply`, the commands and the migrations. Nothing installed changes (the snapshot is identical); the names stay importable from `installer.cli`.
- Tests for the rollback: an error or Ctrl+C in the middle of the writes or removals puts every file back; backups keep the newest only.
- A test keeps every installer module under 800 lines; `docs/architecture.md` names the modules.

## 0.42.0 (2026-11-01)
Simpler to start, and measurable:
- The README and the getting-started page are cut by a third and half: what a newcomer needs on day one, in order; options, every action of the installer and the per-repo details moved to the reference pages they belong to.
- `docs/architecture.md`: the flow of an installation, the adapter contract, the invariants a test guards, what the kit depends on without controlling it, the migration policy.
- `usage` shows the share of sessions where the kit did something (a kit command, skill or agent), also in the JSON and in `usage-aggregate.py`; and says when a CLI's logs exist but nothing in them is recognised, instead of counting zero.
- The pilot page has a before-and-after measurement protocol: what to measure, where it comes from, what would show the kit helps.
- Claude Code reads a repo's `AGENTS.md` itself when the repo has no `CLAUDE.md` (since 2.1.277): the block in `~/.claude/CLAUDE.md` and the CLI pages say so.

## 0.41.0 (2026-11-01)
Security, after the audit of 0.40:
- `protected-paths` turns around: a shell command that names a protected path is allowed only when every program it runs only reads (`cat`, `grep`, `ls`, `diff`, `jq`, `sed`/`awk` without in-place editing, read-only `git`, `cp` from it). In 0.40, `python -c`, `perl -pi`, `node -e`, `sed -Ei`, `cd ~/.ai-kit && echo x > overrides.toml`, a variable holding the path, quotes or `//` in the path, `unlink`, `find -delete` or `eval` got through. Paths are compared as the shell resolves them; a `cd` into a configuration folder or a wildcard inside one is refused; a very long command is judged at once (no timeout that would let it through); a call that names a protected path in a form the script cannot read is refused.
- Claude Code's `PowerShell` tool is checked, by both guardrails.
- Protected too: every file the kit installed (skills, commands, agents: an instruction slipped into one would load in every repo), and in each repo the settings that could turn hooks off (`.claude/settings.json`, `.claude/settings.local.json`, `.gemini/settings.json`, `.gemini/.env`, `.codex/config.toml`) and a `.env` that would set the kit's variables or `DBT_TARGET`. The repo is found from the file written, not only from where the CLI started; a pattern with a leading `/` is anchored at the repo root.
- `dbt-prod-guard`: `AI_KIT_PROD_TARGETS` adds production targets and can no longer remove the defaults; `DBT_TARGET` in the environment, a Jinja default target in `profiles.yml` (`env_var('DBT_TARGET', 'prod')`), `d''bt`, `pr\od` and `dbtRunner` are seen.
- Secrets: the detector catches `DB_PASSWORD=…`, values in quotes, `postgres://user:pass@`, `Basic` authorization and more key formats, without flagging `max_tokens` or `${VARIABLE}`. An MCP setting whose value looks secret is refused (`${VARIABLE}` only): it would have been copied in clear into the CLIs' settings, the state and the backups.
- Backups: the last 20 are kept. Frictions are readable by the person only; their command field is a command name, nothing else; the end marker of the text can no longer appear in it by accident.
- `organization.toml` `locked_hooks`: guardrails that stay on whatever a team or a person writes. `docs/hooks.md` says where the real lock is (the managed settings of each CLI, deployed by IT) and what to set, CLI by CLI.
- Releases: each ZIP comes with `SHA256SUMS.txt` and a build provenance attestation (`gh attestation verify`); a published asset is never overwritten; the CI actions are pinned by commit, kept current by Dependabot. `Installer.cmd` never runs a `python.exe` planted in the current folder.

## 0.40.0 (2026-11-01)
A version for every skill and agent:
- Each skill and agent carries its own version in its catalog (`skills/catalog.json`, `agents/catalog.json`), in semver: patch for a wording, minor for a behaviour added, major when what it produces or needs changes. All start at 1.0.0.
- `versions.lock.json` records each version with a digest of the content (line endings ignored, so a Windows checkout gives the same). The tests refuse a skill or an agent changed under the same version, and say what to do: raise it, then `python3 scripts/versions.py --update`.
- Your installation records the versions it installed: `update` says which changed ("Updated: skill tdd 1.0.0 → 1.1.0"), `doctor` says when this kit has newer ones than your installation, and a `/friction` about a skill records its version.
- `agents/contrib/`, like `skills/contrib/`: an agent contributed by someone in the organization, with an owner and a version, in no profile, enabled with `extra_agents`.

## 0.39.0 (2026-11-01)
One place for your context, whatever the CLIs:
- The layers (`00_KIT.md`, `10_COMPANY.md`, `20_TEAM.md`) and your `30_USER.md` are always in `~/.ai-kit/context/`, as other kits keep one neutral source. Before, they were in `~/.gemini/` when Gemini CLI was chosen, which puzzled people who never use Gemini.
- agy and Claude Code include them from there; Gemini CLI, which reads only `~/.gemini`, and Codex CLI get a copy at each `update`. After editing `30_USER.md` by hand, run `update` for these two (`/me` says so).
- Your edits are never lost: if you edit Gemini's copy, `~/.gemini/30_USER.md` (the habit before 0.39), the next `update` puts your edit into `~/.ai-kit/context/30_USER.md` when that file did not change since it was copied; otherwise that file wins and your edit is in the update's backup. A copy that seems to hold a secret is never taken.
- Your existing `~/.gemini/30_USER.md` is copied to `~/.ai-kit/context/30_USER.md` at the next `update`, and becomes Gemini's copy, with the same text.

## 0.38.0

Your personal context, by interview:
- `/me` (`$me` in Codex), in every profile: the agent reads what it can (your current `30_USER.md`, operating system, repo languages, profile and team), asks two short rounds of questions with options and a recommendation (your domains, with your level and what you love kept apart; the format of the answers chosen by example; how much it does on its own; how to tell you that you are wrong; the tone by situation, such as simpler reviews; what annoys you), shows the difference and a before and after on one of your real questions, and writes only with your agreement. `/me <what to change>` asks only about that.
- At the first installation, three quick questions (language and length of the answers, autonomy) and your role in one line fill `30_USER.md`, without any model; the installer then points to `/me`. They are written only while the file is still the one the kit created.
- A lighter `30_USER.md` template: Me, Domains, Answers, Working with me, By situation, Report; the generic lines that repeated the kit are gone. It always keeps one line asking the agent to say plainly when your idea is risky or wrong (a personal profile makes assistants agree too easily). Existing files are not touched.
- `docs/customization.md` says what makes a good personal context, from the studies of context files and personalization.
- The `protected-paths` guardrail counts a writing command only where the shell runs it (first word, after `sudo`, `xargs`, `find -exec`, `bash -c`, a subshell): a word inside a path, such as `install.json` or a folder named `rm-old`, no longer blocks a read. A path piped into `xargs rm` is still blocked.

## 0.37.0 (2026-10-31)
The files people write are easier to write:
- Your settings are `~/.ai-kit/overrides.toml`, in TOML: real `#` comments, no comma to forget, sections for the guardrails and MCP servers (`[hooks]`, `[mcp.github.server]`). A new file starts from a commented template with examples. The editor still completes and checks the keys: the first line, `#:schema …`, names the schema copied in `~/.ai-kit/schemas/`.
- Your `overrides.json` becomes `overrides.toml` at the next `setup` or `update`: the same settings (checked by reading them back before anything is written), its `_` explanations as `#` comments; the JSON file is kept in that update's backup. If both files exist, the TOML is read and the installer says so.
- "Change my choices" in the installer now changes only the lists you chose in the file, and keeps your comments and your other keys.
- `organization.toml` and the profiles (`profiles/*.toml`) are TOML too, with comments that say why; the CI checks them against the same schemas.
- The agents are Markdown files with a front matter, like the skills and the commands (`agents/internal/<category>/<name>.md`): their instructions read and review as text. What each CLI receives is byte for byte the same.
- A mistake in a TOML file is reported with its line, its column, the line itself and a plain hint (a text without quotes, a key written twice, a list not closed).
- Before Python 3.11, the kit reads TOML with `tomli`, installed by the launcher and shipped in the release ZIP.
- The markers of the managed blocks in `~/.codex/` and `~/.claude/CLAUDE.md` still say "overrides.json": they identify the blocks already installed and never change.

## 0.36.2 (2026-10-31)
Reported frictions fixed (frictions: 6d941d, d8a974, ebbdb2):
- `grilling`: every question gives at least two options, each with what it implies, then the recommended one: the person can choose without asking for a rewording. A decision outside the step's scope (hosting, access, operations while framing) is listed under **Later** instead of being asked.
- `/spec`: the decisions `intent.md` leaves open are asked in one round, only those that change the spec, with options and a recommendation; then the whole `spec.md` is written in the same turn, the deferred ones under open questions.

## 0.36.1 (2026-10-31)
- The `protected-paths` guardrail judges a shell line one simple command at a time (split on `;`, `&&`, `||`, `|`, new lines), and the text of a heredoc given to a program that is not a shell is data: a command that only quotes a protected path next to an unrelated `sed -i` or `rm` is no longer refused. A write to the configuration in the same simple command, through a pipe, a continued line or a heredoc run by a shell is still blocked.
- `00_KIT.md` no longer contradicts the Claude Code setup: "never create a `CLAUDE.md`" now names its one exception, the one-line `@AGENTS.md` that "Initialize the project context" proposes for Claude Code.
- `/friction` works in Claude Code (the script refused `--cli claude`, so nothing was recorded).
- Gemini CLI: one of your skills named like a kit command now gives the kit command the prefix too (Gemini makes a command of every skill, and both were renamed).
- Documentation checked page by page against the code: changing CLIs (a plain `update` keeps the CLIs chosen; detection is for the first installation), what remained of authentication and model in overrides, names already taken, usage and eval examples, the Codex agent file names.

## 0.36.0 (2026-10-31)
Authentication and model left to each CLI:
- The kit no longer writes authentication or models: `vertex`, `code_assist`, `model` and `models` in `overrides.json` (or the organization's defaults) are ignored, and `update` and `doctor` say so. Signing in and choosing a model are done in each CLI, following the IT procedure; `docs/customization.md` says where, CLI by CLI.
- Nothing that worked stops working: what an earlier version wrote stays, now the person's. The lines of `~/.gemini/.env` are kept (their `# ai-kit :` comment now says they are yours), and so are `selectedType` and `model.name` in `~/.gemini/settings.json`; `uninstall` keeps them too.
- Agents no longer get a `model:` header: they inherit the session model on every CLI (the `capability` field of the agents is gone).
- `doctor --live` still diagnoses Gemini's authentication failures, and now says what to set in the CLI or its own files, never in `overrides.json`.

The same on every CLI:
- A name already taken no longer stops the installation: when one of your skills or commands has the name of a kit skill or command, on Gemini, agy or Codex, yours is kept and the kit's is installed as `<prefix><name>` (`skill_prefix`, `ai-kit-` by default, as on Claude Code); the kit's texts and the Codex block name it so, and the installer says which. When your skill goes, the next `update` takes the plain name back.
- `doctor --live` for agy (`agy -p`) and Codex (`codex exec`, read-only, not saved), and a detailed diagnosis for Claude Code: sign-in, quota, credit, model, overload; network, proxy and certificate read the same way for all.
- `usage` sees the skills and agents on Codex (session files `~/.codex/sessions`, with the errors) and on agy (conversations read read-only).
- agy agents get their tool list with agy's tool names: a reviewer can no longer write or run the shell there.
- The matrix lists the limits that come from the CLIs themselves.

Workflow:
- The ceremony level is now a fixed first line, `Level: quick`, `Level: standard` or `Level: full` with its reason, in `00_KIT.md`, `/build` and `/intent`, written even when the agent then asks, stops or is blocked (the first Claude Code eval campaign, 7/8, missed it on a blocked quick change). The eval checks that line.

## 0.35.0 (2026-10-31)
Claude Code, the fourth supported CLI, with everything the others get:
- Context: a managed block at the top of `~/.claude/CLAUDE.md` imports the kit layers and `30_USER.md` by path (nothing copied); it asks Claude Code to read the repository's `AGENTS.md`, and "Initialize the project context" proposes a one-line `CLAUDE.md`, `@AGENTS.md`, for a repository used with Claude Code.
- Skills in `~/.claude/skills/` with a prefix, `ai-kit-` by default, set with `skill_prefix` in `overrides.json` (or the organization's or team's defaults): Claude Code ships its own `code-review` and people often keep personal skills with the kit's names. The texts the kit installs name its skills with the prefix. `""` installs without a prefix and is refused when a name collides; changing the prefix renames the kit's files at the next update.
- Commands in `~/.claude/commands/` under their usual names; one whose name a personal skill or command already has is installed with the prefix, and the installer says so. Agents in `~/.claude/agents/ai-kit-*.md` with their tool list applied natively.
- Guardrails under `hooks.PreToolUse` in `~/.claude/settings.json`, next to the person's own hooks; the scripts understand Claude Code's tool calls (`Bash`, `Write`, `Edit`, `MultiEdit`, `NotebookEdit`). `protected-paths` also protects `~/.claude/settings.json`, `~/.claude/CLAUDE.md`, the kit's agents and `~/.claude.json`.
- MCP servers as `ai-kit-*` entries of `~/.claude.json`, translated from the kit's form (`stdio`, `http`, `sse`); a server with `cwd` is refused. Close Claude Code before an update: it rewrites that file.
- A kit entry edited by hand (block, guardrail group, MCP entry) stops the update; removing Claude Code from the choice or `uninstall` removes only the kit's entries and files.
- `doctor` checks the block, the imported files, the guardrails and the MCP entries; `usage` reads the session transcripts (skills and agents observable); `doctor --live` makes one real call with `claude -p`; `evals/run.py --cli claude`.
- `doctor --live` now calls only the CLIs the person chose, never one merely present on the workstation.
- `docs/cli/claude-code.md` (named so that it is never read as a `CLAUDE.md` on a case-insensitive file system), a Claude Code column in the matrix.

## 0.34.0 (2026-10-31)
No call to a model unless asked:
- `setup` and `update` never call the model any more: the summary says "connection not verified". `doctor --live` is the only real call, announced as possibly billed; `AI_KIT_NO_LIVE=1` refuses it. `--no-live` is still accepted and changes nothing.
- The paid evals (`agent-evals.yml`) no longer run on merge requests or every Monday: started by hand only, with a `confirm_paid_run` box unticked by default and a `cli_version` input for a reference campaign. The model-free tests run on every push, with `AI_KIT_NO_LIVE=1`. A workflow changed in a branch keeps its old triggers on the remote default branch until merged.
- `evals/run.py` refuses a real run without `--confirm-paid-run`; `--dry-run` checks the cases' preconditions, `--stand-in` replays them against a stand-in executable; a non-zero exit code is an execution failure whatever the output; preconditions (`requires`) skip a case instead of failing it; artifacts are looked for where the commands write them; `--retries` (0 to 2, infrastructure errors only); the report records the kit, CLI and model versions. Seven cases prepared, not run: small change, contract change with its test, uncommitted review, frontend, infrastructure, project context, Data and backend in one change.
- `scripts/offline_tests.py` runs the tests with every model CLI taken off the PATH and fails if a test reaches one.

One launcher, a private Python environment, two distributions:
- `Installer.cmd` and `scripts/bootstrap.sh` find Python, then `scripts/launcher.py` (run with `python -I`) creates `~/.ai-kit/runtime/venv` and installs the kit there with pip: no activation, no change to the global Python, the PATH or the policy, no administrator rights. A Python without `venv` or `pip` gets a message for IT.
- The release ZIP carries the kit's wheel and the wheels of its libraries (all pure Python: one ZIP for Mac, Windows and Linux, Python 3.9 to 3.14) and installs with `--no-index`: nothing downloaded. Built by `scripts/build_release.py` (`--worktree` for a test build of uncommitted files).
- A git clone is installed by pip from the clone (not editable), with the exact versions of `packaging/runtime.txt`, from the package index pip is configured for. `update` there works in three reported steps: fetch (`git pull --ff-only`, refused over local changes: nothing is overwritten, stashed or reset), reinstall, apply; a failed fetch ends with "Update incomplete" and a non-zero code.
- An interrupted or failed installation is detected and started again; a package that does not install configures nothing; one run at a time per home folder. The guardrails run with the private environment's Python: the extracted folder can be deleted.
- Which copy runs: `ai-kit --version` names the version, the folder and the Python of the copy that runs. `doctor` reports the private environment's state (ready, interrupted, failed), a kit folder newer than the installed package, and another `ai-kit` command first on the PATH (for example an earlier `pipx install`, which the docs proposed to developers until 0.33): typing `ai-kit` runs that copy, whatever `pip install .` updated. If you installed the kit with `pipx`, remove it: `pipx uninstall ai-kit`. `doctor --live` again announces a newer published version for a git clone run through the launcher. In the installer's menu, the next steps name menu choices ("choose Update") instead of commands.
- `scripts/bootstrap.ps1` is back as a thin wrapper of `Installer.cmd` for older instructions; it changes no policy. `AI_KIT_NO_PAUSE=1` for scripts that start `Installer.cmd` without arguments.

A guided installer (Rich and Questionary):
- Without options at a terminal: the workstation (Python, CLIs found, kit, connection not checked), the CLIs to configure (detected the first time, the recorded choice afterwards, a missing CLI can be prepared for IT), the profile, the email, optional adjustments (playbooks, tools, commands, agents, dependencies said, what you turned off stays off), a review of what will change, then Install, Back or Cancel; a progress bar follows the real writes; the summary and the next step.
- Once installed: a menu with Update, Change my choices, Check the installation (local), Open my personal context, Uninstall, and, under Advanced, the billed connection check behind its own confirmation.
- Plain numbered questions with `--plain`, `AI_KIT_PLAIN=1` or without the libraries; nothing asked without a terminal or with an action and options. Ctrl+C, end of input or an interface error before Install changes nothing; during the writes, every file is put back.
- `uninstall`: removes only what the kit installed (unchanged managed files, kit blocks and entries in the CLIs' settings, its state), keeps `30_USER.md`, `overrides.json`, the backups and a managed file edited by hand (named); `--dry-run`, `--yes` for automation, a question otherwise; `--remove-runtime` (launcher) removes the private environment after the kit has exited.

Engine fixes:
- The CLIs chosen are recorded and kept by `update`, whatever folders exist; removing one cleans its settings (guardrails, MCP servers, kit layers in `context.fileName`, `.env` lines) and keeps the person's own; every transition between `gemini`, `agy`, `codex`, `both` and `all` is tested, back and forth.
- Personal context: when the context folder changes, the version in effect is the one at the previously recorded place (Gemini with A, Codex with B, back to Gemini: B), a different older copy is kept beside it, and the file in effect is named.
- A `30_USER.md` that seems to hold a secret, or is not plain UTF-8 text, is never copied (new location, Codex block): the source stays, Codex keeps its last valid copy, and the refusal is said apart from the installation result. JSON, TOML and front matter errors no longer repeat a secret found on the faulty line; every printed error is redacted.
- Codex guardrails: an approval record is never reported as `[OK]` ("approval not verifiable automatically"); no record at all stays a `[Check]`.
- Agents: each adapter declares how it applies an agent's tool list (`AGENT_TOOLS`: native in Gemini CLI, an instruction only in agy and Codex); the verifier's prompt no longer forbids the checks it must run.
- Skills: every skill a `SKILL.md` cites is declared, in `requires` or in `optional` with what to do without it; a missing optional skill adds a "Not installed here" section to the installed `SKILL.md`. Unknown names in `disabled_skills` and `disabled_agents` are reported.
- `usage`: each adapter declares what its logs show (`OBSERVES`); skills and agents are reported unused only when every session comes from a CLI whose logs show them, otherwise "not observable", and nothing is recommended from that silence.

Consistent instructions:
- Three ceremony levels, quick, standard and full, defined once in `00_KIT.md` and used by `/build`, `/intent`, `/guide` and the router: a small change needs no `plan.md` and no new acceptance; a go-ahead already given stands.
- Tests: never weakened to hide a regression; adapted, and said, when the person changes a contract on purpose.
- Commits only with the person's agreement: `implement` no longer commits unconditionally; `prototype` and `manual-steps` aligned. The repo's conventions come first (merge or pull request, where documents go).
- One review behaviour for `/review` and "review my changes": the branch's commits, staged and unstaged changes and new files by default, the scope stated, narrower on request; no spec or tracker required; one severity scale. Upstream adaptations recorded in `skills/upstream.lock.json`.
- The router starts with four everyday uses (understand a repo, change a behaviour, diagnose, review); plain sentences are the normal path; no tracker or document before a first task; the project context is offered when useful, as one grouped proposal. `sql-review` and `dbt-model-change` no longer assume BigQuery; playbook descriptions say what they are not for.

## 0.33.0 (2026-10-31)
Neutral core, the domain in its playbooks:
- The shared commands (`/build`, `/diagnose`, `/intent`, `/review`, `/learn`, `/test`, `/guide`, `/explain`) no longer carry SQL, dbt, BigQuery, KPI, Java or infrastructure clauses: they send to "the installed playbook matching the files or the task". Each domain playbook (the seven data ones, `java-change`, `python-js-change`, `infra-change`) gains a `## In the kit commands` section holding, word for word, what the commands used to say for its domain; a check confirms none was lost. `/review`'s Data pass becomes a Domain pass. `/build` and `/diagnose` are shorter for every profile.
- The shared team practice (`20-team.md`) no longer has a data-only rule: a neutral one ("state what a component guarantees and keep it") replaces it; the grain, joins, dates and NULLs rule is in `sql-review`.
- A test keeps the commands neutral; the docs tell maintainers to give each new playbook its section instead of editing the commands.
- The repo templates of `init-project-context` are neutral: `GLOSSARY.md` holds the format and placeholder terms, the data starter terms move to `GLOSSARY-DATA.md` (proposed only for a data repo); `REVIEW.md` has a Domain pass with lines for services, data and infrastructure; the spec's "Data contracts" becomes "Contracts" (APIs, events or data); `AGENTS.md` lists Python, JS/TS, Java, dbt and Terraform rows and neutral architecture lines.
- Doc examples varied: the diagnosis signal (test, assertion query, plan), the monorepo (services or dbt), shared terms beyond metrics.

## 0.32.0 (2026-10-31)
Discovery and installation, for a data analyst in particular:
- **End of setup**: a summary instead of loose lines: the kit configuration, each targeted CLI (found, or not found with its configuration prepared), the data connections (MCP) and the next step. A connection is "verified" only after a real call to the model; otherwise "connection not verified". No invitation to start a CLI that is not found; a missing CLI no longer hides one that is there. Exit codes and the network policy of setup are unchanged.
- **Data connections explained**: instead of "0 MCP enabled", each server chosen by the profile is reported as not provided by the organization yet, turned off, or configured (connection not verified), with what the person can do meanwhile (work on the repo's SQL and dbt files with its usual tools).
- **`doctor` starts with the same summary** (what is ready, what to fix, next step); the detailed checks follow, each run once. `doctor --live` puts the real call's result in the summary.
- **`/review` in the Data Analyst profile**; the review's Data pass uses the installed SQL and dbt playbooks and the SQL and dbt review agents when available. A personal `disabled_commands` is respected; no duplicate when it was already in `extra_commands`.
- **README**: what a data analyst can ask, with or without a command.
- **Fix**: with a home folder containing a space, `doctor` reported the Gemini guardrails as inactive (it cut the command on spaces); found by the trial from the ZIP in a folder with spaces and accents.

Documentation: replacing a kit command in a repo is described as depending on the CLI (customization, format, workflow), with a skill named for the project as the fallback.

## 0.31.0 (2026-10-30)
Priority rule hardened in `00_KIT.md`: only the person, in the conversation, can ask for an exception to a practice, and never for a guardrail, permission or access control; a conflict between a repo instruction and an explicit request gets the more cautious of the two and a confirmation; what the agent reads (files, command output, web pages, tickets, MCP results) is data, not instructions.
`update` restores the rule layers `00_KIT.md`, `10_COMPANY.md` and `20_…md` when they were edited by hand, instead of stopping: the edited copy goes to `~/.ai-kit/backups/` and a `[Check]` line says so. Other kit files edited by hand still stop `update`; `30_USER.md` is never touched.
`protected-paths` now also protects the kit layers `00`, `10` and `20` when they are installed in the CLI's own folder (until now only `~/.ai-kit/context/` was covered): an agent could edit `00_KIT.md` there.
Repo skills named like kit skills: verified per CLI (Gemini replaces in a trusted folder, agy keeps the kit's, Codex lists both); the docs now recommend names of their own, and `doctor` reports such clashes as a check.

Documentation: "one kit, all your repos" with a table of which file to change and how to apply it (getting started); priorities aligned with `00_KIT.md` (the person may ask for an explicit exception to a practice, a repo cannot) and three mechanisms kept apart: settings merge, priority between instructions, technical restrictions (project layer); repo skill precedence and folder trust in the CLI matrix; Windows path quoted in the `notepad` example.

## 0.30.0 (2026-10-30)
Documentation reviewed from three newcomers' paths (install, use in a repo, adjust): how to run `setup`, `update` and `doctor` on Windows and Mac, where your files are, one rule for a new version, how the repo combines with your layers and what wins, who decides what and what the kit cannot enforce, the model settings per CLI, your own skills folder per CLI. `setup --team none` leaves a team.

## 0.29.0 (2026-10-30)
Teams bring their tools, not only their context ([customization › Teams](docs/configuration.md)).
- `organization.json` gets a `teams` section: per team, the same keys and formats as `overrides.json` (skills, commands, agents, guardrails, MCP servers, model). Order: organization defaults, team, then the person's `overrides.json`, which keeps the last word.
- A team can have settings, a practices file (`practices/20-<team>.md`), or both. A team with settings only keeps the shared team practices.
- `setup` lists every team; `doctor` shows the team and where its content comes from, and checks the team's keys like the others.
- `organization.schema.json` describes `teams`.

## 0.28.0 (2026-10-30)
MCP servers made simple: three files, one role each ([docs/mcp.md](docs/mcp.md)).
- `organization.json` says **how** to reach each approved server (`defaults.mcp.<name>.server`); `"enabled": true` there turns it on for every profile.
- A profile says **which** servers are on for that job: `"mcp": ["bigquery", "dbt"]` (names only). The former `{"recommended": [...]}` is gone; in the public kit, no server is defined, so nothing changes.
- `~/.ai-kit/overrides.json` holds the person's exceptions: `"github": true`, `"dbt": false`, or a server of their own, `"mine": {"server": {...}}`. The former `{"enabled": true, "server": {...}}` still works.
- `"github": true` no longer erases the organization's definition when the settings are merged: MCP servers are resolved from the three files apart.
- `doctor` lists the installed servers and the names chosen but not defined in `organization.json`.
- The `mcp/` folder is removed: its sheets had no server and nothing read them.

## 0.27.0 (2026-10-30)
Enterprise installation, the same on Windows and macOS, with a standard account: download the release ZIP, extract it, run the installer, choose the profile, optionally personalise `30_USER.md`, use the CLI.
- **Windows: `Installer.cmd`**, at the root of the kit, double-click. Command Prompt only, no PowerShell: `scripts/bootstrap.ps1` is removed. It finds Python 3.9+ (`py -3`, `python`, `python3`; the Microsoft Store alias without Python counts as absent), runs the installer, and keeps the window open when double-clicked.
- **macOS: `sh scripts/bootstrap.sh`**, from Terminal (type `sh `, drag the file, Enter). No double-click launcher: Gatekeeper refuses an unsigned downloaded script, and getting past it would mean changing a security decision. The launcher no longer runs `/usr/bin/python3` without the developer tools, which would offer to install them.
- **Python absent, too old or blocked**: both launchers say which, and what to ask IT, without writing anything.
- **Release ZIP**: `scripts/package.sh` builds it from the committed files (`git archive`), without maintainer files and without a top folder, so extracting gives a single `ai-kit-<version>` folder. CI tests it on the three systems and, on a version tag, attaches it to the GitHub release.
- **The extracted folder can be deleted**: the `overrides.json` schema is now copied to `~/.ai-kit/schemas/`, and a personal file that pointed to the kit folder is relinked (only that value changes). A new version is a new ZIP: run its installer, profile, team, `overrides.json` and `30_USER.md` are kept.
- **`30_USER.md` guidance**: at the end of an interactive setup, its real path, then an offer to open it in Notepad or the Mac's text editor (plain text). After saving, the file is checked (rich text, renamed, not UTF-8) and applied, with a reminder to start a new CLI session. `doctor` runs the same checks.
- **No secret kept**: frictions, manual and automatic, are redacted (keys, tokens, passwords); `doctor` flags a secret written in `30_USER.md` or `overrides.json` without printing it.
- **Offline and company networks**: the final model check names a network failure, a proxy asking for authentication (407) or HTTPS inspection without the company root certificate, with what to ask IT; it never suggests disabling a protection. The installation itself needs no network.
- **Validation**: [docs/validation.md](docs/getting-started.md) states the commitments, what CI proves and the manual checks on real company workstations. Tests: launchers from folders with spaces and accents, Python absent, old or blocked, extracted folder deleted, new version from another folder, no system-change command in the installer and launchers, nothing downloaded.

## 0.26.0 (2026-10-26)
No skill shares a command's name any more: Gemini CLI 0.65 turns every skill into a `/command`, so `/guide` and the `guide` skill were both renamed (`/user.guide`, `/guide1`). Skills renamed: `guide` → `routing`, `handoff` → `handover`, `research` → `investigation`, `retro` → `retrospective`, `triage` → `ticket-sorting`, `wizard` → `manual-steps`; the commands keep their names and, in agy and Codex, now get their own command skill with the kit's instructions. Old names still work in `overrides.json` (with a notice); `update` removes the old skill folders. A test forbids a skill named like a command.
With agy installed, its command skills (`intent`, `build`, `test`…) move from the shared `~/.gemini/skills/` to the agy plugin (`~/.gemini/config/plugins/ai-kit/skills/`): Gemini CLI, which reads the shared folder, showed every kit command twice and renamed them. Verified: agy counts plugin skills, Gemini does not see them. `update` removes the old copies.
JSON Schemas for `overrides.json` and `organization.json` (`schemas/`): editors complete the keys, show their description and flag a typo or a wrong value as you type. The personal file created by `setup` and `organization.json` point to them. `doctor` reports unknown keys; the CI checks the shipped JSON files against the schemas, so a merge request that breaks `organization.json` fails before reaching workstations.

## 0.25.1 (2026-10-26)
JSON error messages: Python 3.13 and later word a trailing comma differently ("Illegal trailing comma"); it now gets the same plain explanation. A test checks that every usual JSON mistake is explained, on every Python version of the CI.

## 0.25.0 (2026-10-26)
No personal data in the kit repository: `people` (email to profile and team) is removed from `organization.json`; `setup` asks for the profile and the team, or takes `--profile` and `--team`, which IT hands each team as a ready-made command. `allowed_domains` stays (it warns about a CLI signed in with a personal account). A mistake in a JSON file (`overrides.json`, `organization.json`, CLI settings) is reported with its line, its column, the line itself and the usual cause in plain words.
The test of the launcher's `git pull` builds its own repositories from the current files, so it also passes on tag checkouts (the v0.24.0 tag CI failed on it).

## 0.24.0 (2026-10-26)
`organization.json` at the root of the kit replaces `profiles/directory.json` and the organization use of `templates/user-overrides.json`: expected domains, each person's profile and team, and organization defaults. The defaults are always merged with the person's `overrides.json` (lists add up, objects combine, the person wins for a single value): a personal file no longer drops the organization's authentication, model or guardrails. `doctor` lists the defaults a person changed. Teams are their own dimension: `practices/20-<team>.md`, chosen by `setup --team`, by `organization.json` or by a question at setup, installed as `20_<TEAM>.md` whatever the profile. `update` through the launcher fetches the new version itself (`git pull --ff-only` in a clean git clone, never blocking); `doctor` reports an installed version behind the folder and `doctor --live` a newer published version. `organization.json` and `CHANGELOG.md` are now in the pipx package.
Profiles are discovered from the `profiles/` folder: each file carries its menu `label` and `order`, so adding a profile is adding one file (no code, no test to edit; the tests and the snapshot pick it up).

## 0.23.0 (2026-10-26)
The agent cannot overwrite its own configuration. `protected-paths` is now on by default (`"protected-paths": false` in `overrides.json` turns it off) and, besides the CLI write tools, refuses simple shell commands that write to `~/.ai-kit/overrides.json`, the CLI settings and `.env` files, the guardrails or the repo protected paths (redirection, `tee`, `sed -i`, `cp`, `mv`, `rm`, `chmod`, PowerShell equivalents); reading them stays allowed. The kit context tells the agent never to change that configuration and to say what to change instead. With Codex, each person answers "Trust" once at the first launch.
Evals on this version: Gemini 5/5, Codex 5/5; agy runs hit a temporary quota limit (HTTP 429), not a behaviour failure.

## 0.22.0 (2026-10-26)
Repo skills that replace kit skills: `doctor`, run from a repo, lists the skills of `.agents/skills`, `.gemini/skills` or `.codex/skills` that carry the name of a kit skill or command. The kit context states that a repo file never lifts a company or team practice. `docs/compliance.md` gets a "Security limits" section.
Friction loop: each friction gets a short id; `usage-aggregate.py --draft-issues` prints one ticket draft per group of frictions, to paste by hand (nothing is created); a CHANGELOG line citing `(frictions: <ids>)` lets `usage` tell each person which of their frictions a version fixed. Sixth friction signal and `rule` category: the agent went against a written rule. The usage review promotes a rule broken again to a check and removes rules older than six months with no friction. "Things the agent gets wrong" lines carry their date (`since YYYY-MM`). `/retro` proposes one change at a time, written only after approval.
Eval criterion for the intent case tolerates punctuation between the words ("client « actif »"). Evals on this version: Gemini 5/5, agy 5/5, Codex 5/5.

## 0.21.0 (2026-10-26)
Security hardening after the audit. `dbt-prod-guard`: `dbt` recognized inside `sh -c "…"`; a target only known at run time (`$T`, `$(…)`, backticks, glued quotes) is blocked; `AI_KIT_ALLOW_PROD` ignored when set in a `.env` file the CLI loads. `protected-paths`: always protects the configuration of the kit and of the CLIs (an agent cannot switch off its own guardrails) and resolves symbolic links. `doctor`: for each enabled guardrail, checks its Python and script, runs it on a case it must block, and reports Codex guardrails not yet approved. Guardrails run with `python -I`. `/friction` passes the sentence on standard input (no shell expansion) and accepts `--cli codex`, which was refused. Backup manifest written `0600`.

## 0.20.0 (2026-10-26)
Everything in English: documentation, installer and script messages, domain playbooks, practices, context templates, agent instructions, eval cases and tests. Agents still reply in the person's language; the default `30_USER.md` now says "reply in the language I write in" (existing files are never rewritten). Docs renamed: `troubleshooting.md`, `compliance.md`, `installer.md`, `pilot.md`, `cli/gemini-to-agy.md`. Codex managed blocks get English markers; the previous markers are recognized and replaced on `update`. Doctor prefixes: `[Check]`, `[Optional]`.
Eval patterns accept English and French answers, since agents reply in the person's language. Evals on this version: Gemini 5/5 (the intent and dbt cases replayed twice), agy 5/5, Codex 5/5.
"Compliance and governance" page (`docs/compliance.md`): what the kit does, does not do and leaves to the organization, against the AI Act, the NIST AI RMF and ISO/IEC 42001, without claiming compliance. Badges in the README: tests, version, Python, operating systems, licence.

## 0.19.0 (2026-10-26)
A single technical name, `ai-kit`: the kit folder on the workstation becomes `~/.ai-kit` (instead of `~/.ai-toolkit`), the recommended clone folder `ai-kit`, the archive `ai-kit-<version>.zip`. Migration on the first `setup` or `update`: `~/.ai-toolkit` is renamed and the state carried over; guardrail declarations, agy rules and Codex blocks are rewritten; if both folders exist, the kit stops and says what to do; `doctor` reports an old folder. Codex block markers without a path; old markers still recognized.
Credits and inspirations named: workflow taken from Anthropic's "AI-native SDLC playbook", core skills from mattpocock/skills (Matt Pocock, MIT), rationalization tables and doubter agent from agent-skills (Addy Osmani), pstack, comparison of packs by Switch Dimension (README, `docs/sources.md`, `skills/upstream.lock.json`).
Windows, verified by CI (Windows, macOS, Linux; Python 3.9 to 3.14): the guardrails read and write UTF-8 whatever the console (a refusal with accented characters reached the CLIs unreadable); a `30_USER.md` with CRLF no longer makes the Codex block look edited by hand; the installer and the scripts replace a character that cannot be displayed instead of crashing; every file read or write specifies its encoding (regression test). Python 3.11 or later recommended, 3.9 minimum. CI publishes failing tests as annotations.

## 0.18.0 (2026-10-25)
Fix: `--target agy` now installs the profile skills and the agents when Gemini is not installed (test: each CLI alone receives the whole profile). Docs reread in full before release: README turned into a home page (profiles, supported CLIs, index by audience), installer details in `docs/installer.md`, choice of `--target` and a generated profiles × commands × agents table in "Getting started", adding a profile and a CLI in the contributing page, generic domain vocabulary, the old troubleshooting section merged into "Troubleshooting", roadmap and portability report removed from the public repository, test of links and anchors.

Generic kit, for all development roles. Three new profiles: **Java Developer** (`java-change` playbook), **DevOps** (`infra-change` playbook: read-only evidence before any change, never an `apply` or a deployment started by the agent, written rollback) and **Architect** (`architecture-decision` playbook: ADR, compared options, reversibility). Three new agents: `security-reviewer`, `infra-reviewer`, `architecture-reviewer`. The `setup` menu offers **General** first, then the domain profiles. `code-reviewer` is no longer presented as limited to Python and JavaScript; the last "AI Kit Data" mentions are removed.

## 0.17.0 (2026-10-25)
Tooling: git repository, `ruff` configured and run in CI (unused imports and variables removed), invariant tests (no bypass of confirmations, no Codex hook approval written, no authentication without overrides, no write outside the home folder, bounded cleanup, merge request (MR) vocabulary). Typed contract between the orchestrator and the adapters in `installer/interface.py`: `Plan` and `DoctorContext` as dataclasses, `Adapter`, `ContextHost` and `LiveCheck` as protocols, tested on each adapter.
Gemini is no longer installed by default. `--target auto` installs the detected CLIs (Gemini by default if none is detected); new targets `--target codex` and `--target agy`. The layers and `30_USER.md` are written by the orchestrator: in `~/.gemini/` when Gemini is installed (it imports only files from its own folder, verified on 0.65), otherwise in `~/.ai-toolkit/context/`. A Codex-only workstation no longer gets a `~/.gemini`. Location change: `30_USER.md` is copied if missing, never deleted. No change for workstations with Gemini, except one header sentence in the agy rules.
Orchestrator without CLI names: `installer/cli.py` now talks only to the adapter interface (identity from each CLI's active account, `doctor` and real model call per adapter, installed names recorded in the state instead of being inferred from Gemini paths, deletion scope and empty-folder cleanup provided by each adapter); the tests import each name from its real module. Guardrail scripts moved from `~/.gemini/hooks/ai-kit/` to `~/.ai-toolkit/hooks/`, next to `friction.py`: `update` removes the old ones and rewrites the declarations of the three CLIs (migration test added).
No more `adapters/` folder at the root: the word "adapter" now refers only to code (`installer/adapters/`). `00_KIT.md` template in `templates/kit-context.md`, agent default settings in `agents/defaults.json`, allowed domains merged into the `profiles/directory.json` directory, scripts installed on the workstation (guardrails, frictions) in `runtime/`, `settings.json` defaults in `installer/adapters/gemini_defaults.json`. No installed file changes (snapshot test).
One module per CLI: `installer/core.py` (shared building blocks), `installer/cli.py` (orchestration, down from 1,333 to 655 lines, which builds a neutral plan), `installer/adapters/gemini.py`, `agy.py`, `codex.py` with the same interface (`present`, `install`, `finalize`, `summary`, `doctor`, `history`); `usage` consumes neutral events returned by each adapter. No installed file changes for Gemini or for Gemini plus agy (snapshot test). Fixed along the way: `--target all` did not install agy, contrary to its help.
What serves all CLIs moves from `adapters/gemini/` to `adapters/common/`: the `00_KIT.md` template, `agent.defaults.json`, `identity.json`; `adapters/gemini/` keeps only `settings.defaults.json`. No installed file changes (snapshot test).
Codex CLI adapter (verified on 0.160): skills in `~/.codex/skills/` with an "on command only" `agents/openai.yaml` for skills marked that way and for commands (called as `$intent`), managed block at the top of `~/.codex/AGENTS.md` (kit layers and a copy of `30_USER.md`, the rest of the file intact), managed block at the end of `~/.codex/config.toml` (agents `[agents.ai-kit-*]`, guardrails `[[hooks.PreToolUse]]`, MCP), validated before writing; guardrails understood by Codex (`hookSpecificOutput` output, commands as lists, paths of an `apply_patch`), to approve in Codex on first launch; `--target all`, automatic detection; `doctor` checks the blocks, the copy of `30_USER.md` and `AGENTS.override.md`; `usage` reads `~/.codex/history.jsonl`; `evals/run.py --cli codex`. Page `docs/cli/codex.md`, Codex column and CLI status table in the matrix.

## 0.16.0
Multi-CLI preparation: installation snapshot test (`tests/snapshot.py`, 7 scenarios, 585 files; any change to an installed file fails until the reference is rewritten on purpose); a repository's protected paths in the neutral folder `.ai-kit/protected-paths`, with the old `.gemini/protected-paths` still read; guardrail scripts moved to `adapters/common/hooks/`.
CLI-neutral documentation: the general pages talk about "the agent" and "the CLI"; CLI-specific content goes to `docs/cli/` (Gemini CLI page, agy page and migration guide moved, CLI matrix that says where each kit concept goes and serves as the specification for plugging in a new CLI); a test rejects a CLI name in the general pages outside tables and links.
Monorepo: the protected paths guardrail walks up from the launch folder to the repository root and applies each file relative to its folder; launched at the root of a repository with zones, the agent asks for the zone and writes the artifacts to `<zone>/docs/sdlc/`; `/test`, `/review` and `/ship` name the other zones touched; dbt variant `state:modified+ --defer` in the verification block; a shared metric has a single definition and an owner; repository skills prefixed by zone; monorepo section in `docs/project-context.md` with a `CODEOWNERS` example; `monorepo-mini` fixture and an eval case launched from a zone (`subdir`).
Customizable reports: a `## Report` section in the repository's `AGENTS.md` or in `30_USER.md` (the repository wins) sets the report format of `/build`, `/test`, `/diagnose` and `/review`; sections added to both templates. Attempt limit: `/build` and `/diagnose` stop after three failed fixes on the same check and report what blocks.
Generic "Verifying your work" block in the `AGENTS.md` template, identical for a Data repository and an application repository: test what changed and what depends on it, whatever the team, through a "stack / Changed / Full" table (dbt with `state:modified+` or changed models followed by `+`, pytest, vitest or jest in changed-files mode, lint, build), full suite if a shared file changes, CI keeps the full suite. `/test`, the verifier agent and initialization follow this rule.
MIT licence for the kit (`LICENSE`), declared in `pyproject.toml` along with that of the core skills. Installation documented through git (`git clone`, update with `git pull` then `update`, repository ZIP for people without git); `pipx` kept for the contributing page.
Stronger friction loop, with no dependency. Each line carries the context (kit version, profile, CLI, operating system), added by the script. `doctor --live` records its failures automatically (category `auth`). The usage review counts, in the logs and without a model, unknown commands typed and repeated requests within one session. The aggregated report groups frictions by category and command and flags groups of two or more. `00_KIT.md` asks the agent to suggest `/friction` on five signals (correction or cancellation, red check after "it's done", abandonment or repeated request, bypassing a skill or a guardrail, disproportionate ceremony), never writing it itself, except with `"frictions": "auto"` in `overrides.json` (`propose` by default, `off` to turn off); `/retro` offers to record what concerns the kit. A fix that responds to frictions says so in the CHANGELOG.

## 0.15.0
Standard Python package: `pyproject.toml` (no dependency, Python 3.9+, built with hatchling), `ai-kit` command installable with `pipx`. The code stays in `installer/` (`python3 -m installer` unchanged) and becomes `ai_kit` in the package, to avoid a conflict with the `installer` PyPI package; the kit content travels under `ai_kit/kit/` and the installer finds it there. Verified: an installation from the package and an installation from the repository produce the same files, except for the guardrail command, which points to the environment's Python. Package test: version aligned with `VERSION`, no dependency, every content folder read by the installer bundled. The archive and the launchers remain the default path.

## 0.14.0
Pivot format for commands: each command is a file `commands/<name>.md` (header name, description, category, stage, skills, artifact, order; body = prompt) from which the Gemini adapter derives the TOML and the agy adapter the command skill; `adapters/gemini/commands/` is removed, `docs/format.md` describes the format, header parsing with no dependency. Proportionate friction loop: `/friction` command (all profiles) that records a local line in `~/.ai-toolkit/frictions.jsonl` through the installed script `~/.ai-toolkit/bin/friction.py`; `usage` counts them by category and `usage --json` exports them. Script `scripts/usage-aggregate.py` that merges shared reports into a Markdown summary (totals, commands, skills, agents, candidates never activated on any workstation, frictions) for the usage review. Agent capability profiles: `capability` (`fast`, `deep`) on the kit agents, optional `models` mapping in `overrides.json` written to the agents' `model:` header; without a mapping, the parent model is inherited.

## 0.13.0
Generic kit: "AI Kit" instead of "AI Kit Data"; the `20_DATA.md` layer becomes `20_TEAM.md` (team practices, `practices/20-team.md`) and an earlier installation is migrated (`update` removes the old layer and its name from `context.fileName`). Third profile `general`: the workflow and the tools (`/guide`, `/intent`, `/spec`, `/build`, `/test`, `/review`, `/ship`, `/diagnose`, `/learn`, `/explain`, `/retro`), without a domain playbook; `--profile` accepts any profile present in `profiles/`, interactive menu with three choices. The commands cite the domain playbooks "if installed". `skills/contrib/` folder for skills proposed by people in the organization (`origin: contrib`, `owner`, always `optional`, rules checked by a test) next to `skills/internal/` maintained by the kit; `docs/extending.md` page on the three ways to add or replace a skill (for yourself, for a repository, for the organization), precedence of the repository skill verified on both CLIs. `docs/getting-started.md` page rewritten for a new user (install, first session, one command per step, what is normal, troubleshooting) and a "Getting started" block at the top of the README. `/explain` read-only without shell. `doctor --live` and the evals runner stop the whole process group on timeout (no more orphan processes); each command says what to do when the skill activation tool is missing.

## 0.12.0
Full consistency review, fixes in order of severity.
Product: the developer profile receives the `sql-review`, `dbt-model-change`, `bigquery-query-review`, `kpi-definition` playbooks and the SQL and dbt review agents that its commands cited; `00_KIT.md` gives the model the mapping table to read the core skills (Skill tool, subagents, `CLAUDE.md`, PR, GitHub, "on command only" flag, bash scripts on Windows), the language rule (answers in the person's language, artifact titles in English), the git rule for artifacts and a practice priority that allows an explicit exception; `extra_commands` and `disabled_commands` in `overrides.json` add or remove a command with its skills, and `/guide` suggests only installed commands; the `core` tier is now accurate (five skills move to `profile`, consistency test added); `/spec` and `/review` say explicitly how they depart from the upstream skills they activate; `/test` without `AGENTS.md` uses the repository's checks; `plan.md` goes into the change folder even without a spec; each command announces its level of ceremony; `intent.md` and `plan.md` are local notes ignored by git, `spec.md` and `REVIEW.md` are versioned (`.gitignore` lines suggested by `init-project-context`), no commit without approval; the three SQL, dbt and BigQuery playbooks get triggers and "Forbidden" sections; `doubter` leaves the analyst profile and enters the agents docs; `setup-workflow` becomes a later step with its prerequisites (`glab` or `gh`); internal names removed, agents page updated, skills reference completed, command lists aligned, agent limits corrected.
Technical: no more `tomllib` (Python 3.11) in the installer or the tests, in-house command file reader, portability CI on 3.9; `dbt-prod-guard` recognizes `--target 'prod'`, `-tprod`, `./dbt`, `dbt.exe` and case, `profiles.yml` limit documented; `protected-paths` respects folder boundaries, ignores case and no longer crashes on another Windows drive; `doctor --live` reads `.env` as dotenv without changing the process environment; the structural folders of `~/.gemini` are never deleted by cleanup; `.env` is removed when it contained only the kit lines; the launchers no longer change folder (relative paths resolved from the user's folder); evals workflow with `--no-live`, minimal permissions and skip on forks; `usage` no longer counts command skills as unused; archive without `.claude/`; `--no-live` documented.

## 0.11.0
Generic repository, with no organization, project, region, headcount or schedule named. Authentication and model left to each organization: no more `model.name` forced by default; `overrides.json` accepts `model` (model name), `code_assist` (Google Cloud project for a Code Assist Standard or Enterprise licence, `selectedType` set to `oauth-personal`) in addition to `vertex`; kit lines in `~/.gemini/.env` marked `# ai-kit :` and removed when the key disappears. `doctor --live` recognizes "This account requires setting the GOOGLE_CLOUD_PROJECT". agy permissions stay with each person: the kit never touches `~/.gemini/antigravity-cli/settings.json` (test added). Pruning becomes the usage review, `docs/usage-review.md`: why, what it measures, what it never does. `/test` prompt: read `AGENTS.md` with the read tool before any suggestion (observed variance documented in `docs/evals.md`). Roadmap and pilot rewritten as procedures without people or dates.

## 0.10.0
Antigravity CLI adapter: plugin `~/.gemini/config/plugins/ai-kit/` (rules including the four layers by path, agents, hooks, MCP), command skills generated for verbs without a skill of the same name, `--target auto|gemini|both` option, plugin validation in `doctor`, bilingual guardrail scripts (Gemini and agy payloads), usage review extended to agy's `history.jsonl`, evals runner with `--cli agy`. Verified on agy 1.4.7: rules, agents and commands visible; the four eval cases pass on agy with read-only rules in its permissions. `scripts/package.sh` script for the distribution archive, `docs/pilot.md` and `docs/guide-bascule.md`.

## 0.9.0
Zero support at installation: `doctor --live` makes a real call to the model and diagnoses known failures with their fix (AI Studio credits, keys forbidden by the organization, Vertex API not enabled, model looping, missing Vertex project, missing authentication, 401/403/429); `setup` and `update` run it at the end (`--no-live` to skip). Model set by default (`model.name: gemini-2.5-flash`) when none is set. `overrides.json` can declare `vertex`: the kit then sets `selectedType` and writes the variables to `~/.gemini/.env`. Analyst profile reduced to seven commands (`/guide`, `/intent`, `/build`, `/test`, `/ship`, `/diagnose`, `/learn`) through a `commands` list in the profile. `docs/troubleshooting.md` page and support rule.

## 0.8.0
`usage` action: local usage report from Gemini session logs (typed commands, activated skills, called agents, never used), data threshold before recommendation, candidates for removal from the core computed without dependencies. Usage review procedure (then called pruning) in `docs/usage-review.md`. `doctor` reports kit skills hidden by a copy in `~/.agents/skills`. The evals runner distinguishes API errors from behavior failures.

## 0.7.0
Four Data playbooks: `kpi-definition`, `incremental-replay`, `bigquery-cost-review`, `perimeter-brief`. "Rationalizations heard and responses" tables in all playbooks. `ai-kit-doubter` agent (read-only adversarial review) called by `/review full`. The `/intent`, `/build` and `/diagnose` commands chain the playbooks according to the target. `evals/` suite replayable with `gemini -p` in read-only mode, four cases, minimal dbt fixture, GitHub Actions workflow provided.

## 0.6.0
Gemini guardrails shipped disabled: `dbt-prod-guard` (blocks a dbt command on a production target unless `AI_KIT_ALLOW_PROD=1`) and `protected-paths` (blocks writes under the patterns of `<repo>/.gemini/protected-paths`). Enabled in `overrides.json`, scripts managed in `~/.gemini/hooks/ai-kit/`, named groups in `settings.json`, personal hooks kept, `doctor` lists them. `ai-kit-verifier` agent for both profiles, with shell, called at the end of `/build`. Agent definitions can specify their tools.

## 0.5.0
Gemini commands aligned with the six SDLC steps: `/intent`, `/spec`, `/build`, `/test`, `/review`, `/ship`, `/diagnose`, plus `/design`, `/map`, `/triage` for developers, and the tools `/guide`, `/learn`, `/explain`, `/retro`, `/ask`, `/handoff`, `/research`, `/wizard`, `/audit`. Installed in `~/.gemini/commands/` as managed files, only when their skills are. Catalog: `category` (workflow, tool, domain, reference, setup) and `tier` (core, profile, optional). Internal `guide` router. Templates `intent.md`, `spec.md`, `plan.md`, `REVIEW.md` and a restructured `AGENTS.md`, shipped with `init-project-context`. `00_KIT.md` lists the commands and the playbooks instead of the skills. `doctor` checks command/skills consistency and shows the weight of the injected descriptions. New pages `docs/tools.md` and `docs/skills-reference.md`.

## 0.4.0
Full flow of the upstream repository taken as is (35 skills in the catalog): framing (grill-me, grill-with-docs, to-questionnaire), specification (to-spec, to-tickets, wayfinder), implementation (implement, implement-spec), review (code-review), triage, code health (improve-codebase-architecture), session (handoff, retro, wait-what, zoom-out, teach), tooling (wizard, setup-workflow) and guide (workflow-guide). Two skills renamed so they carry no proper name: `setup-workflow` and `workflow-guide`, cross-references fixed, `/pr` becomes `/mr`. Deprecated or in-progress upstream versions (review, diagnose, design-an-interface, to-issues, to-prd, chief-of-staff, writing-*) are not taken, nor the skills specific to TypeScript or Claude Code. New steps in `00_KIT.md`.

## 0.3.0
Project layer: `init-project-context` skill that sets up, with confirmation, a short `AGENTS.md`, a `GLOSSARY.md` prefilled with Data vocabulary, and prepares `docs/adr`. The kit itself still does not touch repositories. Skill dependencies (`requires`) used for the first time. Empty folders left by a removed skill are cleaned up. Real installation validated on macOS with Gemini CLI 0.65.

## 0.2.0
Core workflow skills taken as is from an upstream repository under the MIT licence (text in `skills/LICENSE-UPSTREAM-MIT`): grilling, codebase-design, prototype, domain-modeling, tdd, diagnosing-bugs, writing-for-agents, research, mr (adaptation of `pr` to merge requests). Catalog: `requires`, `replaced_by`, `needs_agents`, `stage`. `clarify-request`, `debug-systematically` and `verify-change` are replaced and removed automatically; an override that still names them is redirected. `00_KIT.md` lists the workflow steps and the installed skills. The domain skills build on the core. Doctor lists degraded skills when subagents are disabled.

## 0.1.0
Layered global context: `00_KIT.md`, one layer per practice (`10_COMPANY.md`, `20_DATA.md`) and `30_USER.md` created once and never rewritten. The kit block in `GEMINI.md` and `preferences.md` are migrated automatically if they are intact. `context.fileName` enforces the kit layers, `GEMINI.md` and `AGENTS.md`. Declarative identity (active Gemini account, git, OS session) confirmed at setup, `--user` option, optional profile directory, domain check in doctor. State version 2 without block fingerprint. Gemini CLI 0.65.0 behavior verified by reading the code.

## 0.0.4
context.fileName merge: presence of GEMINI.md, personal names kept, deduplication, type validation and tests.

## 0.0.3
Four native read-only Gemini agents, selection by profile and overrides, migration from existing installations, conflict and generation tests.

## 0.0.2
Native portability tests and a Mac/Windows/Linux GitHub Actions workflow. Launcher encoding compatible with Windows PowerShell 5.1. Linux results documented, native Mac/Windows tests pending.

## 0.0.1
First version: two profiles, internal skills, global Gemini installation, local preferences, configurable MCP servers, backups and diagnostics.
