"""Drive and check campus sessions through real CLI pipes."""
import argparse
import json
from pathlib import Path
from queue import Empty, Queue
from random import Random
import re
import subprocess
import sys
from threading import Thread
from time import monotonic, perf_counter_ns

from benchmarks.n7.run import digest, environment, machine, save, stat
from benchmarks.n7.windows_metrics import counters

MAIN_PROMPT = '14批量完成 0退出> '
OPEN_PROMPT = '1新建 2打开 0退出> '
DEADLINE = 120


def fixture(n):
    return dict(schema_version=1, next_id=n+1, tasks=[
        dict(id=i, title=f'任务{i:05d}', category='课程' if i % 2 else '生活',
             priority=(i-1)%3+1, done=i%5 == 0)
        for i in range(1, n+1)])


def validate_output(actual, expected, subject):
    if actual != expected:
        raise ValueError(f'{subject} differs from independent expectation')


def check_stats(output, tasks):
    counts = [sum(task['priority'] == level for task in tasks) for level in (1, 2, 3)]
    categories = {category: sum(task['category'] == category for task in tasks)
                  for category in {task['category'] for task in tasks}}
    complete = sum(task['done'] for task in tasks)
    match = re.findall(r'\{"total":.*\}', output)
    validate_output(len(match), 1, 'statistics record count')
    validate_output(json.loads(match[0]), dict(total=len(tasks), done=complete,
                    pending=len(tasks)-complete, priority=counts, categories=categories),
                    'statistics')


class Console:
    def __init__(self, candidate, work):
        app = candidate/'apps/zzy-campus'
        self.argv = [sys._base_executable, '-X', 'utf8', '-B', '-m', 'zzy',
                     '--limits', str(app/'limits.json'), 'run', str(app/'main.zzy')]
        self.messages = Queue()
        self.stdout = bytearray()
        self.stderr = bytearray()
        self.cursor = 0
        self.phases = {}
        self.started = perf_counter_ns()
        self.deadline = monotonic()+DEADLINE
        self.proc = subprocess.Popen(self.argv, cwd=work, env=environment(candidate),
                                     stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                     stderr=subprocess.PIPE)
        self.reader = Thread(target=self._read, daemon=True)
        self.errors = Thread(target=self._read_errors, daemon=True)
        self.reader.start()
        self.errors.start()

    def _read(self):
        while data := self.proc.stdout.read1(8192):
            self.messages.put(data)
        self.messages.put(None)

    def _read_errors(self):
        self.stderr.extend(self.proc.stderr.read())

    def expect(self, prompt):
        marker = prompt.encode()
        while (offset := self.stdout.find(marker, self.cursor)) == -1:
            try:
                data = self.messages.get(timeout=max(0.001, self.deadline-monotonic()))
            except Empty as exc:
                raise TimeoutError(f'missing prompt {prompt}') from exc
            if data is None:
                raise ValueError(f'process ended before {prompt}')
            self.stdout.extend(data)
        self.cursor = offset+len(marker)

    def phase(self, name, lines=(), prompt=MAIN_PROMPT):
        begin = perf_counter_ns() if lines else self.started
        if lines:
            self.proc.stdin.write(('\n'.join(lines)+'\n').encode())
            self.proc.stdin.flush()
        self.expect(prompt)
        self.phases[name] = perf_counter_ns()-begin

    def finish(self):
        self.proc.stdin.close()
        code = self.proc.wait(timeout=max(0.001, self.deadline-monotonic()))
        stopped = perf_counter_ns()
        self.reader.join()
        self.errors.join()
        self._drain()
        validate_output((code, bytes(self.stderr)), (0, b''), 'CLI status')
        return dict(wall_ns=stopped-self.started, phases_ns=self.phases,
                    **counters(int(self.proc._handle)))

    def _drain(self):
        while not self.messages.empty():
            data = self.messages.get_nowait()
            if data:
                self.stdout.extend(data)

    def close(self, path):
        if self.proc.poll() is None:
            self.proc.kill()
            self.proc.wait(timeout=5)
        self.reader.join()
        self.errors.join()
        self._drain()
        path.with_suffix('.out.txt').write_bytes(self.stdout)
        path.with_suffix('.err.txt').write_bytes(self.stderr)
        for stream in (self.proc.stdin, self.proc.stdout, self.proc.stderr):
            stream.close()


