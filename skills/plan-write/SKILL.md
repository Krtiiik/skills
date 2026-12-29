---
name: plan-write
description: Plan a large piece of work in one intensive session - survey, trials, grilling rounds, cold read - and write it as tickets that agents can implement in parallel.
disable-model-invocation: true
---

Turn a large idea into a **plan**: a folder of decisions and tickets, complete enough that agents who never saw this session can implement it in parallel without guessing. The argument is the idea, or the name of an unfinished plan.

Implementation surprises come from things nobody asked about. So your main work here is to find them now, while a change costs one sentence. This session produces the plan only; `plan-execute` implements it.

Read [reference/plan-format.md](reference/plan-format.md) before step 1. It defines the plan folder, `PLAN.md` and the ticket file.

## Asking the user

Start the `krtiiik:grilling` skill once per session, before the first question, and ask every question through its rounds. Two changes to its flow:

- When its frontier is empty, do not write the summary round. Continue with the next step here. Later steps bring new questions, which are new rounds.
- After each round, save the answers and their reasons to `PLAN.md` before you write the next round, so that a new session can continue the plan. When a step is done, write its number to `Step`.

Facts are yours to find; decisions are the user's. "You decide" answers go under Assumptions.

## 1. Goal

If the argument names an existing plan, or a plan with status `draft` matches the idea, read it and continue from the first step it has not completed.

Otherwise create the plan folder, look quickly at the project, and use the first round to settle: what works when this is done, how the user will see that it works, and what is out of scope.

If the work is clearly one or two tickets, say so and offer to do it directly instead.

Done when `PLAN.md` has a goal, a done-check and an out-of-scope list from the user.

## 2. Survey

Send sub-agents in parallel, one per area that the goal touches, plus one for the project's rules. Each reports, with file references:

- **Area**: what exists, its interfaces and who uses them, the conventions to follow, the tests that cover it, and everything that conflicts with the goal.
- **Rules**: `CLAUDE.md` and the docs it names, commit and changelog rules, CI, and the commands for setup, tests, lint and build.

Run the setup and check commands yourself once. Record the exact commands and their result now: a test that already fails must be known before the work starts.

If the project has no tests for the work, ask the user: a test setup in the foundation ticket, or another check.

Done when each area has a survey, and each command in `PLAN.md` has been run.

## 3. Decide

Grill until each decision is settled. Survey a new area when an answer opens one.

When a decision depends on something nobody has verified (a library can do it, it is fast enough, the data has that shape), run a **trial**: the smallest throwaway code that answers it, outside the project. Record the finding in `PLAN.md`, not the code. Ask first if a trial needs an account, money, or a write to an outside service.

Keep a question that you cannot phrase yet under Open questions. When its time comes, ask it or remove it.

Done when Open questions is empty and no decision rests on an unverified claim.

## 4. Failure review

Assume the work is finished and it failed. List the causes, at least one candidate for each of these, or the reason it does not apply:

- existing data, users and callers of what changes
- errors, empty input, limits, and two things at the same time
- outside services, versions, platforms, permissions and secrets
- the order of the work: a part that needs something not built yet
- what is hard to undo
- a wish in the original idea that no decision covers

Each cause becomes a decision (ask it), a line in a ticket, or a risk that the user accepts. Done when none is left without one of the three.

## 5. Tickets

Cut the work:

1. **Foundation**: one small ticket, or a few, with everything that later tickets share: interfaces, types, file formats, dependencies, and registration points such as routes or exports. It leaves the project working. Leave it out if nothing is shared.
2. **Features**: each delivers one result that can be checked alone, through all the layers it needs, and fits one agent session.
3. **Integration**: only if something can be checked only when the features are together.

A change that touches the whole codebase, such as a rename, does not fit a feature ticket. Add the new form in the foundation, move the callers in one ticket per folder, and remove the old form in a last ticket.

Then make the plan wide:

- **Blocked by** lists only tickets whose result this one uses. Question every entry: can an interface in the foundation remove it?
- Two tickets that can run at the same time have no file in common. For each such pair, compare the Files lists. If they overlap, move the shared part to the foundation, change the cut, or add a blocker.
- Files that each ticket would change because of a project rule (changelog, docs, lists) are **shared files** in `PLAN.md`. Tickets do not change them: agents report their lines, and the coordinator writes them.

Done when each decision appears in the ticket that needs it, each interface used is provided by a blocker or exists today, each ticket has a check that an agent can run, and no parallel pair shares a file.

## 6. Cold read

Start one fresh sub-agent per ticket, in parallel. Give it only the paths of the ticket and `PLAN.md`, and this task:

> You will implement this ticket. Do not write code. Read the ticket, the plan and the code it touches. List each thing that you would have to guess, each statement that does not match the code, and each file that you would change that is not listed. For each guess, say what depends on it.

Do not explain the ticket to it: what you would explain is what the ticket lacks.

- The answer is a fact: find it and correct the ticket.
- The answer is a decision: ask the user in a new round.
- The answer changes nothing outside the ticket: leave it to the implementer.

Read each changed ticket again with a new agent. Done when a read of each ticket gives only guesses of the last kind.

## 7. Approval

Write the grilling summary round. Before its `summary` block, show the ticket graph as a Mermaid diagram, a table of the tickets (result, blocked by), and the largest number that can run at the same time. List all decisions, assumptions and accepted risks. Comments go back to the step they concern, then a new summary.

After approval, set the plan status to `approved`, stop the grilling server, and end with the command for a **new session**:

```
/krtiiik:plan-execute <plan-name>
```
