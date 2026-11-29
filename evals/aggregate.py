"""Summarises one campaign report (run.py --config ... --repeat N): rates per configuration and per task.

Usage: python3 evals/aggregate.py campaign.json [--json summary.json]
No model call: it reads the JSON file. A unit is one (configuration, case, repetition).
Per configuration: units passed, failed, in error, skipped; the pass rate with its 95 % Wilson interval, errors left out
and errors counted as failures; the median and the total of tokens, and tokens per success (failed units are in the
bill). A figure that cannot be known is said unavailable: one unit without a token figure makes the total unknown,
never a partial sum. A configuration with more than 10 % of its units in error is not judged.
Exit code 2 if the report cannot be read or holds no result.
"""
import json
import statistics
import sys
from pathlib import Path

ERROR_LIMIT = 0.10
Z = 1.959963984540054  # 95 %


def wilson(successes, total):
    """The 95 % Wilson score interval of a proportion, or None without any unit."""
    if not total:
        return None
    rate = successes / total
    centre = (rate + Z * Z / (2 * total)) / (1 + Z * Z / total)
    half = Z * ((rate * (1 - rate) / total + Z * Z / (4 * total * total)) ** 0.5) / (1 + Z * Z / total)
    return (0.0 if successes == 0 else max(0.0, centre - half)), (1.0 if successes == total else min(1.0, centre + half))


def summarize(report):
    """The summary as a dictionary: meta, configs (in the order of the report), tasks, unstable. No answer text in it."""
    configs, tasks = {}, {}
    for result in report.get('results', []):
        label = result.get('config') or '-'
        configs.setdefault(label, []).append(result)
        if result['status'] in ('OK', 'FAIL'):
            passed = tasks.setdefault(result['name'], {}).setdefault(label, [0, 0])
            passed[0] += result['status'] == 'OK'
            passed[1] += 1
    summary = {'meta': {key: report.get('meta', {}).get(key) for key in ('cli', 'cli_version', 'model', 'model_pinned', 'seed', 'repeat', 'corpus', 'simulated', 'kit', 'runner_commit')},
               'configs': {}, 'tasks': tasks,
               'unstable': [[label, name] for name, by_config in tasks.items() for label, (ok, ran) in by_config.items() if 0 < ok < ran]}
    for label, results in configs.items():
        count = {status: sum(1 for r in results if r['status'] == status) for status in ('OK', 'FAIL', 'ERROR', 'SKIP')}
        ran = [r for r in results if r['status'] != 'SKIP']
        behaviour = count['OK'] + count['FAIL']
        tokens = [r.get('tokens') for r in ran]
        known = bool(tokens) and None not in tokens
        durations = [r['duration_s'] for r in ran if r.get('duration_s') is not None]
        error_rate = count['ERROR'] / len(ran) if ran else None
        summary['configs'][label] = {
            'ok': count['OK'], 'fail': count['FAIL'], 'error': count['ERROR'], 'skip': count['SKIP'],
            'rate': count['OK'] / behaviour if behaviour else None, 'interval': wilson(count['OK'], behaviour),
            'strict_rate': count['OK'] / len(ran) if ran else None, 'strict_interval': wilson(count['OK'], len(ran)),
            'error_rate': error_rate, 'judged': error_rate is not None and error_rate <= ERROR_LIMIT,
            'median_tokens': statistics.median(tokens) if known else None, 'total_tokens': sum(tokens) if known else None,
            'tokens_per_success': sum(tokens) / count['OK'] if known and count['OK'] else None,
            'units_without_tokens': sum(1 for t in tokens if t is None),
            'median_duration_s': statistics.median(durations) if durations else None}
    return summary


def percent(rate):
    return 'unavailable' if rate is None else str(round(rate * 100)) + ' %'


def figure(value):
    return 'unavailable' if value is None else str(int(value) if float(value).is_integer() else round(value, 1))


def page(summary):
    meta, lines = summary['meta'], []
    lines.append(str(meta.get('cli')) + ' ' + str(meta.get('cli_version')) + ' | model ' + str(meta.get('model')) + ' | seed ' + str(meta.get('seed'))
                 + ' | ' + str(meta.get('repeat')) + ' run(s) per case and configuration' + ('; simulated, not a measure' if meta.get('simulated') else ''))
    lines += ['', '| Configuration | Passed | Failed | Errors | Skipped | Pass rate (95 %) | Errors as failures (95 %) | Median tokens | Tokens per success | Median duration |',
              '| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |']
    for label, c in summary['configs'].items():
        def rate(value, interval):
            return percent(value) + ('' if interval is None else ' (' + percent(interval[0]) + ' to ' + percent(interval[1]) + ')')
        lines.append('| ' + ' | '.join([label, str(c['ok']), str(c['fail']), str(c['error']), str(c['skip']), rate(c['rate'], c['interval']),
                                        rate(c['strict_rate'], c['strict_interval']), figure(c['median_tokens']), figure(c['tokens_per_success']),
                                        figure(c['median_duration_s']) + ('' if c['median_duration_s'] is None else ' s')]) + ' |')
    for label, c in summary['configs'].items():
        if not c['judged']:
            lines.append('- ' + label + ': not judged, ' + percent(c['error_rate']) + ' of its units ended with an infrastructure error (limit ' + percent(ERROR_LIMIT) + ').')
        if c['units_without_tokens']:
            lines.append('- ' + label + ': tokens unavailable, ' + str(c['units_without_tokens']) + ' unit(s) without a figure.')
    labels = list(summary['configs'])
    lines += ['', '| Case | ' + ' | '.join(labels) + ' |', '| --- |' + ' --- |' * len(labels)]
    for name in sorted(summary['tasks']):
        lines.append('| ' + name + ' | ' + ' | '.join('/'.join(map(str, summary['tasks'][name][label])) if label in summary['tasks'][name] else '-' for label in labels) + ' |')
    if summary['unstable']:
        lines += ['', 'Unstable (neither always passed nor always failed): ' + ', '.join(name + ' in ' + label for label, name in summary['unstable']) + '.']
    if not meta.get('model_pinned'):
        lines += ['', 'Warning: the model was left to the CLI default: this report does not say which model answered.']
    return '\n'.join(lines)


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    target = None
    if '--json' in argv:
        at = argv.index('--json')
        target = argv[at + 1] if at + 1 < len(argv) else None
        del argv[at:at + 2]
        if target is None:
            argv = []
    if len(argv) != 1:
        print(__doc__.strip().splitlines()[2], file=sys.stderr)
        return 2
    try:
        report = json.loads(Path(argv[0]).read_text(encoding='utf-8'))
    except (OSError, ValueError) as exc:
        print('Cannot read ' + argv[0] + ': ' + str(exc), file=sys.stderr)
        return 2
    if not isinstance(report, dict) or not report.get('results'):
        print('No result in ' + argv[0] + '.', file=sys.stderr)
        return 2
    summary = summarize(report)
    print(page(summary))
    if target:
        Path(target).write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding='utf-8')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
