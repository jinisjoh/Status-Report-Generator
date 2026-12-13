# Program Health and Risk Tracker

> Sample data for a fictional program, as of 2026-12-13.

## Overall Status: Yellow

- Milestone M-05 (Performance benchmark baseline) is at risk
- Overdue tasks: LT-108, LT-110
- High-scoring open risks or blockers: R-01, R-02, R-03

## Milestones and Dependencies

| ID | Milestone | Owner | Due | Status | Depends on |
| --- | --- | --- | --- | --- | --- |
| M-01 | Program kickoff | Sofia | 2026-11-02 | Done | None |
| M-02 | Requirements sign-off | Sofia | 2026-11-13 | Done | M-01 |
| M-03 | Architecture review | Devin | 2026-11-25 | Done | M-02 |
| M-04 | Core API feature complete | Devin | 2026-12-11 | Done | M-03 |
| M-05 | Performance benchmark baseline | Marcus | 2026-12-18 | At Risk | M-04 |
| M-06 | Code freeze | Devin | 2027-01-08 | On Track | M-05 |
| M-07 | Release candidate and QA sign-off | Priya | 2027-01-22 | Not Started | M-06 |
| M-08 | Version 1.0 general availability | Sofia | 2027-02-05 | Not Started | M-07 |

## Risks and Blockers

| ID | Type | Description | Owner | Score | Due | Status |
| --- | --- | --- | --- | --- | --- | --- |
| R-01 | Risk | Shared GPU capacity may delay the performance baseline | Marcus | 9 | 2026-12-16 | Open |
| R-02 | Blocker | Integration test runners fail intermittently | Omar | 6 | 2026-12-15 | Open |
| R-03 | Risk | Tokenizer library license review is still pending | Sofia | 6 | 2026-12-18 | Open |
| R-04 | Risk | Documentation may lag behind late API changes | Lena | 4 | 2027-01-08 | Open |
| R-05 | Risk | API requirements change after design review | Devin | 3 | 2026-12-04 | Closed |

## Release Readiness

| Criterion | Owner | Result | Evidence |
| --- | --- | --- | --- |
| Required version 1.0 features complete | Devin | Pass | Milestone M-04 closed |
| Unit tests pass in continuous integration | Omar | Pass | Latest main branch run |
| Integration tests pass | Priya | Fail | Intermittent runner failures (R-02) |
| Performance meets the agreed target | Marcus | Not Run | Baseline not yet recorded |
| Third-party license review complete | Sofia | Not Run | Waiting on legal (R-03) |
| User documentation published | Lena | Not Run | Drafts in review |
| Rollback plan reviewed | Omar | Not Run | Planned for release candidate week |
