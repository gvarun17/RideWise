# Backlog

The backlog lives in **GitHub issues**, one milestone per phase. This file explains how it is organised.

## Labels
| Label | Meaning |
|---|---|
| `phase-0` … `phase-8` | Phase the issue belongs to |
| `P0` | Do first in the phase (blocks others) |
| `P1` | Needed for the phase exit criteria |
| `P2` | Stretch; skip if short on time |
| `type: task / feature / spike / test / infra / security / docs` | Kind of work |
| `component: C1` … `C16` | Component from the [architecture](../03-technical/architecture-hld.md) |

## Issue format
Each issue has: **Goal**, **You learn**, **Tasks** (checklist), **Acceptance criteria**, **Depends on**, **Docs**. Issue 1 is a full step-by-step guide; the rest are short and get expanded when you start them.

## Order
Work issues in number order within a phase unless the dependency line says otherwise. P2 issues can be skipped without blocking the phase.

## Adding issues
Bugs found by evals: new issue with label `bug` and the phase you're in, plus a new golden question.
