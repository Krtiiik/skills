---
name: grilling
description: Grill the user about a plan, decision, or idea in rounds shown on a local interactive page (context, diagrams, images, option buttons), ending in a summary page the user approves. Use when the user wants to stress-test their thinking or says "grill".
---

Interview the user relentlessly until you share their understanding of the plan. Model it as a **design tree**: every decision branches into the decisions that depend on it.

You often know more than the user: you read files, ran sub-agents and did research. Each round is shown on a local page, so you can give the user that context (concise text, diagrams, images, side-by-side variants) next to the question. Do not use plan mode.

## Setup

1. Make a session dir: `<scratchpad>/grilling-<topic>/` if the session has a scratchpad, else a new OS temp dir. Use its literal absolute path in every command.
2. Start the server **in the background** (`run_in_background`), with `python` or `python3`:

   ```
   python <skill-dir>/scripts/grill_server.py serve <session-dir>
   ```

   It opens the page in the default browser and prints the URL. Keep the URL: every round line links to it.
3. If there is no Python, the browser cannot open (remote or cloud session), or the server fails, use the [Fallback](#fallback).

## Rounds

Work the tree in **rounds**. The **frontier** is every open decision whose prerequisites are all settled: the questions you can ask _now_ without guessing at answers you haven't heard.

Each round:

1. Compute the frontier.
2. Write the whole frontier to the next round file, `<session-dir>/round-<n>.md` (n = 1, 2, …), in the format of [reference/round-format.md](reference/round-format.md). Read that reference before the first round. The page shows the new round by itself.
3. Run `python <skill-dir>/scripts/grill_server.py wait <session-dir> <n>` **in the background**, and end your turn with a status heading, so that the user sees in the chat that it is their turn. Make it the last thing in your message, a level-2 heading with a red circle and the page linked inline:

   ```markdown
   ## 🔴 Your turn: round 2 (3 questions) → [open the grilling page](<url>)
   ```

   For the summary round: `## 🔴 Your turn: approve the summary → [open the grilling page](<url>)`. You wake up when the user submits.
4. Read the answers:
   - `choice` / `own`: the answer. `note`: part of the answer. It may reshape the tree.
   - `skip: "decide"`: you decide. Use your recommendation, record it as an assumption, and continue.
   - `skip: "later"`: put the question back on the frontier. Ask it again in a later round, with more context if you can.
   - If the user answers in the chat while a round is open, use the chat message as the answer. Run `grill_server.py stale <session-dir>` so that the page stops waiting.
5. Update the tree. Settled decisions unblock the questions that depended on them. A question that depends on a decision still open this round belongs to a later round.

Repeat until the frontier is empty.

## Writing a round

The user knows only the initial prompt, the earlier rounds and what this page shows. Your response text in the chat is not part of the round. Facts from sub-agents, files and research go into the round itself, never "see above" or "based on the findings".

For each question, write a **context** before the question block. It is short: what is decided, what it affects or unblocks, and the facts, constraints and earlier decisions it depends on. Add a visual only when it helps more than text:

- a Mermaid diagram for structure, flow or dependencies;
- an option `detail` with a code shape, a config, or an ASCII or SVG mockup, to compare variants;
- an image file (a screenshot, a rendered chart) copied into the session dir.

Keep each step to one screen. Cut the context down before you add more.

For each question:

- `header`: a short label naming the decision.
- `q`: the question, one sentence.
- `options`: 2–5 real alternatives, each with a `desc` that states the tradeoff. Mark with `rec` each option you recommend (zero or more). Do not add "Other", "Skip" or "Decide for me": the page always offers own answer, "You decide" and "Later".
- `multi: true` only when the decision is really not either/or.

## Facts and decisions

Facts are yours to find; decisions are the user's.

- **Facts** (filesystem, tools, environment): dispatch a sub-agent to look them up. A running exploration is an unsettled prerequisite, so only the questions downstream of it wait for its report. Ask the rest of the frontier now.
- **Decisions**: put each to the user and wait for the answer.

## Finishing

The session is done when the frontier is empty: every branch of the design tree has been visited, and every decision is either answered by the user or recorded as an assumption.

1. Write a **summary round**: a `summary` block that lists every decision → answer (with the user's reason if given) and every assumption (all "You decide" answers included).
2. Wait for it as for any round.
3. If `approved` is true, stop the server (`grill_server.py stop <session-dir>`), write `## 🟢 Grilling approved`, and act on the result.
4. If there are comments, they are new input: fold them into the tree, run rounds from the new frontier, then write a new summary round.

## Fallback

Without the page, ask each round with **AskUserQuestion**, never as questions in your response text. A call takes at most 4 questions, so split a larger frontier across consecutive calls. That is still one round.

- `question`: a compact brief of 2–4 short lines (what is decided, what it affects, the facts and earlier decisions it depends on), then the question after `→`. Do not count on response text before the dialog: the UI often collapses it.
- `header` ≤ 12 chars. `options`: 2–4 choices with a tradeoff `description`. The recommended one is first, and its label ends with "(Recommended)". `preview` for concrete artifacts that are easier to compare side by side (code, config, ASCII layouts). Read the `annotations` too.
- At the end, write the summary (decisions and assumptions) in your reply and wait for the user's approval or corrections in the chat before you act.
