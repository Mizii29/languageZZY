"""Read-only third Agent artifact review; all app writes use isolated cwds."""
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
(addnew) valid_library() -> app.Library {
    (return) app.Library::{books: [app.Book::{id: "A", title: "审核", author: "作者", total: 1, lent: 0}], loans: []};
}
(addnew) typed_summary(library: app.Library) -> app.Summary { (return) app.summarize(library); }
(addnew) typed_fee(days: (Int)) -> (Quantity) { (return) app.overdue_fee(days); }
(spec) "review nominal annotations and builtin Quantity" {
    (zno) library: app.Library := valid_library();
    (zno) summary: app.Summary := typed_summary(library);
    (o_o) summary.available == 1;
    (o_o) typed_fee(21) == 3.5::one;
}
(spec) "review lending then returning restores state" {
    (zno) library := valid_library();
    (o_o) app.lend_book(library, "A", "读者", 7) == (^_^)("审核");
    (o_o) library.books[0].lent == 1;
    (o_o) len(library.loans) == 1;
    (o_o) app.receive_back(library, "A", "读者") == (^_^)("已收回《审核》");
    (o_o) library.books[0].lent == 0;
    (o_o) len(library.loans) == 0;
}
(spec) "review failed borrowing preserves state" {
    (zno) library := valid_library();
    (o_o) app.lend_book(library, "A", "  ", 7) == (T_T)("借阅人不能为空");
    (o_o) library.books[0].lent == 0;
    (o_o) len(library.loans) == 0;
}
(spec) "review zero query limit" {
    (o_o) len(app.popular_titles(app.sample_library(), 0)) == 0;
}
(spec) "review Boolean total rejected" {
    (zno) record := data.map();
    data.set(record, "id", "A"); data.set(record, "title", "审核");
    data.set(record, "author", "作者"); data.set(record, "total", (true));
    (o_o) app.decode_book(record) == (T_T)("总册数必须是整数");
}
(spec) "review persistence fixed answers" {
    (zno) library := valid_library();
    (o_o) app.save_library("review-library.json", library) == (^_^)((null));
    (?_?) app.load_library("review-library.json") {
        (^_^)(restored) => {
            (o_o) restored.books[0].id == "A";
            (o_o) restored.books[0].lent == 0;
            (o_o) len(restored.loans) == 0;
        }
        (T_T)(reason) => { (o_o) (false); }
    }
}
(spec) "review complete ledger rejects count disagreement" {
    (zno) record := data.map();
    data.set(record, "id", "A"); data.set(record, "title", "审核");
    data.set(record, "author", "作者"); data.set(record, "total", 1); data.set(record, "lent", 0);
    (zno) loan := data.map();
    data.set(loan, "book_id", "A"); data.set(loan, "borrower", "读者"); data.set(loan, "days", 7);
    (zno) root := data.map(); data.set(root, "books", [record]); data.set(root, "loans", [loan]);
    (?_?) app.decode_collections(root) {
        (^_^)(library) => { (o_o) (false); }
        (T_T)(reason) => { (o_o) len(reason) > 0; }
    }
}
(spec) "review complete ledger rejects loans over capacity" {
    (zno) record := data.map();
    data.set(record, "id", "A"); data.set(record, "title", "审核");
    data.set(record, "author", "作者"); data.set(record, "total", 1); data.set(record, "lent", 1);
    (zno) one := data.map(); data.set(one, "book_id", "A"); data.set(one, "borrower", "甲"); data.set(one, "days", 7);
    (zno) two := data.map(); data.set(two, "book_id", "A"); data.set(two, "borrower", "乙"); data.set(two, "days", 7);
    (zno) root := data.map(); data.set(root, "books", [record]); data.set(root, "loans", [one, two]);
    (?_?) app.decode_collections(root) {
        (^_^)(library) => { (o_o) (false); }
        (T_T)(reason) => { (o_o) len(reason) > 0; }
    }
}
'''


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def count(path, raw):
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
    sample = output / 'library_manager.original.zzy'
    sample.write_bytes(raw)
    body = raw.decode('utf-8-sig').split('zzysay: ---------------- 自动化测试 ----------------')[0]
    assert body != raw.decode('utf-8-sig')
    (output / 'business.zzy').write_text(body, encoding='utf-8')
    (output / 'probes.zzy').write_text(PROBES, encoding='utf-8')
    guide_raw = (ROOT / 'skills/ZZY语言完整指南.md').read_bytes()
    blocks = re.findall(r'^~~~zzy\r?\n(.*?)^~~~\s*$', guide_raw.decode('utf-8'), re.M | re.S)
    annotation = next(block for block in blocks if '(addnew) identity_student(' in block)
    (output / 'guide-annotation.zzy').write_text(annotation, encoding='utf-8')
    native = ROOT / 'build/native-release/Release/zzy-native.exe'
    report = dict(source_sha256=sha(raw), guide_sha256=sha(guide_raw), native_sha256=sha(native.read_bytes()),
                  python=sys.version, lines=count(sample, raw), pre_spec_lines=count(sample, body.encode('utf-8')),
                  user_confirmed_new_guide_to_new_agent=True, commands=[])
    env = dict(os.environ, PYTHONPATH=str(ROOT), PYTHONUTF8='1', PYTHONIOENCODING='utf-8')
    def run(backend, prefix, label, action, source, cwd):
        command = [*prefix, action, str(source), '--diagnostic-format', 'json']
        code, out, err = run_bounded(command, cwd=cwd, env=env, timeout=90, output_limit=1024**2, stdin=b'')
        (output / (backend + '-' + label + '.stdout.txt')).write_bytes(out)
        (output / (backend + '-' + label + '.stderr.txt')).write_bytes(err)
        row = dict(backend=backend, label=label, command=command, cwd=str(cwd), exit_code=code,
                   stdout_sha256=sha(out), stderr_sha256=sha(err))
        if action == 'test':
            row['summary'] = json.loads(out.decode('utf-8').splitlines()[-1])
        report['commands'].append(row)
        print(json.dumps(dict(backend=backend, label=label, exit_code=code,
                             **({'summary': row['summary']} if 'summary' in row else {})), ensure_ascii=False), flush=True)
        return out, row
    outputs = {}
    for backend, prefix in {'python': [sys.executable, '-X', 'utf8', '-m', 'zzy'], 'native': [str(native)]}.items():
        for action in ('check', 'run', 'test'):
            cwd = output / (backend + '-original-' + action)
            cwd.mkdir()
            out, _ = run(backend, prefix, 'original-' + action, action, sample, cwd)
            outputs[backend, action] = out
        for action in ('check', 'test'):
            run(backend, prefix, 'probes-' + action, action, output / 'probes.zzy', ROOT)
        run(backend, prefix, 'guide-annotation-run', 'run', output / 'guide-annotation.zzy', ROOT)
        existing = output / (backend + '-existing-data')
        existing.mkdir()
        target = existing / 'library_data.json'
        before = json.dumps(dict(schema_version=1, books=[dict(id='USER', title='KEEP USER DATA', author='User', total=1, lent=0)], loans=[])).encode('utf-8')
        target.write_bytes(before)
        (output / (backend + '-existing-before.json')).write_bytes(before)
        out, row = run(backend, prefix, 'existing-data-run', 'run', sample, existing)
        row['existing_data_preserved'] = target.read_bytes() == before
        row['existing_data_overwritten_by_seed'] = target.read_bytes() != before and 'USER' not in {book['id'] for book in json.loads(target.read_bytes())['books']}
        blocked = output / (backend + '-blocked-save')
        blocked.mkdir()
        (blocked / 'library_data.json').mkdir()
        out, row = run(backend, prefix, 'blocked-save-run', 'run', sample, blocked)
        row['business_failure_printed'] = '程序终止：' in out.decode('utf-8')
        row['cli_zero_despite_business_failure'] = row['exit_code'] == 0 and row['business_failure_printed']
    report['original_run_stdout_equal'] = outputs['python', 'run'] == outputs['native', 'run']
    report['original_test_stdout_equal'] = outputs['python', 'test'] == outputs['native', 'test']
    report['source_unchanged'] = args.source.read_bytes() == raw
    (output / 'results.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({k: v for k, v in report.items() if k != 'commands'}, ensure_ascii=False), flush=True)


if __name__ == '__main__':
    main()
