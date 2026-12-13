"""Weekly executive report for a software program.

Reads tasks, milestones, risks, decisions and release criteria (CSV) plus
settings (YAML), checks the data, and writes a one-file Markdown report.

Run it with:  python executive_report.py
"""

from pathlib import Path
import sys

import pandas as pd

import generate_report as gr

CONFIG_PATH = Path("config_ai_program.yaml")

# For each input file: the columns it needs, its date column, and the allowed
# values for columns where a typo would silently change the report.
TABLES = {
    "tasks": {
        "columns": gr.REQUIRED_COLUMNS,
        "date": "due_date",
        "allowed": {"status": ["Done", "In Progress", "Blocked", "Not Started"]},
    },
    "milestones": {
        "columns": ["milestone_id", "name", "owner", "due_date", "status", "depends_on"],
        "date": "due_date",
        "allowed": {"status": ["Done", "On Track", "At Risk", "Off Track", "Not Started"]},
    },
    "risks": {
        "columns": ["risk_id", "type", "description", "owner", "likelihood", "impact",
                    "status", "due_date", "mitigation", "support_needed"],
        "date": "due_date",
        "allowed": {"type": ["Risk", "Blocker"], "status": ["Open", "Closed"],
                    "likelihood": ["1", "2", "3"], "impact": ["1", "2", "3"]},
    },
    "decisions": {
        "columns": ["decision_id", "date", "decision", "owner", "rationale"],
        "date": "date",
        "allowed": {},
    },
    "readiness": {
        "columns": ["criterion_id", "criterion", "owner", "status", "evidence"],
        "date": None,
        "allowed": {"status": ["Pass", "Fail", "Not Run"]},
    },
}

HIGH_RISK_SCORE = 6  # likelihood x impact, each rated 1 to 3


def load_table(name, path):
    """Read one CSV and stop with a clear message if the data is wrong."""
    rules = TABLES[name]
    table = pd.read_csv(path, dtype=str, keep_default_na=False)
    table = table.apply(lambda column: column.str.strip())

    missing = [col for col in rules["columns"] if col not in table.columns]
    if missing:
        sys.exit(f"Error: {path} is missing these columns: {missing}")

    for column, allowed in rules["allowed"].items():
        bad = sorted(set(table[column]) - set(allowed))
        if bad:
            sys.exit(f"Error: {path} has unknown {column} values {bad}. Use one of {allowed}.")

    date_column = rules["date"]
    if date_column:
        parsed = pd.to_datetime(table[date_column], format="%Y-%m-%d", errors="coerce")
        if parsed.isna().any():
            rows = [int(i) + 2 for i in table.index[parsed.isna()]]  # +2: header row
            sys.exit(f"Error: {path} needs a YYYY-MM-DD {date_column} on line(s) {rows}.")
        table[date_column] = parsed

    if name == "risks":
        table["score"] = table["likelihood"].astype(int) * table["impact"].astype(int)
    return table


def load_program(config):
    """Load all five input files."""
    return {name: load_table(name, config[f"{name}_csv"]) for name in TABLES}


def overall_status(data, as_of):
    """Return (Green, Yellow or Red) and the reasons for it.

    Red:    a milestone is Off Track or past due, or a high-impact blocker is past due.
    Yellow: a milestone is At Risk, a task is overdue, or an open item scores 6+.
    Green:  none of the above.
    """
    milestones, risks, tasks = data["milestones"], data["risks"], data["tasks"]
    not_done = milestones[milestones["status"] != "Done"]
    open_risks = risks[risks["status"] == "Open"]

    red = []
    for row in not_done.itertuples():
        if row.status == "Off Track" or row.due_date < as_of:
            red.append(f"Milestone {row.milestone_id} ({row.name}) is off track or past due")
    for row in open_risks.itertuples():
        if row.type == "Blocker" and row.impact == "3" and row.due_date < as_of:
            red.append(f"High-impact blocker {row.risk_id} is past due")
    if red:
        return "Red", red

    yellow = []
    for row in not_done[not_done["status"] == "At Risk"].itertuples():
        yellow.append(f"Milestone {row.milestone_id} ({row.name}) is at risk")
    overdue = [r.task_id for r in tasks.itertuples() if gr.is_overdue(r, as_of, "Done")]
    if overdue:
        yellow.append(f"Overdue tasks: {', '.join(overdue)}")
    high = open_risks[open_risks["score"] >= HIGH_RISK_SCORE]
    if not high.empty:
        yellow.append(f"High-scoring open risks or blockers: {', '.join(high['risk_id'])}")
    if yellow:
        return "Yellow", yellow

    return "Green", ["No milestones at risk, overdue tasks or high-scoring risks"]


def markdown_table(headers, rows, empty="_None._"):
    """Build a Markdown table as a list of lines."""
    if not rows:
        return [empty, ""]
    clean = lambda value: str(value).replace("|", "\\|")
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join("---" for _ in headers) + " |",
    ]
    lines += ["| " + " | ".join(clean(v) for v in row) + " |" for row in rows]
    lines.append("")
    return lines


