"""Hardware, OS, and storage diagnostics using Python standard library."""

from __future__ import annotations

import os
import platform
import shutil
from pathlib import Path
from typing import Any


def collect_system_telemetry(path: Path | str = ".") -> dict[str, Any]:
    """Return cross-platform OS, CPU, Python runtime, and disk health metrics."""
    usage = shutil.disk_usage(Path(path).resolve())
    total_gb = round(usage.total / (1024**3), 2)
    free_gb = round(usage.free / (1024**3), 2)
    used_pct = round(((usage.total - usage.free) / usage.total) * 100, 2) if usage.total else 0.0

    return {
        "os": platform.system(),
        "os_release": platform.release(),
        "architecture": platform.machine(),
        "python_version": platform.python_version(),
        "cpu_cores": os.cpu_count() or 1,
        "disk_total_gb": total_gb,
        "disk_free_gb": free_gb,
        "disk_used_pct": used_pct,
        "storage_status": "HEALTHY" if used_pct < 85.0 else "WARNING",
    }
