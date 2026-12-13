"""Tests for the weekly status report generator.

Run from the project folder with:  python -m pytest
"""

from pathlib import Path
from types import SimpleNamespace

import pandas as pd
import pytest

import generate_report as gr

ROOT = Path(__file__).resolve().parent.parent
AS_OF = pd.Timestamp("2026-12-13")

CONFIG = {
    "status_labels": {
        "completed": "Done",
        "in_progress": "In Progress",
        "blocked": "Blocked",
        "not_started": "Not Started",
    }
}


def make_task(**changes):
    """Build one fake task row. Pass only the fields a test cares about."""
    task = {
        "task_id": "T-001",
        "title": "Write the guide",
        "owner": "Priya",
        "status": "In Progress",
        "due_date": pd.Timestamp("2026-12-10"),
        "notes": "",
    }
    task.update(changes)
    return SimpleNamespace(**task)


def sample_data():
    """Load the sample config and tasks that ship with the project."""
    config = gr.load_config(ROOT / "config.yaml")
    tasks = gr.load_tasks(ROOT / config["input_csv"])
    return config, tasks


# --- Overdue rule ---------------------------------------------------------

@pytest.mark.parametrize(
    "due_date, status, expected",
    [
        ("2026-12-10", "In Progress", True),   # late and not done
        ("2026-12-10", "Done", False),         # late but finished
        ("2026-12-13", "In Progress", False),  # due on the cut-off day
        ("2026-12-20", "Blocked", False),      # not due yet
    ],
)
def test_is_overdue(due_date, status, expected):
    task = make_task(due_date=pd.Timestamp(due_date), status=status)
    assert gr.is_overdue(task, AS_OF, "Done") == expected


# --- One report line ------------------------------------------------------

def test_format_task_shows_overdue_flag_and_blocker_note():
    task = make_task(status="Blocked", notes="Waiting on IT")
    line = gr.format_task(task, AS_OF, "Done", "Blocker")
    assert line == (
        "- **T-001** Write the guide (Priya, due 2026-12-10)"
        " **OVERDUE** - Blocker: Waiting on IT"
    )


def test_format_task_leaves_out_empty_note():
    task = make_task(due_date=pd.Timestamp("2026-12-20"))
    line = gr.format_task(task, AS_OF, "Done", "Note")
    assert line == "- **T-001** Write the guide (Priya, due 2026-12-20)"


# --- Input checks ---------------------------------------------------------

def test_load_tasks_stops_when_a_column_is_missing(tmp_path):
    bad_file = tmp_path / "tasks.csv"
    bad_file.write_text(
        "task_id,title,status,priority,due_date,notes\n"
        "T-001,Test,Done,High,2026-12-01,\n"
    )
    with pytest.raises(SystemExit, match="owner"):
        gr.load_tasks(bad_file)


def test_load_tasks_turns_blank_notes_into_empty_text(tmp_path):
    csv_file = tmp_path / "tasks.csv"
    csv_file.write_text(
        "task_id,title,owner,status,priority,due_date,notes\n"
        "T-001,Test,Sam,Done,High,2026-12-01,\n"
    )
    tasks = gr.load_tasks(csv_file)
    assert tasks.loc[0, "notes"] == ""


# --- Summary and sections -------------------------------------------------

def test_summary_counts_and_percent_for_sample_data():
    config, tasks = sample_data()
    summary = "\n".join(gr.build_summary(tasks, config))
    assert "| Done | 3 |" in summary
    assert "| Blocked | 2 |" in summary
    assert "**3 of 12 tasks complete (25%).**" in summary


def test_summary_handles_an_empty_task_list():
    tasks = pd.DataFrame(columns=gr.REQUIRED_COLUMNS)
    summary = "\n".join(gr.build_summary(tasks, CONFIG))
    assert "**0 of 0 tasks complete (0%).**" in summary


def test_empty_section_says_none():
    tasks = pd.DataFrame(columns=gr.REQUIRED_COLUMNS)
    section = gr.build_section(tasks, CONFIG, "blocked", AS_OF)
    assert "## Blocked (0)" in section
    assert "_None this week._" in section


# --- Whole program --------------------------------------------------------

def test_main_writes_the_report_file(tmp_path, monkeypatch):
    config, _ = sample_data()
    (tmp_path / "data").mkdir()
    for name in ["config.yaml", config["input_csv"]]:
        (tmp_path / name).write_text(
            (ROOT / name).read_text(encoding="utf-8"), encoding="utf-8"
        )
    monkeypatch.chdir(tmp_path)

    gr.main()

    report = tmp_path / "reports" / f"status_report_{config['week_end']}.md"
    text = report.read_text(encoding="utf-8")
    assert "# Weekly Status Report: Workflow Automation Pilot" in text
    assert "## Blocked (2)" in text
    assert "**OVERDUE**" in text
