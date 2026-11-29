"""Compares two eval reports of the same cases: one with the kit, one without it (run.py --baseline).

Usage: python3 evals/compare.py with-kit.json without-kit.json [--allow-unpinned]
No model call: it reads the two JSON files. Both runs must use the same CLI, CLI version, model, approval mode and timeout,
on the same cases and fixtures (their digests), or the comparison says nothing: it is refused and each difference is named.
A model left to the CLI's default is not known to be the same on both sides, and a report written before the digests
existed proves nothing about its cases: both are refused unless --allow-unpinned, which prints a warning with the result.
Exit code 2 if the reports cannot be compared.
"""
import json
import sys
from pathlib import Path


def load(path):
    report = json.loads(Path(path).read_text(encoding='utf-8'))
    return report.get('meta', {}), {r['name']: r['status'] for r in report.get('results', [])}, {r['name']: r for r in report.get('results', [])}


def pinned(meta):
    return bool(meta.get('model_pinned', meta.get('model') not in (None, 'CLI default')))


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    allow_unpinned = '--allow-unpinned' in argv
    argv = [a for a in argv if a != '--allow-unpinned']
    if len(argv) != 2:
        print(__doc__.strip().splitlines()[2], file=sys.stderr)
        return 2
    (with_meta, with_kit, with_results), (base_meta, without, base_results) = load(argv[0]), load(argv[1])
    problems, unpinned = [], []
    if with_meta.get('baseline') or not base_meta.get('baseline'):
        problems.append('the first report must be a run with the kit, the second a run with --baseline')
    for key in ('cli', 'model', 'cli_version', 'approval_mode', 'timeout'):
        if with_meta.get(key) != base_meta.get(key):
            problems.append(key + ' differs: ' + str(with_meta.get(key)) + ' / ' + str(base_meta.get(key)))
    if not (pinned(with_meta) and pinned(base_meta)):
        unpinned.append('the model was left to the CLI default: the two runs are not known to use the same model')
    undated = False
    for name in sorted(n for n in with_results if n in base_results):
        for key in ('case_sha256', 'fixture_sha256'):
            if key not in with_results[name] or key not in base_results[name]:
                undated = True
            elif with_results[name][key] != base_results[name][key]:
                problems.append(name + ': ' + ('the case' if key == 'case_sha256' else 'its fixture') + ' differs between the two runs')
    if undated:
        unpinned.append('a report holds no digest of its cases and fixtures: they are not known to be the same')
    if not allow_unpinned:
        problems += [u + ' (--allow-unpinned to compare anyway)' for u in unpinned]
    if problems:
        print('Not comparable: ' + '; '.join(problems) + '.', file=sys.stderr)
        return 2
    names = sorted(n for n in with_kit if n in without and 'ERROR' not in (with_kit[n], without[n]) and 'SKIP' not in (with_kit[n], without[n]))
    only_kit = [n for n in names if with_kit[n] == 'OK' and without[n] != 'OK']
    only_base = [n for n in names if with_kit[n] != 'OK' and without[n] == 'OK']
    both = sum(1 for n in names if with_kit[n] == without[n] == 'OK')
    print('| Case | With the kit | Without |')
    print('| --- | --- | --- |')
    for n in names:
        print('| ' + n + ' | ' + with_kit[n] + ' | ' + without[n] + ' |')
    print()
    print(str(len(names)) + ' cases compared (' + str(with_meta.get('cli')) + ', model ' + str(with_meta.get('model')) + ')'
          + ('; simulated, not a measure' if with_meta.get('simulated') or base_meta.get('simulated') else '') + ':')
    print('- passed only with the kit: ' + str(len(only_kit)) + (' (' + ', '.join(only_kit) + ')' if only_kit else ''))
    print('- passed only without it: ' + str(len(only_base)) + (' (' + ', '.join(only_base) + ')' if only_base else ''))
    print('- passed with both: ' + str(both))
    left = len([n for n in with_kit if n not in names])
    if left:
        print(str(left) + ' case(s) left out: an infrastructure error or a skip in one of the runs.')
    for warning in unpinned:
        print('Warning: ' + warning + '.')
    print('One run of each varies with the model: repeat both before concluding.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
