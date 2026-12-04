"""Review the supplied Agent artifact without modifying the original source.

This is a P13-02 preliminary observation, not the controlled Agent comparison.
Run from the repository root with the project Python and --source FILE.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))


PROBES = '''(use) "business.zzy" (as) app;

(addnew) review_item() -> app.Summary {
    (zno) student := app.Student::{id: "R", name: "甲", team: "组", scores: [70], minutes: 30};
    (return) app.Summary::{student: student, total: 70, average: 70.0, tenths: 700, level: "合格", study: "1/2::h"};
}

(spec) "review positive cap" {
    (o_o) app.count_above([review_item()], 600, 1) == 1;
}
(spec) "review zero cap must count zero" {
    (o_o) app.count_above([review_item()], 600, 0) == 0;
}
(spec) "review top three label includes available first place" {
    (zno) roster := app.Roster::{course: "审核", full: [100], students: [review_item().student]};
    (?_?) app.make_report(roster) {
        (^_^)(report) => { (o_o) text.contains(report.body, "前 3 名：甲"); }
        (T_T)(reason) => { (o_o) (false); }
    }
}
(spec) "review persistence round trip and report contents" {
    (zno) roster := app.Roster::{course: "审核", full: [100], students: [review_item().student]};
    (o_o) app.save_roster("review-roster.json", roster) == (^_^)((null));
    (?_?) app.load_roster("review-roster.json") {
        (^_^)(restored) => {
            (o_o) restored.course == "审核";
            (o_o) restored.students[0].scores[0] == 70;
        }
        (T_T)(reason) => { (o_o) (false); }
    }
    (?_?) app.make_report(roster) {
        (^_^)(report) => {
            (o_o) app.save_report("review-report.txt", report) == (^_^)((null));
            (o_o) io.read_text("review-report.txt") == (^_^)(report.body);
        }
        (T_T)(reason) => { (o_o) (false); }
    }
}
(spec) "review JSON Boolean is not a score integer" {
    (zno) input_text := "{[OoO]qcourse[OoO]q:[OoO]q审核[OoO]q,[OoO]qfull[OoO]q:[100],[OoO]qstudents[OoO]q:[{[OoO]qid[OoO]q:[OoO]qA[OoO]q,[OoO]qname[OoO]q:[OoO]q甲[OoO]q,[OoO]qteam[OoO]q:[OoO]q组[OoO]q,[OoO]qscores[OoO]q:[true],[OoO]qminutes[OoO]q:0}]}";
    (o_o) app.decode_roster(input_text) == (T_T)("第1个成绩不是整数");
}
(spec) "review empty class has an explicit report" {
    (zno) roster := app.Roster::{course: "审核", full: [100], students: []};
    (?_?) app.make_report(roster) {
        (^_^)(report) => {
            (o_o) report.rows == 0;
            (o_o) text.contains(report.body, "没有可统计的学生");
        }
        (T_T)(reason) => { (o_o) (false); }
    }
}
(spec) "review missing file returns failure" {
    (?_?) app.load_roster("does-not-exist/review.json") {
        (^_^)(roster) => { (o_o) (false); }
        (T_T)(reason) => { (o_o) len(reason) > 0; }
    }
}
'''

OBSERVATIONS = '''(use) "business.zzy" (as) app;
(zno) perfect := app.Student::{id: "A", name: "甲", team: "组", scores: [100, 100, 100, 50], minutes: 0};
(?_?) app.summarize(perfect, [100, 100, 100, 50]) {
    (^_^)(item) => { io.print("perfect_average=" + str(item.average)); io.print("perfect_level=" + item.level); }
    (T_T)(reason) => { io.print(reason); }
}
(zno) invalid := app.Student::{id: "B", name: "乙", team: "组", scores: [101], minutes: -1};
(zno) roster := app.Roster::{course: "审核", full: [100], students: [invalid]};
(?_?) app.make_report(roster) {
    (^_^)(report) => { io.print("direct_invalid_roster=accepted"); }
    (T_T)(reason) => { io.print("direct_invalid_roster=rejected"); }
}
'''


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def count_lines(path, raw):
    from zzy.diagnostics import Phase
    from zzy.lexer import Lexer
    from zzy.resources import ResourceMeter, ResourcePolicy
    from zzy.source import Source
    source = Source.from_bytes(path, raw)
    tokens = Lexer(source, ResourceMeter(ResourcePolicy(), Phase.FRONTEND)).scan()
    live = {t.span.start.line for t in tokens if t.kind != 'EOF'}
    substantive = {t.span.start.line for t in tokens if t.kind != 'EOF'
                   and t.lexeme not in {'{', '}', ';', ',', '(', ')'}}
    return dict(total=len(source.text.splitlines()), effective=len(live), substantive=len(substantive))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--output', type=Path, default=Path(__file__).parent / 'evidence')
    parser.add_argument('--native', type=Path, default=ROOT / 'build/native-release/Release/zzy-native.exe')
    parser.add_argument('--only-probes', action='store_true', help='Run the independent probes after a harness repair.')
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    source = args.source.resolve()
    raw = source.read_bytes()
    sample = output / 'score_report.original.zzy'
    sample.write_bytes(raw)
    text = raw.decode('utf-8-sig')
    anchor = 'zzysay: ==================== 12. 自动化测试 ===================='
    assert text.count(anchor) == 1
    business = text.split(anchor)[0]
    (output / 'business.zzy').write_text(business, encoding='utf-8')
    (output / 'probes.zzy').write_text(PROBES, encoding='utf-8')
    (output / 'observations.zzy').write_text(OBSERVATIONS, encoding='utf-8')
    guide = (ROOT / 'skills/ZZY语言完整指南.md').read_text(encoding='utf-8')
    blocks = re.findall(r'^~~~zzy\r?\n(.*?)^~~~\s*$', guide, re.M | re.S)
    annotation = next(block for block in blocks if '(addnew) identity_student(' in block)
    (output / 'custom-type.zzy').write_text(annotation, encoding='utf-8')
    (output / 'wrong-custom-type.zzy').write_text(annotation.replace('student: Student;', 'student: (Student);'), encoding='utf-8')
    report = dict(date='2026-11-30', phase='P13-02 preliminary artifact review',
                  source=str(source), source_sha256=sha(raw), line_counts=count_lines(source, raw),
                  pre_spec_line_counts=count_lines(source, business.encode('utf-8')),
                  python=sys.version, native_sha256=sha(args.native.read_bytes()), commands=[])
    backends = dict(python=[sys.executable, '-X', 'utf8', '-m', 'zzy'], native=[str(args.native.resolve())])
    env = dict(os.environ, PYTHONUTF8='1', PYTHONIOENCODING='utf-8')
    summaries = {}
    for backend, prefix in backends.items():
        jobs = [('original-check', 'check', sample), ('original-run', 'run', sample),
                ('original-test', 'test', sample), ('custom-check', 'check', output / 'custom-type.zzy'),
                ('custom-run', 'run', output / 'custom-type.zzy'),
                ('wrong-custom-check', 'check', output / 'wrong-custom-type.zzy'),
                ('probe-check', 'check', output / 'probes.zzy'), ('probe-test', 'test', output / 'probes.zzy'),
                ('observations-run', 'run', output / 'observations.zzy')]
        if args.only_probes:
            jobs = [job for job in jobs if job[0] in {'probe-check', 'probe-test'}]
        for label, command, file in jobs:
            argv = [*prefix, command, str(file), '--diagnostic-format', 'json']
            result = subprocess.run(argv, cwd=ROOT, env=env, input=b'', capture_output=True, timeout=120)
            stem = backend + '-' + label
            (output / (stem + '.stdout.txt')).write_bytes(result.stdout)
            (output / (stem + '.stderr.txt')).write_bytes(result.stderr)
            row = dict(backend=backend, label=label, command=argv, exit_code=result.returncode,
                       stdout_bytes=len(result.stdout), stderr_bytes=len(result.stderr),
                       stdout_sha256=sha(result.stdout), stderr_sha256=sha(result.stderr))
            if command == 'test':
                last_line = result.stdout.decode('utf-8').splitlines()[-1]
                row['summary'] = json.loads(last_line)
                row['demo_occurrences'] = result.stdout.decode('utf-8').count('演示结束。')
            report['commands'].append(row)
            summaries[stem] = result
            print(json.dumps({k: row[k] for k in ('backend', 'label', 'exit_code')}
                             | ({'summary': row['summary']} if 'summary' in row else {}), ensure_ascii=False), flush=True)
    if not args.only_probes:
        report['original_run_stdout_equal'] = summaries['python-original-run'].stdout == summaries['native-original-run'].stdout
        report['original_test_stdout_equal'] = summaries['python-original-test'].stdout == summaries['native-original-test'].stdout
    report['source_unchanged'] = source.read_bytes() == raw
    (output / 'results.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({k: report[k] for k in ('line_counts', 'pre_spec_line_counts', 'original_run_stdout_equal',
                                            'original_test_stdout_equal', 'source_unchanged') if k in report}, ensure_ascii=False))


if __name__ == '__main__':
    main()