def upcoming_items(data, as_of, days):
    """Unfinished milestones and tasks due after the cut-off, within `days`."""
    end = as_of + pd.Timedelta(days=days)
    items = []
    for table, id_col, name_col in (("milestones", "milestone_id", "name"),
                                    ("tasks", "task_id", "title")):
        frame = data[table]
        due_soon = frame[(frame["status"] != "Done")
                         & (frame["due_date"] > as_of) & (frame["due_date"] <= end)]
        for row in due_soon.to_dict("records"):
            items.append((row["due_date"], row[id_col], row[name_col], row["owner"], row["status"]))
    return [(i, name, owner, f"{due:%Y-%m-%d}", status)
            for due, i, name, owner, status in sorted(items)]


def build_report(data, config):
    """Put the executive report together as one Markdown string."""
    as_of = pd.Timestamp(config["week_end"])
    days = config["lookahead_days"]
    status, reasons = overall_status(data, as_of)

    tasks, milestones = data["tasks"], data["milestones"]
    readiness, decisions = data["readiness"], data["decisions"]
    open_risks = data["risks"][data["risks"]["status"] == "Open"]
    open_risks = open_risks.sort_values(["score", "risk_id"], ascending=[False, True])

    done_tasks = int((tasks["status"] == "Done").sum())
    done_milestones = milestones[milestones["status"] == "Done"]
    passed = int((readiness["status"] == "Pass").sum())
    percent = round(100 * done_tasks / len(tasks)) if len(tasks) else 0

    lines = [
        f"# Weekly Executive Report: {config['project_name']} (week ending {config['week_end']})",
        "",
        f"**Week:** {config['week_start']} to {config['week_end']}  ",
        f"**Prepared by:** {config['program_manager']}  ",
        "**Data:** Fictional sample program",
        "",
        "## Executive Summary",
        "",
        f"**Overall status: {status}**",
        "",
    ]
    lines += [f"- {reason}" for reason in reasons]
    lines.append("")
    lines += markdown_table(["Measure", "Result"], [
        ("Tasks complete", f"{done_tasks} of {len(tasks)} ({percent}%)"),
        ("Milestones complete", f"{len(done_milestones)} of {len(milestones)}"),
        ("Release criteria passed", f"{passed} of {len(readiness)}"),
        ("Open risks and blockers", len(open_risks)),
    ])

    lines += ["## Completed Milestones", ""]
    lines += markdown_table(["ID", "Milestone", "Owner", "Due"], [
        (r.milestone_id, r.name, r.owner, f"{r.due_date:%Y-%m-%d}")
        for r in done_milestones.itertuples()])

    lines += [f"## Upcoming Deliverables (next {days} days)", ""]
    lines += markdown_table(["ID", "Deliverable", "Owner", "Due", "Status"],
                            upcoming_items(data, as_of, days))

    lines += ["## Major Risks and Blockers", ""]
    lines += markdown_table(["ID", "Type", "Description", "Owner", "Score", "Mitigation", "Due"], [
        (r.risk_id, r.type, r.description, r.owner, r.score, r.mitigation, f"{r.due_date:%Y-%m-%d}")
        for r in open_risks.itertuples()])

    start = as_of - pd.Timedelta(days=config["lookback_days"])
    recent = decisions[(decisions["date"] > start) & (decisions["date"] <= as_of)]
    lines += ["## Key Decisions", ""]
    lines += markdown_table(["Date", "Decision", "Owner", "Why"], [
        (f"{r.date:%Y-%m-%d}", r.decision, r.owner, r.rationale) for r in recent.itertuples()])

    lines += ["## Support Needed", ""]
    asks = [f"- **{r.risk_id}** {r.support_needed} (contact: {r.owner})"
            for r in open_risks.itertuples() if r.support_needed]
    lines += (asks or ["_None this week._"]) + [""]

    lines += ["## Blocked and Overdue Tasks", ""]
    attention = [gr.format_task(r, as_of, "Done", "Note") for r in tasks.itertuples()
                 if r.status == "Blocked" or gr.is_overdue(r, as_of, "Done")]
    lines += (attention or ["_None this week._"]) + [""]

    lines += ["## Release Readiness", ""]
    lines += markdown_table(["ID", "Criterion", "Owner", "Result", "Evidence"], [
        (r.criterion_id, r.criterion, r.owner, r.status, r.evidence) for r in readiness.itertuples()])

    return "\n".join(lines)


def main():
    config = gr.load_config(CONFIG_PATH)
    report = build_report(load_program(config), config)

    output_dir = Path(config["output_dir"])
    output_dir.mkdir(exist_ok=True)
    output_file = output_dir / f"executive_report_{config['week_end']}.md"
    output_file.write_text(report, encoding="utf-8")

    print(f"Report written to {output_file}")


if __name__ == "__main__":
    main()
