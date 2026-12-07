"""Weekly status report generator.

Reads a task list (CSV) and settings (YAML), then writes a Markdown report
with completed, in-progress, and blocked items.

Run it with:  python generate_report.py
"""

from pathlib import Path
import sys

import pandas as pd
import yaml

CONFIG_PATH = Path("config.yaml")
REQUIRED_COLUMNS = ["task_id", "title", "owner", "status", "priority", "due_date", "notes"]

# Heading text for each section key used in config.yaml
SECTION_TITLES = {
    "completed": "Completed",
    "in_progress": "In Progress",
    "blocked": "Blocked",
    "not_started": "Not Started",
}


def load_config(path):
    """Read the YAML settings file and return it as a Python dictionary."""
    with open(path, "r", encoding="utf-8") as file:
        return yaml.safe_load(file)


def load_tasks(csv_path):
    """Read the task CSV into a table (DataFrame) and check it looks right."""
    tasks = pd.read_csv(csv_path, parse_dates=["due_date"])

    missing = [col for col in REQUIRED_COLUMNS if col not in tasks.columns]
    if missing:
        sys.exit(f"Error: {csv_path} is missing these columns: {missing}")

    tasks["notes"] = tasks["notes"].fillna("")
    return tasks


def is_overdue(row, as_of, done_label):
    """A task is overdue if its due date has passed and it is not done."""
    return row.due_date < as_of and row.status != done_label


def format_task(row, as_of, done_label, show_notes_label):
    """Turn one task row into one Markdown bullet line."""
    line = f"- **{row.task_id}** {row.title} ({row.owner}, due {row.due_date:%Y-%m-%d})"
    if is_overdue(row, as_of, done_label):
        line += " **OVERDUE**"
    if row.notes:
        line += f" - {show_notes_label}: {row.notes}"
    return line


def build_section(tasks, config, key, as_of):
    """Build the Markdown for one section, such as 'Blocked'."""
    status_label = config["status_labels"][key]
    done_label = config["status_labels"]["completed"]
    subset = tasks[tasks["status"] == status_label]

    note_label = "Blocker" if key == "blocked" else "Note"
    lines = [f"## {SECTION_TITLES[key]} ({len(subset)})", ""]

    if subset.empty:
        lines.append("_None this week._")
    else:
        for row in subset.itertuples():
            lines.append(format_task(row, as_of, done_label, note_label))
    lines.append("")
    return lines


def build_summary(tasks, config):
    """Build the count-by-status table and the percent complete."""
    labels = config["status_labels"]
    lines = ["## Summary", "", "| Status | Tasks |", "| --- | --- |"]
    for key, label in labels.items():
        count = int((tasks["status"] == label).sum())
        lines.append(f"| {label} | {count} |")

    total = len(tasks)
    done = int((tasks["status"] == labels["completed"]).sum())
    percent = round(100 * done / total) if total else 0
    lines += ["", f"**{done} of {total} tasks complete ({percent}%).**", ""]
    return lines


def build_report(tasks, config):
    """Put the whole report together as one Markdown string."""
    as_of = pd.Timestamp(config["week_end"])

    lines = [
        f"# Weekly Status Report: {config['project_name']}",
        "",
        f"**Week:** {config['week_start']} to {config['week_end']}  ",
        f"**Prepared by:** {config['program_manager']}",
        "",
    ]
    lines += build_summary(tasks, config)
    for key in config["sections"]:
        lines += build_section(tasks, config, key, as_of)

    return "\n".join(lines)


def main():
    config = load_config(CONFIG_PATH)
    tasks = load_tasks(config["input_csv"])
    report = build_report(tasks, config)

    output_dir = Path(config["output_dir"])
    output_dir.mkdir(exist_ok=True)
    output_file = output_dir / f"status_report_{config['week_end']}.md"
    output_file.write_text(report, encoding="utf-8")

    print(f"Report written to {output_file}")


if __name__ == "__main__":
    main()
