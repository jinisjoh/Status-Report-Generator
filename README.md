# AI Software Program Operations and Reporting System

[![Tests](https://github.com/jinisjoh/Status-Report-Generator/actions/workflows/tests.yml/badge.svg)](https://github.com/jinisjoh/Status-Report-Generator/actions/workflows/tests.yml)

A small technical program management (TPM) system: program data in CSV and YAML, Python that checks it and writes a leadership report, and page content for a five-page Confluence knowledge hub.

> Personal portfolio project. The program, people and numbers are fictional. It is not affiliated with or endorsed by NVIDIA or any other company.

## How it fits together

```mermaid
flowchart LR
    A[CSV + YAML<br/>tasks, milestones, risks,<br/>decisions, release criteria] --> B[executive_report.py<br/>validate and summarize]
    B --> C[Markdown report]
    C -->|paste, or publish_to_confluence.py| D[Confluence TPM Central Hub]
    E[pytest + GitHub Actions] -.tests.-> B
```

## Why I built it

I wanted to practice the work of an AI operations TPM, using the NVIDIA AI Operations TPM internship description as a guide.

| TPM responsibility | What is in this repository |
| --- | --- |
| Central PMO hub | [TPM Central Hub](confluence/sample-pages/01_tpm_central_hub.md) |
| Standard operating model | [Operating model and SOPs](confluence/sample-pages/02_operating_model_sops.md): cadence, RACI, health rules, escalation |
| TPM onboarding | [New TPM onboarding guide](confluence/sample-pages/03_new_tpm_onboarding.md) |
| Release health and predictability | [Health and risk tracker](confluence/sample-pages/04_program_health_risk_tracker.md): dependencies, scored risks, release criteria |
| Leadership reporting | [Weekly management report](confluence/sample-pages/05_weekly_management_report.md), generated from data |
| Reporting automation | [executive_report.py](executive_report.py) and [publish_to_confluence.py](publish_to_confluence.py) |

Blank versions of all five pages are in [confluence/templates](confluence/templates).

## Quick start

```bash
pip install -r requirements.txt pytest
python executive_report.py      # leadership report for the sample AI program
python generate_report.py       # simple task status report
python -m pytest                # run the tests
python publish_to_confluence.py reports/executive_report_2026-12-13.md   # preview only
```

To set up Confluence and publish for real, follow the [setup guide](docs/setup_guide.md).

## Sample result

For the week ending 2026-12-13, the sample program is **Yellow**:

- The performance benchmark milestone is at risk.
- Two tasks are overdue.
- Three open risks or blockers score 6 or higher.

See the [full report](reports/executive_report_2026-12-13.md).

## Design choices

- **Health status follows written rules**, so two people reading the same data get the same answer.
- **Bad data stops the run.** A missing column, a blank date or a misspelled status produces an error instead of a misleading report.
- **Publishing is preview-first.** Nothing is sent without `--publish`, the token is never stored in a file, and it is only sent to Atlassian addresses over HTTPS.
- **Same title, same page.** Running again in the same week updates the page instead of creating a duplicate.

## Limitations

- Data is entered in CSV files. There is no live Jira connection.
- The publisher's Markdown conversion covers only what these reports use.
- Automated publisher tests use a simulated Confluence server.

## Repository layout

| Path | Contents |
| --- | --- |
| `data/ai_program/` | Sample data for the AI software program |
| `config_ai_program.yaml` | Settings for the executive report |
| `data/tasks.csv`, `config.yaml` | Data and settings for the simple status report |
| `confluence/` | Blank templates and filled sample pages |
| `docs/` | Setup guide and screenshots |
| `tests/` | pytest tests, run by GitHub Actions on every push and pull request |

<!-- After you build the space, remove these comment marks and add your screenshots.
## Screenshots

![TPM Central Hub](docs/screenshots/01_central_hub.png)
![Onboarding checklist](docs/screenshots/02_onboarding.png)
![Risk tracker](docs/screenshots/03_risk_tracker.png)
![Weekly management report](docs/screenshots/04_weekly_report.png)
-->

## Author

Seojin (Jini) Oh, Industrial Engineering student (Data Science minor) at Arizona State University.
