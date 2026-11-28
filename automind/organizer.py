"""Smart rule-based file and directory organizer."""

from __future__ import annotations

import shutil
from pathlib import Path
from typing import Dict, List


CATEGORY_MAP: Dict[str, set[str]] = {
    "Documents": {".pdf", ".docx", ".doc", ".txt", ".md", ".pptx", ".xlsx", ".csv"},
    "Code": {".py", ".js", ".ts", ".html", ".css", ".sql", ".json", ".java", ".c", ".cpp"},
    "Images": {".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp"},
    "Archives": {".zip", ".tar", ".gz", ".rar", ".7z"},
    "Media": {".mp4", ".mp3", ".wav", ".mkv"},
}


def classify_extension(suffix: str) -> str:
    ext = suffix.lower()
    for category, extensions in CATEGORY_MAP.items():
        if ext in extensions:
            return category
    return "Misc"


def organize_directory(target_dir: Path | str, dry_run: bool = True) -> List[dict[str, str]]:
    """Classify and move top-level files into category subfolders.

    Returns a list of planned or executed move records.
    """
    root = Path(target_dir).resolve()
    if not root.is_dir():
        raise ValueError(f"Target path is not a directory: {root}")

    actions: List[dict[str, str]] = []
    for entry in sorted(root.iterdir()):
        if not entry.is_file() or entry.name.startswith("."):
            continue

        category = classify_extension(entry.suffix)
        dest_dir = root / category
        dest_path = dest_dir / entry.name

        if dest_path.exists():
            dest_path = dest_dir / f"{entry.stem}_copy{entry.suffix}"

        actions.append(
            {
                "file": entry.name,
                "category": category,
                "source": str(entry),
                "destination": str(dest_path),
                "mode": "dry-run" if dry_run else "moved",
            }
        )

        if not dry_run:
            dest_dir.mkdir(parents=True, exist_ok=True)
            shutil.move(str(entry), str(dest_path))

    return actions
