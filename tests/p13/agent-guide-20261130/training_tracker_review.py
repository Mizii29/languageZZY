"""Record a second P13-02 sample and independent interactive/boundary checks.

This records actual failures; process exit zero alone is not an acceptance gate.
All writes stay in a new evidence directory. The supplied application is read-only.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from zzy.process import run_bounded
from zzy.diagnostics import Phase
from zzy.lexer import Lexer
from zzy.resources import ResourceMeter, ResourcePolicy
from zzy.source import Source

PROBES = '''(use) "business.zzy" (as) app;
(addnew) record_for(minutes, rounds) -> (Map) {
    (zno) record := data.map();
    data.set(record, "date", "2026-11-30");
    data.set(record, "kind", "训练");
    data.set(record, "minutes", minutes);
    data.set(record, "rounds", rounds);
    (return) record;
}
(addnew) typed_session(value: app.Session) -> app.Session { (return) value; }
(spec) "review bare custom type and equality" {
    (zno) item: app.Session := app.Session::{date: "d", kind: "A", minutes: 1, rounds: 0};
    (o_o) typed_session(item) == item;
    (o_o) "quit" != (null);
    (o_o) (null) == (null);
}
(spec) "review Boolean minutes rejected" {
    (o_o) app.decode_session(record_for((true), 1)) == (T_T)("minutes 必须是整数");
}
(spec) "review rounds boundaries" {
    (o_o) app.decode_session(record_for(1, -1)) == (T_T)("组数必须在 0 到 20 之间");
    (o_o) app.decode_session(record_for(1, 21)) == (T_T)("组数必须在 0 到 20 之间");
    (?_?) app.decode_session(record_for(1, 0)) {
        (^_^)(item) => { (o_o) item.rounds == 0; }
        (T_T)(reason) => { (o_o) (false); }
    }
    (?_?) app.decode_session(record_for(600, 20)) {
        (^_^)(item) => { (o_o) item.minutes == 600; (o_o) item.rounds == 20; }
        (T_T)(reason) => { (o_o) (false); }
    }
}
(spec) "review independent totals and stable category ties" {
    (zno) items := [
        app.Session::{date: "a", kind: "B", minutes: 30, rounds: 2},
        app.Session::{date: "b", kind: "A", minutes: 30, rounds: 1},
    ];
    (o_o) app.sum_minutes(items) == 60;
    (o_o) app.load_index(items) == 90;
    (zno) kinds := app.kind_stats(items);
    (o_o) kinds[0].kind == "B";
    (o_o) kinds[1].kind == "A";
    (o_o) kinds[0].share_tenth == 500;
}
(spec) "review zero take and tied top entries" {
    (zno) items := [
        app.Session::{date: "a", kind: "B", minutes: 30, rounds: 2},
        app.Session::{date: "b", kind: "A", minutes: 30, rounds: 1},
    ];
    (o_o) len(app.build_entries(items, 0)) == 0;
    (zno) top := app.build_entries(items, 10);
    (o_o) len(top) == 2;
    (o_o) top[0].date == "a";
    (o_o) top[1].date == "b";
}
(spec) "review saving failure returns Result" {
    (zno) plan := app.Plan::{version: 1, athlete: "审核", goal_minutes: 60,
        sessions: [app.Session::{date: "d", kind: "A", minutes: 30, rounds: 1}]};
    (?_?) app.summarize(plan) {
        (^_^)(summary) => {
            (?_?) app.save_summary("missing-parent/report.txt", summary) {
                (^_^)(ignored) => { (o_o) (false); }
                (T_T)(reason) => { (o_o) len(reason) > 0; }
            }
        }
        (T_T)(reason) => { (o_o) (false); }
    }
}
'''


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def counts(path, raw):
    source = Source.from_bytes(path, raw)
    tokens = Lexer(source, ResourceMeter(ResourcePolicy(), Phase.FRONTEND)).scan()
    return dict(total=len(source.text.splitlines()),
                effective=len({t.span.start.line for t in tokens if t.kind != 'EOF'}),
                substantive=len({t.span.start.line for t in tokens if t.kind != 'EOF'
                                 and t.lexeme not in {'{', '}', ';', ',', '(', ')'}}))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    raw = args.source.read_bytes()
    sample = output / 'training_tracker.original.zzy'
    sample.write_bytes(raw)
    body = raw.decode('utf-8-sig').split('zzysay: ==================== 12. 自动化测试 ====================')[0]
    (output / 'business.zzy').write_text(body, encoding='utf-8')
    (output / 'probes.zzy').write_text(PROBES, encoding='utf-8')
    guide = (ROOT / 'skills/ZZY语言完整指南.md').read_bytes()
    blocks = re.findall(r'^~~~zzy\r?\n(.*?)^~~~\s*$', guide.decode('utf-8'), re.M | re.S)
    input_code = next(block for block in blocks if 'io.input("command> ")' in block)
    (output / 'guide-input.zzy').write_text(input_code, encoding='utf-8')
    (output / 'invalid-state.zzy').write_text('(use) "business.zzy" (as) app;\n(zno) flow := app.SessionFlow("unknown");\n', encoding='utf-8')
    native = ROOT / 'build/native-release/Release/zzy-native.exe'
    report = dict(source_sha256=digest(raw), guide_sha256=digest(guide), native_sha256=digest(native.read_bytes()),
                  python=sys.version, lines=counts(sample, raw), pre_spec_lines=counts(sample, body.encode('utf-8')), commands=[])
    (output / 'guide.sha256.txt').write_text(report['guide_sha256'] + '\n', encoding='utf-8')
    env = dict(os.environ, PYTHONPATH=str(ROOT), PYTHONUTF8='1', PYTHONIOENCODING='utf-8')
    def run(backend, prefix, label, action, source, stdin=b'', cwd=ROOT):
        command = [*prefix, action, str(source), '--diagnostic-format', 'json']
        code, out, err = run_bounded(command, cwd=cwd, env=env, timeout=90, output_limit=1024**2, stdin=stdin)
        stem = backend + '-' + label
        (output / (stem + '.stdout.txt')).write_bytes(out)
        (output / (stem + '.stderr.txt')).write_bytes(err)
        row = dict(backend=backend, label=label, command=command, cwd=str(cwd), stdin=stdin.decode('utf-8'),
                   exit_code=code, stdout_sha256=digest(out), stderr_sha256=digest(err))
        if action == 'test':
            row['summary'] = json.loads(out.decode('utf-8').splitlines()[-1])
        report['commands'].append(row)
        print(json.dumps(dict(backend=backend, label=label, exit_code=code, **({'summary': row['summary']} if 'summary' in row else {})), ensure_ascii=False), flush=True)
        return out, err, row
    originals, interactions, saved = {}, {}, {}
    for backend, prefix in {'python': [sys.executable, '-X', 'utf8', '-m', 'zzy'], 'native': [str(native)]}.items():
        for action in ('check', 'run', 'test'):
            out, _, _ = run(backend, prefix, 'original-' + action, action, sample)
            originals[backend, action] = out
        for action in ('check', 'test'):
            run(backend, prefix, 'probes-' + action, action, output / 'probes.zzy')
        run(backend, prefix, 'guide-input-check', 'check', output / 'guide-input.zzy')
        for name, stdin in (('eof', b''), ('blank', b'\n'), ('trim', b'  quit  \n')):
            out, err, row = run(backend, prefix, 'guide-input-' + name, 'run', output / 'guide-input.zzy', stdin)
            row['expected_output'] = {'eof': 'command> EOF\n', 'blank': 'command> EMPTY\n', 'trim': 'command> quit\n'}[name]
            row['fixed_answer_passed'] = row['exit_code'] == 0 and not err and out.decode('utf-8').replace('\r\n', '\n') == row['expected_output']
        _, err, row = run(backend, prefix, 'invalid-state-run', 'run', output / 'invalid-state.zzy')
        row['expected_E212'] = row['exit_code'] == 1 and any(json.loads(line).get('code') == 'E212' for line in err.decode('utf-8').splitlines())
        for scenario in ('commands', 'failure'):
            cwd = output / (backend + '-' + scenario)
            cwd.mkdir()
            if scenario == 'failure':
                (cwd / 'training-report.txt').mkdir()
            stdin = ('\nhelp\nsummary\nkinds\n  top  \nflow\nunknown\nsave\nquit\n' if scenario == 'commands' else 'save\nquit\n').encode('utf-8')
            out, err, row = run(backend, prefix, 'interactive-' + scenario, 'run', sample, stdin, cwd)
            interactions[backend, scenario] = out
            if scenario == 'commands':
                saved[backend] = (cwd / 'training-report.txt').read_bytes()
                row['saved_sha256'] = digest(saved[backend])
                row['fixed_answers_passed'] = row['exit_code'] == 0 and not err and all(value in out.decode('utf-8') for value in ('可用命令：', '未知命令：unknown', '报告已写入', '已退出控制台。', '输入 help')) and all(value in saved[backend].decode('utf-8') for value in ('总时长：255 分钟', '85.0%', '17/4::h'))
            else:
                row['fixed_answers_passed'] = row['exit_code'] == 0 and not err and '保存失败：' in out.decode('utf-8') and '报告已写入' not in out.decode('utf-8') and '已退出控制台。' in out.decode('utf-8')
    report['original_run_stdout_equal'] = originals['python', 'run'] == originals['native', 'run']
    report['original_test_stdout_equal'] = originals['python', 'test'] == originals['native', 'test']
    report['interactive_stdout_equal'] = {s: interactions['python', s] == interactions['native', s] for s in ('commands', 'failure')}
    report['saved_content_equal'] = saved['python'] == saved['native']
    report['source_unchanged'] = args.source.read_bytes() == raw
    report['review_passed'] = all(
        row['exit_code'] == (1 if row['label'] == 'invalid-state-run' else 0)
        and row.get('fixed_answer_passed', True) and row.get('fixed_answers_passed', True)
        and row.get('expected_E212', True)
        and ('summary' not in row or row['summary'] == dict(schema_version=1,
             tests=18 if row['label'] == 'original-test' else 6,
             passed=18 if row['label'] == 'original-test' else 6,
             failed=0, timed_out=0, collection_errors=0))
        for row in report['commands']) and report['source_unchanged'] and report['saved_content_equal']
    (output / 'results.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({k: v for k, v in report.items() if k != 'commands'}, ensure_ascii=False), flush=True)
    return 0 if report['review_passed'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
