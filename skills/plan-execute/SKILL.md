---
name: plan-execute
description: Implement an approved plan from plan-write - one agent per ready ticket, in parallel - and add the result to your branch as one straight line of commits.
disable-model-invocation: true
---

Implement a plan written by `plan-write`. You are the **coordinator**: you start agents, land their work, and talk to the user. Agents write the code. The argument is the plan name.

Work from the plan files alone, and keep them current: the state of the work is in them, not in your memory.

Read these before step 1:

- [../plan-write/reference/plan-format.md](../plan-write/reference/plan-format.md): the plan folder and its files.
- [landing.md](landing.md): the git recipe. Finished work collects on the **line**, a worktree without a branch. The user's branch moves once, at the end.

## 1. Start

1. Read `PLAN.md` and all tickets. Without an argument, list the plans and ask which one. The status decides:
   - `draft`: stop, and tell the user to finish it with `plan-write`.
   - `done`: say so and stop.
   - `running`: [continue it](#continue-a-running-plan) instead of steps 2 and 3.
   - `approved`: continue here.
2. The **target** is the branch that is checked out in the main checkout. Tell the user about uncommitted changes there, because the worktrees will not contain them, and ask whether to continue. Create the line, record it in Progress, and set the status to `running`.
3. Run the setup and the checks on the line. If the result differs from the one in `PLAN.md`, treat it as a [surprise](#surprises).

Tell the user the ticket order and how many run at the same time.

### Continue a running plan

The agents of the old session are gone, and their last reports can be lost.

1. **Line**: if its worktree is missing, not clean, in the middle of a cherry-pick, or its `HEAD` is not `TIP`, drop the copy ([landing.md](landing.md)).
2. **`running` tickets**: start a new agent in the same worktree. Add to its brief: "Another agent started this. Review the commits since `<START>`, the uncommitted changes and the ticket's Log, continue from there, and report for the whole ticket."
3. **`stopped` tickets**: their surprise is in the Log. If it has no answer yet, ask the user. Then continue as in [Surprises](#surprises).

## 2. Work through the tickets

A ticket is **ready** when its status is `open` and each of its blockers is `landed` or `dropped`. Start all ready tickets at once. Each time an agent reports a finished ticket, land it, then start what became ready. Repeat until each ticket is `landed` or `dropped`.

For each ready ticket, create its worktree ([landing.md](landing.md)), set its status to `running`, and start a background sub-agent with this brief:

> Implement the ticket `<absolute ticket path>`. Read `<absolute PLAN.md path>` first. Work only in the worktree `<absolute worktree path>`: use absolute paths there, and create and change files with the Write and Edit tools.
>
> - Change the files under Files. You can also change a file that no other ticket and no shared file names: report it. Do not change the shared files that the plan lists: report your lines for them.
> - The plan leaves a local detail open: decide, and report it.
> - Something does not match the plan, and it touches a decision, an interface, a file of another ticket, or its work: stop. Commit what works, and report what you found, what it affects, and the options you see. Do not work around it.
> - Follow the project's rules for tests and commits. Run each check under "Done when". Leave the worktree clean and stay without a branch. Do not push, merge or change earlier commits.
>
> Report: finished or stopped, the commits, each check with its result, the changed files, the lines for shared files, and your local decisions.

Write the local decisions and the lines for shared files to the ticket's Log at once, before you land it. A report is a claim: the landing verifies it.

## Surprises

A surprise is anything that does not match the plan and reaches beyond one ticket. The plan is the user's, so the answer is too.

1. Set the ticket to `stopped` and write the surprise with its options to the Log. Do the same for each running ticket that the surprise affects, and tell its agent to pause. Let the others continue.
2. Find the facts, then ask the user with AskUserQuestion at once: what was found, what it affects, the options with your recommendation.
3. Write the answer to `PLAN.md` and to **each** ticket it affects, before work continues. Check again that tickets that run at the same time share no file. A landed ticket that is now wrong gets a new ticket. A ticket that is not needed any more becomes `dropped`: remove its worktree.
4. Continue each `stopped` ticket, also those that did not change: set it to `running`, and continue its agent or start a new one. If it now needs work that landed after its `START`, its agent first moves it onto `TIP` ([landing.md](landing.md)).

If an answer changes the goal or most of the open tickets, propose to stop and return to `plan-write`.

## 3. Final check

1. If the target moved, put the line on top of it ([landing.md](landing.md)).
2. Run all the commands from `PLAN.md` on the line, and the done-check from Goal.
3. Start a fresh sub-agent as reviewer. Give it the path of the plan folder, the line worktree and `BASE`: the work is `BASE..HEAD`. It reports each decision, result and rule that the code does not follow, each part that nobody asked for, and each error it finds between tickets.
4. Verify each finding. Make real ones into new tickets and go back to step 2. A finding that questions a decision is a surprise.

Done when the checks pass and each finding is fixed or rejected with a reason.

## 4. Hand over

Report to the user:

1. **Result**: the goal, and how to see it work.
2. **Commits**: hash and subject, in order.
3. **Checks**: each command and its result.
4. **Differences from the plan**: surprises with their answers, and local decisions worth knowing.
5. **Open points**: risks and rejected findings, or "Nothing".

Then ask with AskUserQuestion whether to move the target branch. On yes, finish as in [landing.md](landing.md) and set the status to `done`. On no, leave the line in place and say where it is.

After the branch moved, ask whether to delete the plan folder. If a guardrail blocks deletes, give the user the command instead. Never push.
