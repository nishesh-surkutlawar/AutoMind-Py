<div align="center">

<img src="./assets/logo.svg" alt="AutoMind-Py Logo" width="100%" />

<br/><br/>

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-Audit%20DB-003B57?style=for-the-badge&logo=sqlite&logoColor=white)
![CLI](https://img.shields.io/badge/Interface-Modular%20CLI-8B5CF6?style=for-the-badge&logo=gnubash&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-10B981?style=for-the-badge)

</div>

---

## Overview

**AutoMind-Py** is a zero-dependency Python automation and diagnostics toolkit built to combine **AI-inspired text summarization**, **smart rule-based file organization**, **hardware/OS telemetry**, and **SQLite audit persistence** in a clean, testable CLI package.

### Key Features

- **Smart File Organizer (`organize`)**: Categorizes files (`Documents`, `Code`, `Images`, `Archives`, `Media`, `Misc`) with safe **dry-run previews** before moving files.
- **Hardware & OS Telemetry (`inspect`)**: Reports OS release, CPU cores, Python runtime, and disk utilization thresholds (`HEALTHY` / `WARNING`).
- **Extractive Text & Log Summarizer (`summarize`)**: Scores sentences by term-frequency density and extracts top keywords from logs, notes, or reports.
- **SQLite Audit Trail (`history`)**: Logs every automation job and hardware snapshot into a relational SQLite database.

---

## System Architecture Diagram

```mermaid
flowchart TD
    User["User / Scheduler"] --> CLI["automind/cli.py\n(Argument Parser & Dispatcher)"]
    CLI --> Org["automind/organizer.py\n(File Classification Engine)"]
    CLI --> Mon["automind/sys_monitor.py\n(OS, CPU & Disk Telemetry)"]
    CLI --> Sum["automind/ai_summarizer.py\n(Extractive Summarizer & Keywords)"]
    Org --> DB["automind/db.py\n(SQLite Audit Layer)"]
    Mon --> DB
    Sum --> DB
    DB --> Store[("automind_audit.db")]
```

## SQLite Database ER Diagram

```mermaid
erDiagram
    AUTOMATION_RUNS {
        int id PK
        text task_type
        text target_path
        int items_processed
        text status
        text metadata_json
        text created_at
    }
    SYSTEM_SNAPSHOTS {
        int id PK
        text os_name
        int cpu_count
        real disk_total_gb
        real disk_free_gb
        real disk_used_pct
        text captured_at
    }
```

---

## Tech Stack

| Component | Technology | Purpose |
| :--- | :--- | :--- |
| **Core Runtime** | Python 3.10+ (Standard Library) | Zero external dependencies, portable across Windows/Linux/macOS |
| **Database** | SQLite 3 (`sqlite3`) | Relational storage for run history and system snapshots |
| **Testing** | `unittest` | Automated verification for file moves, telemetry, summarization & SQL |

---

## Project Structure

```text
AutoMind-Py/
├── assets/
│   └── logo.svg
├── automind/
│   ├── __init__.py
│   ├── __main__.py
│   ├── ai_summarizer.py
│   ├── cli.py
│   ├── db.py
│   ├── organizer.py
│   └── sys_monitor.py
├── tests/
│   └── test_automind.py
├── .gitignore
├── LICENSE
└── README.md
```

---

## Quick Start

```bash
# 1. Clone the repository
git clone https://github.com/nishesh-surkutlawar/AutoMind-Py.git
cd AutoMind-Py

# 2. Preview folder organization (safe dry-run)
python -m automind organize ./sample_folder

# 3. Apply file organization
python -m automind organize ./sample_folder --apply

# 4. Inspect hardware & OS telemetry
python -m automind inspect

# 5. Summarize a log or text file
python -m automind summarize README.md --sentences 3

# 6. View SQLite audit history
python -m automind history --limit 10

# 7. Run unit tests
python -m unittest discover -s tests -v
```

---

## Reference Links

- [Python Standard Library Documentation](https://docs.python.org/3/library/index.html)
- [SQLite3 Python API Reference](https://docs.python.org/3/library/sqlite3.html)
- [PEP 8 — Style Guide for Python Code](https://peps.python.org/pep-0008/)
- [Mermaid Diagram Documentation](https://mermaid.js.org/)

---

## Author

**Nishesh Surkutlawar** — 3rd Year BCA @ MIT ACSC, Alandi, Pune  
[LinkedIn](https://www.linkedin.com/in/nishesh-surkutlawar-5a2535384) · [GitHub](https://github.com/nishesh-surkutlawar)
