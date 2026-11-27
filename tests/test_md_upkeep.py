"""Verify that a Markdown trim preserves its inputs and the open task tree."""

import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from scripts import md_upkeep


class MarkdownUpkeepTests(unittest.TestCase):
    def test_trim_archives_exact_bytes_and_keeps_open_subtask(self):
        context = (
            b"# CONTEXT\r\n\r\n## Now\r\n- Resume here.\r\n\r\n## Past\r\nFinished.\r\n"
        )
        todo = b"# TODO\r\n\r\n## Objective\r\n- [x] Completed\r\n- [x] Parent\r\n  - [ ] Child\r\n"
        with tempfile.TemporaryDirectory() as tmp, redirect_stdout(io.StringIO()):
            root = Path(tmp)
            (root / "CONTEXT.md").write_bytes(context)
            (root / "TODO.md").write_bytes(todo)
            md_upkeep.trim_docs(root)

            self.assertEqual(
                next((root / "archive").glob("CONTEXT-*")).read_bytes(), context
            )
            self.assertEqual(next((root / "archive").glob("TODO-*")).read_bytes(), todo)
            self.assertIn(
                "Resume here", (root / "CONTEXT.md").read_text(encoding="utf-8")
            )
            live = (root / "TODO.md").read_text(encoding="utf-8")
            self.assertIn("- [x] Parent\n  - [ ] Child", live)
            self.assertNotIn("Completed", live)
