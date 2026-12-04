"""Independent CLI answers for the campus batch completion workflow."""
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest

from tests.blackbox import ROOT
from tests.test_p09_app import document, task
from zzy.process import run_bounded

APP = ROOT / 'apps/zzy-campus'


class CampusBatchTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix='ZZY P12 校园 ')
        self.addCleanup(temp.cleanup)
        self.directory = Path(temp.name)
        self.original = document([
            task(10, '课程甲', '课程', 2, False),
            task(3, '生活乙', '生活', 1, False),
            task(8, '课程丙', '课程', 3, True),
        ], 11)
        (self.directory / 'tasks.json').write_text(
            json.dumps(self.original, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')

    def run_app(self, lines):
        code, out, err = run_bounded(
            [sys.executable, '-X', 'utf8', '-m', 'zzy', 'run', str(APP / 'main.zzy'),
             '--limits', str(APP / 'limits.json')], cwd=self.directory,
            env=dict(os.environ, PYTHONPATH=str(ROOT)), stdin=('\n'.join(lines) + '\n').encode(),
            timeout=30)
        self.assertEqual((code, err), (0, b''), err.decode('utf-8'))
        return out.decode('utf-8')

    def saved(self):
        return json.loads((self.directory / 'tasks.json').read_text(encoding='utf-8'))

    def test_batch_preview_confirm_undo_redo_and_restart(self):
        out = self.run_app(['2', 'tasks.json', '6', '课程', '0', '0', '', '7', '2',
                            '14', '1', '1', '12', '13', '10', '1', '0'])
        preview = '批量预览 ID\t原状态\t新状态\n10\tfalse\ttrue\n8\ttrue\ttrue\n匹配=2 实际变化=1\n'
        self.assertIn(preview, out)
        self.assertIn('1确认整批提交 0取消> 已更新\n', out)
        self.assertIn('已撤销\n', out)
        self.assertIn('已重做\n', out)
        self.assertEqual(self.saved(), document([
            task(10, '课程甲', '课程', 2, True),
            task(3, '生活乙', '生活', 1, False),
            task(8, '课程丙', '课程', 3, True),
        ], 11))
        reopened = self.run_app(['2', 'tasks.json', '1', '0'])
        self.assertIn('10\t课程甲\t课程\t2\ttrue\n3\t生活乙\t生活\t1\tfalse\n8\t课程丙\t课程\t3\ttrue\n共3项\n', reopened)
        self.assertIn('next_id=11 未保存=false', reopened)

    def test_cancel_and_eof_at_confirmation_preserve_saved_document(self):
        original = (self.directory / 'tasks.json').read_bytes()
        for final_lines, expected in [(['0', '0'], '1确认整批提交 0取消> 已取消\n'),
                                      ([], '1确认整批提交 0取消> 失败：输入结束\n')]:
            with self.subTest(final_lines=final_lines):
                out = self.run_app(['2', 'tasks.json', '14', '1', *final_lines])
                self.assertIn('匹配=3 实际变化=2\n', out)
                self.assertIn(expected, out)
                self.assertNotIn('未保存=true', out)
                self.assertEqual((self.directory / 'tasks.json').read_bytes(), original)

    def test_no_match_and_no_change_skip_confirmation(self):
        original = (self.directory / 'tasks.json').read_bytes()
        out = self.run_app(['2', 'tasks.json', '6', '没有此类', '0', '0', '',
                            '14', '1', '6', '课程', '0', '1', '', '14', '1', '0'])
        self.assertIn('匹配=0 实际变化=0\n没有变化\n', out)
        self.assertIn('8\ttrue\ttrue\n匹配=1 实际变化=0\n没有变化\n', out)
        self.assertNotIn('1确认整批提交 0取消>', out)
        self.assertNotIn('未保存=true', out)
        self.assertEqual((self.directory / 'tasks.json').read_bytes(), original)

    def test_batch_uses_one_history_entry_and_preserves_highwater(self):
        from tests.test_p05_integration import quote
        modules = ''.join(f'(use) {quote(APP / (name + ".zzy"))} (as) {name};\n'
                          for name in ('model', 'tasks', 'views', 'session'))
        source = modules + '''
(addnew) run() -> (Result) {
(zno) state := model.fresh();
state.document <- model.Document::{next_id: 11, tasks: [
    model.Task::{id: 10, title: "a", category: "c", priority: 1, done: (false)},
    model.Task::{id: 3, title: "b", category: "c", priority: 2, done: (false)},
    model.Task::{id: 8, title: "d", category: "x", priority: 3, done: (true)}]};
(zno) selected := views.select(state.document, model.Filter::{category: "c"});
(zno) preview := tasks.preview_complete(state.document, selected, (true));
io.print([preview.changed, len(state.undo), state.document.tasks[0].done]);
io.print(session.commit(state, preview.candidate));
io.print([len(state.undo), state.document.tasks[0].done, state.document.tasks[1].done,
          state.document.tasks[2].done, state.document.next_id]);
session.undo(state)?;
io.print([len(state.undo), len(state.redo), state.document.tasks[0].done,
          state.document.tasks[1].done, state.document.next_id]);
session.redo(state)?;
io.print([len(state.undo), len(state.redo), state.document.tasks[0].done,
          state.document.tasks[1].done, state.document.next_id]);
(return) (^_^)((null));
}
run();
'''
        program = self.directory / 'history.zzy'
        program.write_text(source, encoding='utf-8')
        code, out, err = run_bounded([sys.executable, '-X', 'utf8', '-m', 'zzy', 'run', str(program),
                                      '--limits', str(APP / 'limits.json')], cwd=self.directory,
                                     env=dict(os.environ, PYTHONPATH=str(ROOT)), timeout=30)
        self.assertEqual((code, err), (0, b''), err.decode('utf-8'))
        self.assertEqual(out.decode('utf-8'),
                         '[2, 0, false]\n已更新\n[1, true, true, true, 11]\n'
                         '[0, 1, false, false, 11]\n[1, 0, true, true, 11]\n')


if __name__ == '__main__':
    unittest.main()
