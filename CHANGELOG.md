# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.11.0] - 2026-12-29

### Added

- `plan-write`: plan a large piece of work in one intensive session. It surveys the code, tests unverified claims, asks you in `grilling` rounds, reviews how the work could fail, and writes tickets that fresh agents have read for gaps. Start it with `/krtiiik:plan-write`.
- `plan-execute`: implement such a plan with one agent per ready ticket, in parallel worktrees. Your branch gets the result after your approval, as one straight line of commits without merge commits or branches. Start it with `/krtiiik:plan-execute <plan>`.

### Fixed

- `setup-project`: on Windows, the filesystem and git guardrail hooks no longer block commands on literal Windows paths in the temp folder, such as the session scratchpad. Projects that are already set up need the new hook files.

## [0.10.6] - 2026-12-28

### Changed

- `grilling`: text in the note field with no option picked and no skip now counts as your own answer, so the question is answered and you can submit.

## [0.10.5] - 2026-12-16

### Changed

- `grilling`: picking an option of a single-choice question (click or key 1–9) moves to the next step by itself. To add a note, type it before you pick, or go back.

## [0.10.4] - 2026-12-16

### Changed

- `grilling`: the page has one text field instead of two. It is the note field, and it becomes the own-answer field while "Own answer" is selected. Text you already typed moves with it.

## [0.10.3] - 2026-12-16

### Changed

- `grilling`: in the chat, each round now ends with a coloured status heading that links the page inline (`## 🔴 Your turn: round 2 (3 questions) → open the grilling page`), so it is visible at a glance that a round is waiting. Approval ends with `## 🟢 Grilling approved`.

### Removed

- `grilling`: the coloured status heading on the page. The chat heading replaces it. The tab title keeps its coloured circle.

## [0.10.2] - 2026-12-16

### Added

- `grilling`: the page shows a large status heading with a coloured circle: 🔴 your turn (with the number of questions), 🟡 Claude is working, 🟢 approved, ⚪ waiting for the first round, ⚫ session ended. The tab title starts with the same circle. In the chat, each round ends with a 🔴 line that links the page again.

## [0.10.1] - 2026-12-15

### Added

- `grilling`: when a new round or the summary is ready while the page tab is in the background, the tab title blinks ("● Round 3 ready") and the tab icon gets a red dot, until you open the tab.

### Fixed

- `grilling`: the 1–9 shortcuts on the page now work with the number row on every keyboard layout (for example Czech, where it types accented letters), not only with the numpad.

## [0.10.0] - 2026-12-15

### Changed

- `grilling`: rounds are shown on a local interactive page, served by a small Python script (standard library only) that the skill starts. Each question is one wizard step with its own context (Markdown, Mermaid diagrams, images, inline SVG), option buttons with short descriptions, zero or more recommended options, expandable per-option details, an own answer, a note, "You decide" and "Later" skips, and keyboard shortcuts. A review step comes before Submit, and a panel shows earlier rounds. The session ends with a summary page where the user approves or comments on each decision. AskUserQuestion is now only the fallback when the page cannot run.

### Removed

- `grilling`: the skill no longer uses plan mode. The summary page replaces the plan-review approval.

## [0.9.0] - 2026-12-10

### Added

- `cp-modelling` skill: a workflow for building, reviewing, debugging and speeding up constraint programming models. It settles the user's modelling language first, then looks up that language's docs to translate the solver-agnostic patterns. A review checks the model against the Mistakes list of every reference, and correctness tests take their expected answers from a brute-force enumerator of the problem statement. References cover viewpoints, global constraints, symmetry and dominance breaking, implied constraints, search, solver choice, testing, and models for scheduling, rostering, packing, routing and puzzle problems, with literature sources. Examples are in MiniZinc and were compiled with MiniZinc 2.11.

## [0.8.1] - 2026-11-20

### Removed

- `grilling`: the skill no longer renders visuals (diagrams, mockups) before a round. They were collapsed in the session view, so the user did not see them. Per-option `preview` snippets stay.

## [0.8.0] - 2026-11-20

### Changed

- `grilling`: every question now carries a compact, self-contained brief (what is decided, what it affects, the facts and earlier decisions it depends on). Response text written before the question dialog is often collapsed, so questions no longer rely on it.
- `grilling`: for design or visual decisions, the skill renders lightweight labelled visuals (diagrams, rough mockups, code shapes) before a round, and the briefs cite them by label.

## [0.7.0] - 2026-11-10

### Added

- `setup-project`: new "Hidden" target-file choice (hidden mode). It writes everything Claude-related into `.claude/` (the changelog keeps its own path), appends `.claude/` and `.worktreeinclude` to the local git exclude file so nothing shows in git, and offers to untrack and commit any `.claude/` files git already tracks. If the filesystem guardrails block the untracking, it prints the commands for the user to run instead.

## [0.6.0] - 2026-10-16

### Added

- `update` skill: refreshes the `krtiiik-skills` marketplace from GitHub and updates the `krtiiik` plugin on the machine it runs on; a restart applies the update.

## [0.5.0] - 2026-10-16

### Changed

