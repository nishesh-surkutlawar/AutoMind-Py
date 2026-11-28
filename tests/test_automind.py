"""Unit tests for AutoMind-Py."""

import tempfile
import unittest
from pathlib import Path

from automind.ai_summarizer import summarize_text
from automind.db import AuditDatabase
from automind.organizer import classify_extension, organize_directory
from automind.sys_monitor import collect_system_telemetry


class AutoMindTests(unittest.TestCase):
    def test_classify_and_organize_dry_run_and_apply(self) -> None:
        self.assertEqual(classify_extension(".py"), "Code")
        self.assertEqual(classify_extension(".pdf"), "Documents")

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "notes.md").write_text("hello", encoding="utf-8")
            (root / "script.py").write_text("print(1)", encoding="utf-8")

            dry = organize_directory(root, dry_run=True)
            self.assertEqual(len(dry), 2)
            self.assertTrue((root / "notes.md").exists())

            applied = organize_directory(root, dry_run=False)
            self.assertEqual(len(applied), 2)
            self.assertTrue((root / "Documents" / "notes.md").exists())
            self.assertTrue((root / "Code" / "script.py").exists())

    def test_summarizer_and_sqlite_audit(self) -> None:
        text = (
            "Python automation improves engineering productivity. "
            "SQLite stores lightweight audit logs reliably. "
            "Hardware telemetry monitors disk usage and CPU cores."
        )
        res = summarize_text(text, max_sentences=2)
        self.assertEqual(res["sentence_count"], 3)
        self.assertTrue(len(res["keywords"]) > 0)

        with tempfile.TemporaryDirectory() as tmp:
            db = AuditDatabase(Path(tmp) / "test.db")
            row_id = db.log_run("summarize", 3, "OK")
            self.assertGreater(row_id, 0)
            runs = db.fetch_recent_runs()
            self.assertEqual(len(runs), 1)
            self.assertEqual(runs[0]["task_type"], "summarize")

    def test_system_telemetry(self) -> None:
        metrics = collect_system_telemetry()
        self.assertIn("cpu_cores", metrics)
        self.assertIn(metrics["storage_status"], {"HEALTHY", "WARNING"})


if __name__ == "__main__":
    unittest.main()
