"""Command-line interface for AutoMind-Py."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from .ai_summarizer import summarize_text
from .db import AuditDatabase
from .organizer import organize_directory
from .sys_monitor import collect_system_telemetry


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="automind",
        description="AutoMind-Py: Intelligent Python Automation & Hardware Diagnostics CLI",
    )
    parser.add_argument("--db", default="", help="Optional custom SQLite database path")
    sub = parser.add_subparsers(dest="command", required=True)

    org = sub.add_parser("organize", help="Classify and organize files in a folder")
    org.add_argument("path", help="Target directory path")
    org.add_argument("--apply", action="store_true", help="Execute file moves (defaults to dry-run)")

    sub.add_parser("inspect", help="Collect OS, CPU, and storage telemetry")

    summ = sub.add_parser("summarize", help="Summarize a text or log file")
    summ.add_argument("file", help="Path to text/markdown/log file")
    summ.add_argument("--sentences", type=int, default=3, help="Number of summary sentences")

    hist = sub.add_parser("history", help="Show recent automation runs from SQLite")
    hist.add_argument("--limit", type=int, default=10, help="Number of records")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    db = AuditDatabase(args.db) if args.db else AuditDatabase()

    if args.command == "organize":
        actions = organize_directory(args.path, dry_run=not args.apply)
        db.log_run(
            task_type="organize",
            items_processed=len(actions),
            status="APPLIED" if args.apply else "DRY_RUN",
            target_path=str(Path(args.path).resolve()),
        )
        print(json.dumps(actions, indent=2))
        return 0

    if args.command == "inspect":
        telemetry = collect_system_telemetry()
        db.log_snapshot(
            os_name=f"{telemetry['os']} {telemetry['os_release']}",
            cpu_count=telemetry["cpu_cores"],
            disk_total_gb=telemetry["disk_total_gb"],
            disk_free_gb=telemetry["disk_free_gb"],
            disk_used_pct=telemetry["disk_used_pct"],
        )
        db.log_run(task_type="inspect", items_processed=1, status="OK", metadata=telemetry)
        print(json.dumps(telemetry, indent=2))
        return 0

    if args.command == "summarize":
        content = Path(args.file).read_text(encoding="utf-8")
        result = summarize_text(content, max_sentences=args.sentences)
        db.log_run(
            task_type="summarize",
            items_processed=int(result["sentence_count"]),
            status="OK",
            target_path=str(Path(args.file).resolve()),
            metadata={"keywords": result["keywords"]},
        )
        print(json.dumps(result, indent=2))
        return 0

    if args.command == "history":
        print(json.dumps(db.fetch_recent_runs(limit=args.limit), indent=2))
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
