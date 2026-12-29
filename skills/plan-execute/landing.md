# Landing

Finished commits are **copied** with `git cherry-pick` onto one line, and the target branch then moves forward to its end. The history gets no merge commits, no branches, and no change to an existing commit, so the usual git guardrails permit each command here.

Use literal absolute paths. In this file:

- `MAIN`: the main checkout
- `LINE`: `MAIN/.claude/worktrees/<plan>`, the worktree of the line
- `TICKET`: `MAIN/.claude/worktrees/<plan>-<NN>`
- `BASE`: the target commit on which the line starts
- `TIP`: the last commit on the line that passed its checks

Keep the target branch name, `BASE` and `TIP` in the plan's Progress section, and update them each time they change. A new session needs them, and `TIP` is the way back after a failed landing.

## Create the line

Add `/.claude/worktrees/` to the local git exclude file if it is not ignored yet. Then:

```bash
git -C MAIN worktree add --detach LINE <target>
```

`BASE` and `TIP` are both this commit.

## Create a ticket worktree

```bash
git -C MAIN worktree add --detach TICKET TIP
```

Record the commit as `START` in the ticket's Log. The agent runs the plan's setup command there.

## Land a ticket

One ticket at a time, in the order they finish.

1. **Verify the report.** `git -C TICKET status --porcelain` is empty. Compare `git -C TICKET diff --name-only START HEAD` with the ticket's Files. An extra file that no other ticket and no shared file covers: accept it and write it in the Log. Any other extra file: send the ticket back to its agent.
2. **Copy.** `LAST` is the ticket's last commit. If it has no commits (`LAST` is `START`), copy nothing: commit its lines for shared files, if any, with a new message. Without lines for shared files:

   ```bash
   git -C LINE cherry-pick START..LAST
   ```

   With lines for shared files, put them into the last commit, so that the change and its changelog line stay together:

   ```bash
   git -C LINE cherry-pick START..LAST~1     # skip if the ticket has one commit
   git -C LINE cherry-pick --no-commit LAST
   # edit the shared files in LINE, then:
   git -C LINE add <shared files>
   git -C LINE commit -C LAST                # keeps the message and author
   ```

3. **Check.** On the line, run the ticket's "Done when" checks and the project's tests.
4. **Record.** `TIP` is now the line's `HEAD`. Set the ticket to `landed`.
5. **Remove the worktree**: `git -C MAIN worktree remove TICKET`. If it refuses because of leftover files, look at them first. Use `--force` only for generated files.

**Conflict in step 2**: the plan missed an overlap. If the two sides contradict, drop the copy and treat it as a surprise. If they fit together, resolve it and write it in the Log. Then:

- In a copy of a range: `git add` the resolved files and run `git -C LINE cherry-pick --continue --no-edit`.
- In the `--no-commit` copy: `git add` the resolved files and the shared files, then `git commit -C LAST`. Here `--continue` does not work.

**Failure in step 3**: drop the copy. Send the output to the ticket's agent with this task: move the ticket onto `TIP`, correct the problem in a new commit, and report again. Never weaken a check to make it pass.

**Move a ticket onto `TIP`**: the worktree must be clean. Then record `TIP` as the new `START`.

```bash
git -C TICKET checkout --detach TIP
git -C TICKET cherry-pick START..LAST     # skip if the ticket has no commits
```

**Drop the copy**: the line goes back to `TIP`, and the ticket worktree still has its commits. Skip the first command if `LINE` does not exist.

```bash
git -C MAIN worktree remove --force LINE
git -C MAIN worktree add --detach LINE TIP
```

Then run the plan's setup command in `LINE`: the new worktree has no installed dependencies.

## Put the line on a moved target

If `git -C MAIN rev-parse <target>` is not `BASE`:

```bash
git -C LINE checkout --detach <target>
git -C LINE cherry-pick BASE..TIP
```

Resolve conflicts as above. Run the checks again, then record the new `BASE` and `TIP`.

## Move the target

Only after the user's yes, and only with the target checked out in `MAIN`:

```bash
git -C MAIN merge --ff-only TIP
```

- It refuses because the target moved: put the line on it again, check, and retry.
- It refuses because of uncommitted changes in `MAIN`: stop and report. They are the user's.

When `git -C MAIN merge-base --is-ancestor TIP <target>` succeeds, remove `LINE`. Until then the line is the only thing that holds the commits, so keep it.
