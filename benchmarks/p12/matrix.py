"""Paired Windows CLI/phase measurements against CPython and PUC-Lua 5.4."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import subprocess
import sys

from benchmarks.n7.run import SAMPLES, TIMEOUT, WARMUPS, digest, environment, machine, run_child, save, stat
from benchmarks.p12.run import BASE, SMALL, expected, source

SIZES = {
    'X00': (None,), 'X01': (1000, 10000), 'X02': (100, 1000, 10000),
    'X03': (100, 1000, 10000), 'X04': (100, 1000, 10000),
    'X05': (100, 1000), 'X06': (512, 8192),
}
PREFLIGHT = {**SMALL, 'X04': (1, 5), 'X05': (0, 1, 19), 'X06': (0, 1, 5)}
CAPACITY = (('X01', 100000), ('X05', 10000))
SUFFIXES = {'zzy': 'zzy', 'python': 'py', 'lua': 'lua'}
MODES = ('zzy', 'python', 'lua', 'zzy-stage', 'python-stage')
METRICS = ('wall_ns', 'cpu_ns', 'cpu_user_ns', 'cpu_kernel_ns', 'peak_working_set_bytes',
           'peak_private_bytes')


def fixture(case, size, language):
    if case <= 'X03' and language != 'lua':
        return source(case, size, language)
    text = (BASE/f'{case}.{SUFFIXES[language]}').read_text(encoding='utf-8')
    if case == 'X04':
        words = ' '.join(f'w{(i*5+3)%8}' for i in range(size))
        text = text.replace('__WORDS__', words)
    elif size is not None and case != 'X06':
        marker = '(zno) n := 10;' if language == 'zzy' else 'n = 10'
        if text.count(marker) != 1:
            raise ValueError(f'{case}/{language}: size marker')
        text = text.replace(marker, marker.replace('10', str(size)))
    return text.encode('utf-8')


def oracle(case, size):
    if case <= 'X03':
        return expected(case, size)
    if case == 'X04':
        whole, remainder = divmod(size, 8)
        return ','.join(str(whole + bool((5*(word-3))%8 < remainder)) for word in range(8))
    if case == 'X05':
        return ','.join(str(i) for key in range(13) for i in range(size) if i*17%13 == key)
    whole, remainder = divmod(size, 10)
    return f'{size},{whole*45 + remainder*(remainder-1)//2}'


def collect(python, lua, candidate, work, case, size, mode):
    language = mode.removesuffix('-stage')
    path = work/f'input.{SUFFIXES[language]}'
    if mode.endswith('-stage'):
        cmd = [python, '-X', 'utf8', '-B', '-m', 'benchmarks.p12.stage_worker',
               language, case, str(size) if size is not None else 'none', str(path)]
    elif language == 'zzy':
        cmd = [python, '-X', 'utf8', '-B', '-m', 'zzy', 'run', str(path)]
    elif language == 'python':
        cmd = [python, '-X', 'utf8', '-B', str(path)]
    else:
        cmd = [lua, '-E', str(path)]
    row = run_child(cmd, work, environment(candidate))
    stdout = row.pop('stdout')
    answer = oracle(case, size)
    result_digest = sha256(answer.encode()).hexdigest()
    row['expected_sha256'] = result_digest
    row['stdout_sha256'] = sha256(stdout.encode()).hexdigest()
    problem = ('timeout' if row['timeout'] else 'wall-budget' if row['wall_ns'] > TIMEOUT*10**9
               else 'process' if row['exit'] or row['stderr'] or 'metric_error' in row else '')
    if not problem and mode.endswith('-stage'):
        payload = json.loads(stdout)
        if (payload.get('status') != 'ok' or payload.get('value_sha256') != result_digest
                or not payload['timings']['execute_ns'] > 0):
            problem = 'wrong-stage-result'
        else:
            row['stages'] = payload['timings']
    elif not problem and stdout != answer+'\n':
        problem = 'wrong-result'
    if problem:
        row['stdout'] = stdout
    row.update(case=case, size=size, mode=mode, status=problem or 'ok')
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--candidate', type=Path, required=True)
    parser.add_argument('--lua', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--seed', type=int, required=True)
    parser.add_argument('--verify-only', action='store_true')
    args = parser.parse_args()
    candidate, lua, out = (p.resolve() for p in (args.candidate, args.lua, args.out))
    python = str(Path(sys._base_executable).resolve())
    commit = subprocess.check_output(['git', '-C', str(candidate), 'rev-parse', 'HEAD'],
                                     text=True).strip()
    dirty = subprocess.check_output(['git', '-C', str(candidate), 'status', '--porcelain']).strip()
    if dirty:
        raise RuntimeError('candidate must be a clean checkout')
    probe = run_child([str(lua), '-E', '-e',
                       'assert(jit==nil); print(_VERSION); print(math.maxinteger); '
                       'print(math.type(100000*100000)); print(math.type(100000*99999*199999//6))'],
                      candidate, environment(candidate))
    lua_version = run_child([str(lua), '-E', '-v'], candidate, environment(candidate))
    if (probe['exit'] or probe['stdout'] != 'Lua 5.4\n9223372036854775807\ninteger\ninteger\n'
            or lua_version['exit'] or not lua_version['stdout'].startswith('Lua 5.4.')):
        raise RuntimeError(f'unsupported Lua: {probe}, {lua_version}')
    zzy_info = run_child([python, '-X', 'utf8', '-B', '-m', 'zzy', 'info'],
                         candidate, environment(candidate))
    if zzy_info['exit'] or zzy_info['stderr']:
        raise RuntimeError(f'candidate info failed: {zzy_info}')
    out.mkdir(parents=True)
    lua_sha, python_sha = digest(lua), digest(python)
    save(out/'environment.json', dict(commit=commit, machine=machine(), python=python,
         python_version=sys.version, python_sha256=python_sha, lua=str(lua), lua_sha256=lua_sha,
         lua_version=lua_version['stdout'].strip(), lua_probe=probe, seed=args.seed,
         candidate_info=json.loads(zzy_info['stdout']),
         seed_files={p.name: digest(p) for p in sorted(BASE.glob('X0*.*'))},
         driver_sha256=digest(Path(__file__))))
    save(out/'manifest.json', dict(sizes=SIZES, preflight=PREFLIGHT, capacity=CAPACITY,
         modes=MODES, warmups=WARMUPS, samples=SAMPLES, timeout_seconds=TIMEOUT,
         cli_scope='fresh process, stdout and exit included; uncontrolled OS page cache',
         stage_scope='prepared function call only, one observation per process; X00–X03'))
    jobs = {}
    sizes = [(case, n) for case, ns in SIZES.items() for n in ns]
    preflight = [(case, n) for case, ns in PREFLIGHT.items() for n in ns]
    for case, size in dict.fromkeys(sizes + preflight + list(CAPACITY)):
        work = out/'inputs'/f'{case}-{size}'
        work.mkdir(parents=True)
        jobs[case, size] = work
        for language, suffix in SUFFIXES.items():
            (work/f'input.{suffix}').write_bytes(fixture(case, size, language))
        if case == 'X06':
            (work/'records.txt').write_bytes(b''.join(
                f'{i%10:02d},{"x"*124}\n'.encode('ascii') for i in range(size)))
        (work/'expected.txt').write_text(oracle(case, size)+'\n', encoding='utf-8')

    pairs = [(case, size, mode) for case, size in sizes for mode in MODES
             if case <= 'X03' or not mode.endswith('-stage')]
    rng = Random(args.seed)
    rows = []
    with (out/'raw.jsonl').open('x', encoding='utf-8') as log:
        def measure(case, size, mode, phase, index):
            row = collect(python, str(lua), candidate, jobs[case, size], case, size, mode)
            row.update(phase=phase, index=index, order=len(rows))
            rows.append(row)
            log.write(json.dumps(row, ensure_ascii=False)+'\n')
            log.flush()

        for case, size in preflight:
            for mode in SUFFIXES:
                measure(case, size, mode, 'small', 0)
        for case, size, mode in pairs:
            measure(case, size, mode, 'preflight', 0)
        if args.verify_only and all(r['status'] == 'ok' for r in rows):
            for case, size in CAPACITY:
                for mode in SUFFIXES:
                    measure(case, size, mode, 'capacity', 0)
        elif not args.verify_only and all(r['status'] == 'ok' for r in rows):
            for phase, count in (('warmup', WARMUPS), ('sample', SAMPLES)):
                for index in range(count):
                    rng.shuffle(pairs)
                    for case, size, mode in pairs:
                        measure(case, size, mode, phase, index)
                    print(f'{phase} {index+1}/{count}: {len(pairs)} paired runs', flush=True)
    summary = []
    for case, size, mode in pairs:
        good = [r for r in rows if r['phase'] == 'sample' and r['status'] == 'ok'
                and (r['case'], r['size'], r['mode']) == (case, size, mode)]
        if len(good) >= 2:
            metrics = {k: stat([r[k] for r in good]) for k in METRICS}
            for key in good[0].get('stages', {}):
                metrics[key] = stat([r['stages'][key] for r in good])
            summary.append(dict(case=case, size=size, mode=mode, count=len(good), metrics=metrics))
    failures = [r for r in rows if r['status'] != 'ok' and r['phase'] != 'capacity']
    capacity = [r for r in rows if r['phase'] == 'capacity']
    save(out/'summary.json', dict(rows=len(rows), failures=failures, capacity=capacity, groups=summary))
    print(f'{out.name}: {len(rows)} runs, {len(failures)} failures', flush=True)
    if digest(lua) != lua_sha or digest(python) != python_sha:
        raise RuntimeError('runtime changed')
    if failures or (not args.verify_only and (len(summary) != len(pairs)
                                             or any(g['count'] != SAMPLES for g in summary))):
        raise SystemExit(1)


if __name__ == '__main__':
    main()
