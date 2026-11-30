"""Measure the shipped native run modes and stage probe on additional workloads."""
import argparse
import json
from pathlib import Path
from random import Random

from benchmarks.int_vm.workloads import EXPANDED
from benchmarks.n7.run import SAMPLES, TIMEOUT, WARMUPS, digest, environment, machine, run_child, save, stat, verify

CASES = {
    'nested': ('''
(addnew) work(n) {
    (zyes) total := 0;
    (zyes) i := 0;
    (while) i < n {
        (zyes) j := 0;
        (while) j < 80 { total <- total + i*j%97; j <- j+1; }
        i <- i+1;
    }
    (return) total;
}
io.print(work(100));
''', '''
def work(n):
    total = i = 0
    while i < n:
        j = 0
        while j < 80:
            total += i*j%97
            j += 1
        i += 1
    return total

print(work(100))
''', '374297\n', 1, 0),
    'branch': ('''
(addnew) work(n) {
    (zyes) i := 0;
    (zyes) total := 0;
    (while) i < n {
        (zif?:) i%3 == 0 { total <- total+i%97; }
        (zzyf:) { total <- total-i%43; }
        i <- i+1;
    }
    (return) total;
}
io.print(work(10000));
''', '''
def work(n):
    total = i = 0
    while i < n:
        if i%3 == 0:
            total += i%97
        else:
            total -= i%43
        i += 1
    return total

print(work(10000))
''', '20077\n', 1, 0),
    'gcd': ('''
(addnew) gcd(a,b) {
    (while) 0 < b {
        (zno) next := a%b;
        a <- b;
        b <- next;
    }
    (return) a;
}
(addnew) work(n) {
    (zyes) i := 0;
    (zyes) total := 0;
    (while) i < n { total <- total + gcd(2*i+13,3*i+17); i <- i+1; }
    (return) total;
}
io.print(work(1500));
''', '''
def gcd(a, b):
    while 0 < b:
        a, b = b, a % b
    return a

def work(n):
    total = i = 0
    while i < n:
        total += gcd(2*i+13, 3*i+17)
        i += 1
    return total

print(work(1500))
''', '2700\n', 1, 0),
    'array': ('''
(addnew) work(n) {
    (zno) items := [];
    (zyes) i := 0;
    (zyes) total := 0;
    (while) i < n { array.push(items,i*i); i <- i+1; }
    (for) x (in) items { total <- total+x; }
    (return) total;
}
io.print(work(1500));
''', '''
def work(n):
    items = []
    i = total = 0
    while i < n:
        items.append(i*i)
        i += 1
    for x in items:
        total += x
    return total

print(work(1500))
''', '1123875250\n', 0, 0),
    'bigint': ('''
(addnew) work(start,n) {
    (zyes) total := start;
    (zyes) i := 0;
    (while) i < n { total <- total+1; i <- i+1; }
    (return) total;
}
io.print(work(1180591620717411303424,1200));
''', '''
def work(start, n):
    total, i = start, 0
    while i < n:
        total += 1
        i += 1
    return total

print(work(1180591620717411303424,1200))
''', '1180591620717411304624\n', 0, 0),
}
VARIANTS = ('cli-ast', 'cli-auto', 'probe-ast', 'probe-auto', 'python')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('frozen', type=Path)
    parser.add_argument('cli', type=Path)
    parser.add_argument('probe', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--seed', type=int, required=True)
    parser.add_argument('--verify-only', action='store_true')
    parser.add_argument('--suite', choices=('original', 'expanded'), default='original')
    args = parser.parse_args()
    frozen, cli, probe, output = (path.resolve() for path in
                                 (args.frozen, args.cli, args.probe, args.output))
    manifest = verify(frozen)
    env = environment(frozen)
    limits = frozen/'limits.json'
    sha = {str(exe): digest(exe) for exe in (cli, probe)}
    cases = EXPANDED if args.suite == 'expanded' else CASES
    variants = VARIANTS + ('python-cli',) if args.suite == 'expanded' else VARIANTS
    output.mkdir(parents=True)
    inputs = output/'inputs'
    inputs.mkdir()
    for name, (zzy, python, _, _, _) in cases.items():
        (inputs/f'{name}.zzy').write_text(zzy, encoding='utf-8')
        (inputs/f'{name}.py').write_text(python, encoding='utf-8')
    save(output/'environment.json', dict(machine=machine(), seed=args.seed, executables=sha,
         frozen_manifest_sha256=digest(frozen/'manifest.json'), python=manifest['version'],
         suite=args.suite, timeout_seconds=TIMEOUT,
         warmups=0 if args.verify_only else WARMUPS, samples=1 if args.verify_only else SAMPLES,
         input_sha256={source.name: digest(source) for source in sorted(inputs.iterdir())},
         driver_sha256=digest(Path(__file__))))

    def command(variant, name):
        source = inputs/f'{name}.zzy'
        if variant.startswith('cli-'):
            return [cli, 'run', source, '--limits', limits, '--engine', variant[4:]]
        if variant.startswith('probe-'):
            return [probe, variant[6:], source, limits]
        if variant == 'python-cli':
            return [manifest['python'], '-X', 'utf8', '-B', inputs/f'{name}.py']
        return [manifest['python'], '-X', 'utf8', '-B', 'worker.py', 'direct',
                inputs/f'{name}.py', limits]

    groups = {(name, variant): [] for name in cases for variant in variants}
    rng = Random(args.seed)
    failures = 0
    with (output/'raw.jsonl').open('x', encoding='utf-8') as raw:
        for sample in range(1 if args.verify_only else WARMUPS+SAMPLES):
            order = list(groups)
            rng.shuffle(order)
            for name, variant in order:
                argv = list(map(str, command(variant, name)))
                row = run_child(argv, frozen, env)
                answer, calls, retries = cases[name][2:]
                payload = {}
                try:
                    passed = (row['exit'] == 0 and not row['timeout'] and not row['stderr']
                              and 'metric_error' not in row)
                    if variant.startswith('cli-') or variant == 'python-cli':
                        passed = passed and row['stdout'] == answer
                    elif passed:
                        payload = json.loads(row['stdout'])
                        passed = (payload['stdout'] == answer and not payload['stderr']
                                  and payload['execute_ns'] >= 0)
                        if variant == 'probe-auto':
                            passed = (passed and payload['vm_calls'] == calls
                                      and payload['vm_retries'] == retries)
                        elif variant == 'probe-ast':
                            passed = passed and payload['vm_calls'] == 0
                except (KeyError, TypeError, ValueError):
                    passed = False
                warmup = not args.verify_only and sample < WARMUPS
                row.update(case=name, variant=variant, sample=sample, warmup=warmup,
                           expected=answer, passed=passed, stages=payload, argv=argv)
                raw.write(json.dumps(row, ensure_ascii=False)+'\n')
                if not passed:
                    failures += 1
                    raw.flush()
                elif not warmup:
                    groups[name, variant].append(row)
    count = 1 if args.verify_only else SAMPLES
    if failures or any(len(rows) != count for rows in groups.values()):
        raise RuntimeError(f'{failures} failures or incomplete collection, see raw.jsonl')
    verify(frozen)
    if any(digest(Path(exe)) != expected for exe, expected in sha.items()):
        raise RuntimeError('executable changed during measurement')
    if args.verify_only:
        print(f'{output.name}: {len(groups)} preflight checks passed', flush=True)
        return
    summary = []
    for (name, variant), rows in groups.items():
        metrics = {key: stat([row[key] for row in rows]) for key in
                   ('wall_ns', 'cpu_ns', 'peak_working_set_bytes', 'peak_private_bytes')}
        for key in ('prepare_ns', 'lower_ns', 'execute_ns'):
            if key in rows[0]['stages']:
                metrics[key] = stat([row['stages'][key] for row in rows])
        summary.append(dict(case=name, variant=variant, metrics=metrics))
    save(output/'summary.json', summary)
    print(f'{output.name}: {len(groups)*count} formal samples, '
          f'{len(groups)*WARMUPS} warmups, 0 failures', flush=True)


if __name__ == '__main__':
    main()
