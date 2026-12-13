# TPM Operating Model and SOPs

> Sample content for a fictional program.

## Program Kickoff Process

1. Confirm the goal, success metrics and sponsor.
2. Name one owner for each area.
3. Agree on scope, and write down what is out of scope.
4. Set milestones and note which depend on others.
5. Open the risk log.
6. Hold the kickoff meeting and publish the notes to this space.

## Weekly Meeting Cadence

| Meeting | When | Who | Output |
| --- | --- | --- | --- |
| Program sync (30 min) | Monday | All area owners | Updated tasks and owners |
| Risk review (30 min) | Wednesday | Program manager, affected owners | Updated risk log |
| Report publishing | Friday | Program manager | Weekly Management Report |
| Leadership review (30 min) | Every other Friday | Program manager, leads | Decisions and support |

## Roles and Responsibilities

R = does the work, A = accountable, C = consulted, I = informed.

| Activity | Program manager | Engineering lead | QA lead | Product owner |
| --- | --- | --- | --- | --- |
| Scope and priorities | R | C | I | A |
| Schedule and dependencies | A/R | C | C | I |
| Risk log | A/R | C | C | I |
| Release testing | I | C | A/R | I |
| Release decision | R | C | C | A |

## Reporting Procedures

1. Owners update their tasks, milestones and risks by Thursday.
2. The program manager updates the CSV files and the reporting week.
3. Run the report script. It stops if a column is missing, a date is blank or a status is misspelled.
4. Read the report, then publish it under the TPM Central Hub.

### Health rules

| Status | Meaning |
| --- | --- |
| Red | A milestone is off track or past due, or a high-impact blocker is past due |
| Yellow | A milestone is at risk, a task is overdue, or an open item scores 6 or more |
| Green | None of the above |

Risk score = likelihood (1 to 3) x impact (1 to 3).

## Escalation

Raise it the same day if a blocker threatens a milestone. State the problem, the effect, the options and the decision needed, with a date.

## Release Checklist

- Required version 1.0 features complete (owner: Devin)
- Unit tests pass in continuous integration (owner: Omar)
- Integration tests pass (owner: Priya)
- Performance meets the agreed target (owner: Marcus)
- Third-party license review complete (owner: Sofia)
- User documentation published (owner: Lena)
- Rollback plan reviewed (owner: Omar)
