# Plan format

`plan-write` creates these files and `plan-execute` works from them alone. A reader has no other context, so a plan never says "as discussed".

## Folder

```
<main checkout>/.plans/<plan-name>/
  PLAN.md
  tickets/01-<slug>.md, 02-<slug>.md, …
```

- **Main checkout**: the first entry of `git worktree list --porcelain`, also when the session runs in another worktree. Agents read the plan by its absolute path, because other worktrees do not contain it.
- **Plan name**: short, lowercase, with hyphens.
- **Hidden from git**: add `/.plans/` to `info/exclude` in the folder that `git rev-parse --git-common-dir` prints, if it is not there. Commit the plan only if the user asks.
- Create and change plan files with the Write and Edit tools.

## PLAN.md

```markdown
# <Plan title>

Status: draft | approved | running | done
Step: <last completed plan-write step>

## Goal
What works when this is done, and how the user sees it.

## Out of scope

## Commands
Setup of a new worktree, tests, lint, build. The exact commands, with their result before the work started.

## Rules
Project rules that every ticket must follow: conventions, commit format. Point to files instead of copying them.

## Shared files
Files that only the coordinator changes, and what each ticket must report for them.

## Decisions
- **<Decision>**: <answer>. Why: <reason>.

## Assumptions
- <assumption, and what changes if it is wrong>

## Findings
Facts from the survey and the trials that a ticket depends on, with file references.

## Accepted risks

## Open questions
Empty before approval.

## Tickets
| Ticket | Blocked by |
|---|---|

Largest number at the same time: <n>

## Progress
Written by plan-execute: target branch, BASE, TIP.
```

## Ticket

```markdown
# <NN>: <Title>

Status: open | running | stopped | landed | dropped
Blocked by: <NN Title, …> or nothing

## Result
What works after this ticket, seen from outside.

## Interfaces
- Uses: <exact signature, type, format or path> (from ticket <NN>, or existing)
- Provides: <the same precision>

## Files
- Creates: …
- Changes: …

## Decisions
The decisions and findings from PLAN.md that this ticket needs, each in one line with its reason.

## Done when
- [ ] <command and expected result, or an exact observation>

## Log
Written during the work: START commit, local decisions, lines for shared files, surprises with their options and answers.
```

State interfaces exactly and leave the code inside them to the implementer. Include a snippet only when it states a decision more exactly than a sentence, such as a type or a schema.