def session(candidate, work, size, mode):
    work.mkdir(parents=True)
    initial = fixture(size)
    data = work/'tasks.json'
    data.write_bytes(json.dumps(initial, ensure_ascii=False, separators=(',', ':')).encode())
    before_bytes = data.stat().st_size
    expected = fixture(size)
    chosen = [row for row in initial['tasks'] if row['category'] == '课程']
    preview = f"匹配={len(chosen)} 实际变化={sum(not row['done'] for row in chosen)}"
    runs = []
    if mode == 'limit':
        save(work/'small.json', fixture(1))
    c = Console(candidate, work)
    try:
        c.phase('startup', prompt=OPEN_PROMPT)
        if mode == 'limit':
            c.phase('reject', ['2', 'tasks.json'], '1重试 2其他路径 0保留当前> ')
            c.phase('recover', ['2', 'small.json'])
        else:
            c.phase('load', ['2', 'tasks.json'])
        if mode == 'workflow':
            c.phase('filter-sort', ['6', '课程', '0', '0', '', '7', '2'])
            c.phase('stats', ['8'])
            c.phase('export', ['9', 'report.tsv', '1'])
            c.phase('preview', ['14', '1'], '1确认整批提交 0取消> ')
            c.phase('apply', ['1'])
            c.phase('undo', ['12'])
            c.phase('redo', ['13'])
            c.phase('save', ['10', '1'])
        c.proc.stdin.write(b'0\n')
        c.proc.stdin.flush()
        runs.append(c.finish())
        output = c.stdout.decode('utf-8')
        if mode == 'limit':
            if '打开失败：tasks: 最多10000项' not in output:
                raise ValueError('capacity failure was not reported')
            if '任务数=1 next_id=2 未保存=false' not in output:
                raise ValueError('same process recovery did not open valid file')
        if mode == 'workflow':
            for token in (preview, '导出成功', '已更新', '已撤销', '已重做', '保存成功'):
                if token not in output:
                    raise ValueError(f'missing CLI evidence {token}')
            check_stats(output, initial['tasks'])
            tsv = ['id\ttitle\tcategory\tpriority\tdone']
            for row in sorted(chosen, key=lambda row: -row['priority']):
                tsv.append('\t'.join([str(row['id']), row['title'], row['category'],
                                       str(row['priority']), str(row['done']).lower()]))
            validate_output((work/'report.tsv').read_text(encoding='utf-8'),
                            '\n'.join(tsv)+'\n', 'full TSV')
            for row in expected['tasks']:
                if row['category'] == '课程':
                    row['done'] = True
        validate_output(json.loads(data.read_bytes()), expected, 'full saved v1 document')
    finally:
        c.close(work/'session')
    if mode == 'workflow':
        reopened = Console(candidate, work)
        try:
            reopened.phase('startup', prompt=OPEN_PROMPT)
            reopened.phase('load', ['2', 'tasks.json'])
            reopened.phase('stats', ['8'])
            reopened.proc.stdin.write(b'0\n')
            reopened.proc.stdin.flush()
            runs.append(reopened.finish())
            output = reopened.stdout.decode('utf-8')
            if f'任务数={size} next_id={size+1} 未保存=false' not in output:
                raise ValueError('reopen did not show the saved document')
            check_stats(output, expected['tasks'])
        finally:
            reopened.close(work/'reopen')
    return dict(cmd=c.argv, runs=runs, size=size, mode=mode, input_bytes=before_bytes,
                saved_sha256=digest(data), saved_bytes=data.stat().st_size,
                tsv_sha256=digest(work/'report.tsv') if mode == 'workflow' else None)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--candidate', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--verify-only', action='store_true')
    args = parser.parse_args()
    out, candidate = args.out.resolve(), args.candidate.resolve()
    out.mkdir(parents=True)
    save(out/'environment.json', dict(
        commit=subprocess.check_output(['git', '-C', str(candidate), 'rev-parse', 'HEAD'], text=True).strip(),
        machine=machine(), timeout=DEADLINE, python=sys.version,
        driver_sha256=digest(Path(__file__)),
        app_limits_sha256=digest(candidate/'apps/zzy-campus/limits.json')))
    jobs = [('preflight', 6, 'workflow')]
    if not args.verify_only:
        jobs += [('capacity', 10000, 'open'), ('capacity', 10001, 'limit')]
        for phase, count in [('warmup', 1), ('sample', 3)]:
            sizes = [100, 1000, 5000]*count
            Random(125).shuffle(sizes)
            jobs += [(phase, size, 'workflow') for size in sizes]
        jobs += [('repeat', 100, 'workflow')]*20
    rows = []
    with (out/'raw.jsonl').open('x', encoding='utf-8') as log:
        for index, (phase, size, mode) in enumerate(jobs):
            row = dict(index=index, phase=phase, size=size, mode=mode)
            try:
                row.update(status='ok', **session(candidate, out/f'{index:02}-{size}-{mode}', size, mode))
            except (ValueError, OSError, TimeoutError, subprocess.TimeoutExpired) as exc:
                row.update(status='failure', error=str(exc))
            rows.append(row)
            log.write(json.dumps(row, ensure_ascii=False)+'\n')
            log.flush()
            print(f'{index}: {phase} {size} {mode} {row["status"]}', flush=True)
            if row['status'] != 'ok':
                break
    summary = {}
    for size in (100, 1000, 5000):
        matching = [r['runs'][0] for r in rows if r['size'] == size
                    and r['phase'] == 'sample' and r['status'] == 'ok']
        if len(matching) >= 2:
            summary[size] = dict(wall_ns=stat([r['wall_ns'] for r in matching]),
                                 private_bytes=stat([r['peak_private_bytes'] for r in matching]),
                                 phases_ns={k: stat([r['phases_ns'][k] for r in matching])
                                            for k in matching[0]['phases_ns']})
    save(out/'summary.json', dict(groups=summary, completed=len(rows), planned=len(jobs),
                                 failures=[r for r in rows if r['status'] != 'ok']))
    if len(rows) != len(jobs) or rows[-1]['status'] != 'ok':
        raise SystemExit(1)


if __name__ == '__main__':
    main()