- `filesystem-guardrails` hook: git-tracked targets inside the project are now allowed for the delete, move and permission groups (a folder only if everything under it is tracked, with no untracked or ignored files and no submodule). Moves and overwrites may also create paths that do not exist yet. The guardrail files (`.git`, `.claude/hooks`, the Claude settings, `CLAUDE.md`) are never unlocked, and wildcards, `..`, variables and relative paths after a `cd` still get no exemption. Relative paths resolve against the `cwd` the hook receives.

## [0.4.0] - 2026-10-11

### Added

- `auto-commit` guideline: new `attribution` decision to keep or suppress Claude's `Co-Authored-By` commit trailer and "Generated with Claude Code" pull request line. Suppressing it also sets Claude Code's `attribution` setting to empty.

## [0.3.0] - 2026-10-11

### Added

- `bump-version` skill: suggests a semver bump from the changelog's `[Unreleased]` entries, asks the user to confirm it, updates the changelog and version files, commits and tags the release, then offers to push the commit and tag.
- `worktree-task` skill: runs one task in a worktree session (optionally via another skill such as `grilling`), commits, presents a uniform report (summary, commits, tests, notes, to consider, TODO suggestions), and on request merges main into the branch and fast-forwards main under a git-ref advisory lock so peer sessions do not lose work.
- `setup-project` now checks upfront for existing Claude files (instruction files, settings, hooks, topic doc files), lists them, and asks once whether to append, overwrite or cancel.
- `worktree-cleanup` skill: lists linked worktrees and local branches already merged into main (clean worktrees only) and removes them without asking. Copes with Windows leaving the worktree folder behind.
- `setup-project` topics may carry top-level `settings` and `files`, applied whenever the topic is kept rather than per chosen option.
- `filesystem-guardrails` hook: targets that are literal absolute paths strictly inside a temp folder (including the Claude scratchpad) or a Claude session worktree are allowed for the delete, move, permission, and outside-the-project groups. Relative paths, `..`, variables, symlinks that lead out, and paths after a `cd` get no exemption.
- `git-guardrails` hook: guarded commands with an explicit absolute `git -C <path>` inside a temp folder or a Claude session worktree are allowed, and `git worktree remove` is allowed only for paths under `.claude/worktrees/`.

### Changed

- `setup-project` splits its "modules" into two categories of topics: **guidelines** (general rules for how Claude approaches work) in `guidelines/` and **technicalities** (project-specific commands, tooling and enforcement) in `technicalities/`. The picker asks guidelines first, then technicalities, and the generated file lists guidelines before technicalities.
- `testing` is now two topics: the guideline `testing` (rules) and the technicality `test-commands` (how tests are organised and run). `issue-tracking` likewise splits into the guideline `issue-handling` (read freely, ask before writing) and the technicality `issue-tracking` (platform and CLI guide).
- The `git-guardrails` and `filesystem-guardrails` topics are now technicalities; `project-docs`, `auto-commit`, `better-git-messages`, `keep-a-changelog` and `semver` are guidelines.
- The upfront choice replaces the separate "existing instruction file" prompt and the per-file overwrite prompts. Settings are always merged and still shown for approval.
- `git-guardrails` hook now covers the PowerShell tool as well as Bash, denies risky operations outright instead of asking, and the topic no longer offers permission-rule enforcement.
- `filesystem-guardrails` hook now denies risky operations outright instead of asking, and the topic no longer offers permission-rule enforcement. It also no longer asks about `>` redirects into temp folders or build and dependency output (they are allowed).
- The guardrail text in the generated CLAUDE.md lists the allowed locations, so Claude uses them directly instead of retrying after a block.

## [0.2.0] - 2026-10-11

### Added

- `setup-project` module `issue-tracking`: work with GitHub or GitLab issues through the `gh` or `glab` CLI, with a short command guide for each and an approval rule for anything that writes.
- `setup-project` module `auto-commit`: choose when Claude commits on its own and whether large work may be split into several commits.
- `setup-project` module `testing`: describes how the project's tests are organised and run (all, related to a change, single, fast vs slow), found by scouting the project, plus general testing guidelines.

### Changed

- The commit cadence decision moved out of `better-git-messages` into the new `auto-commit` module.

### Fixed

- Corrected a broken link path in the `setup-project` skill description.

## [0.1.0] - 2026-10-10

### Added

- `krtiiik` plugin with a marketplace manifest, installable via `/plugin marketplace add Krtiiik/skills`.
- `grilling` skill: grills the user about a plan, decision, or idea in clickable question rounds, ending in plan-review approval. Adapted from [mattpocock/skills](https://github.com/mattpocock/skills) (MIT).
- `setup-project` skill (initially `init-claude-md`): assembles a project's `CLAUDE.md`, plus optional settings, hooks, and doc files, from the modules the user picks.
- `setup-project` modules:
  - `semver`: default to Semantic Versioning, never bump unprompted, tag releases on request.
  - `keep-a-changelog`: maintain a `CHANGELOG.md` updated with every user-facing change.
  - `better-git-messages`: consistent commit message convention, optional conditional commit scopes, and commit bodies that explain why.
  - `git-guardrails`: choose which dangerous git operations need confirmation, enforced by permission rules or a hook.
  - `filesystem-guardrails`: choose which dangerous filesystem operations need confirmation, enforced by permission rules or a hook.
  - `project-docs`: Claude-facing docs (glossary, architecture, conventions, shared TODO list) that Claude keeps current.
