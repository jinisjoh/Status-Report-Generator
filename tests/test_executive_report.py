"""Tests for the weekly executive report."""

from pathlib import Path

import pandas as pd
import pytest

import executive_report as er
import generate_report as gr

ROOT = Path(__file__).resolve().parent.parent
AS_OF = pd.Timestamp("2026-12-13")


@pytest.fixture
def program(monkeypatch):
    monkeypatch.chdir(ROOT)
    config = gr.load_config(ROOT / er.CONFIG_PATH)
    return config, er.load_program(config)


def test_sample_program_is_yellow_with_reasons(program):
    _, data = program
    status, reasons = er.overall_status(data, AS_OF)
    assert status == "Yellow"
    assert any("M-05" in reason for reason in reasons)
    assert any("LT-108" in reason for reason in reasons)


def test_off_track_milestone_turns_the_program_red(program):
    _, data = program
    data["milestones"].loc[data["milestones"]["milestone_id"] == "M-05", "status"] = "Off Track"
    assert er.overall_status(data, AS_OF)[0] == "Red"


def test_program_with_nothing_wrong_is_green(program):
    _, data = program
    data["milestones"]["status"] = "Done"
    data["tasks"]["status"] = "Done"
    data["risks"]["status"] = "Closed"
    assert er.overall_status(data, AS_OF)[0] == "Green"


def test_report_has_every_leadership_section(program):
    config, data = program
    report = er.build_report(data, config)
    for heading in ["Executive Summary", "Completed Milestones", "Upcoming Deliverables",
                    "Major Risks and Blockers", "Key Decisions", "Support Needed",
                    "Release Readiness"]:
        assert f"## {heading}" in report


def test_report_leaves_out_closed_risks_and_old_decisions(program):
    config, data = program
    report = er.build_report(data, config)
    assert "| R-05 |" not in report
    assert "Support Linux only" not in report


def test_upcoming_items_are_sorted_by_date(program):
    _, data = program
    dates = [item[3] for item in er.upcoming_items(data, AS_OF, 14)]
    assert dates == sorted(dates)
    assert all("2026-12-13" < date <= "2026-12-27" for date in dates)


@pytest.mark.parametrize("row, message", [
    ("RR-01,Docs,Sam,Passed,x", "unknown status"),
    ("RR-01,Docs,Sam,,x", "unknown status"),
])
def test_status_typos_are_rejected(tmp_path, row, message):
    path = tmp_path / "readiness.csv"
    path.write_text(f"criterion_id,criterion,owner,status,evidence\n{row}\n")
    with pytest.raises(SystemExit, match=message):
        er.load_table("readiness", path)


def test_missing_date_is_reported_with_its_line(tmp_path):
    path = tmp_path / "tasks.csv"
    path.write_text("task_id,title,owner,status,priority,due_date,notes\n"
                    "T-1,Test,Sam,Done,High,,\n")
    with pytest.raises(SystemExit, match=r"line\(s\) \[2\]"):
        er.load_table("tasks", path)
