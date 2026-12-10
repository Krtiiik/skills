---
name: cp-modelling
description: Model combinatorial problems with constraint programming - pick the modelling language, choose a viewpoint, state constraints with globals, break symmetry, add implied constraints, set the search, and test on small instances. Use when the user wants to write, review, debug or speed up a constraint model (MiniZinc, CP-SAT, CPMpy, Choco, CP Optimizer), or to solve a scheduling, rostering, timetabling, assignment, packing, routing or puzzle problem with a solver.
---

Build a constraint model that is **correct first, fast second**. The knowledge here is solver-agnostic and the examples are MiniZinc; translate them to the language the user works in.

Detail lives in reference files. Read a file when its step comes up:

- [viewpoints.md](references/viewpoints.md): variables, domains, viewpoints, channelling, auxiliaries, sets and graphs, optional activities, reification, partiality.
- [constraints.md](references/constraints.md): global constraint catalogue, consistency levels, tables, disjunction, linear constraints, implied constraints, soft constraints.
- [symmetry.md](references/symmetry.md): finding symmetry, removing it by remodelling, static and dynamic breakers, dominance.
- [search.md](references/search.md): heuristics, restarts, hints, objective formulation, branch and bound, LNS.
- [solvers.md](references/solvers.md): language detection, translating patterns, solver technologies, when to use MIP, SAT or local search instead.
- [testing.md](references/testing.md): correctness checks, infeasibility debugging, performance measurement.
- [problem-classes.md](references/problem-classes.md): proven models for scheduling, rostering, timetabling, assignment, packing, routing, colouring and classic puzzles.
- [sources.md](references/sources.md): the papers, books and docs behind the `[Tag]` citations; point the user there for deeper reading.

## Workflow

For a new model, run every step. For an existing model, start at step 2. Then, to review it, check it against steps 3 and 4 and the core rules. To debug it, go to step 5. To speed it up, run step 5 first, then steps 6 and 7.

### 1. Specify the problem

Write the problem in five parts: **parameters** (data), **decisions**, **hard constraints**, **soft constraints** (preferences with weights or priorities), **objective**. Ask the user with AskUserQuestion about every gap: hard or soft, priority of objectives, instance sizes, whether optimal or good-enough is needed, time limit.

Check the paradigm fit with the "Paradigm choice" table in solvers.md. When the problem is mostly linear, continuous, huge, or pure routing, tell the user which paradigm fits better and let them decide.

Done when every rule of the problem statement sits in exactly one part and the instance sizes are known.

### 2. Settle the language and the solver

1. Scout the project for the signals in solvers.md (imports, file extensions, build files) and read the prompt.
2. Propose what you found and confirm it with AskUserQuestion. If nothing is found, ask with a recommendation: MiniZinc for prototyping and solver comparison, CP-SAT for a Python, Java or C# application.
3. Check that a solver is installed (`minizinc --solvers`, `python -c "import ortools"`, ...). If it is missing, ask the user before you install it. If they decline, continue and deliver the model as untested, and say so.
4. Look up the target's documentation for every construct you plan to use: its global constraint list, reification or enforcement literals, interval and optional variables, search controls. Then translate with the checklist in solvers.md.

### 3. Choose the viewpoint

Look up the problem class in problem-classes.md first. Then write at least two candidate viewpoints and pick with the criteria in viewpoints.md: constraints easiest to state, variables that match the real decisions, the least symmetry, the most globals. Channel two viewpoints when constraints are natural in both. Give every variable a tight domain derived from the data.

### 4. State the constraints

Use constraints.md. Prefer one global over many small constraints, keep globals at the root context, write conditionals as implications, replace disjunctions with domains, `element`, `table` or scheduling globals, and model optional activities with presence literals. Keep data out of the model so one model runs on many instances.

### 5. Make it correct

Use testing.md. Run tiny instances with known answers, enumerate all solutions and compare the counts, and check every solution with an independent checker that reads the problem statement, not the model.

Done when every tiny instance gives the expected solution count or optimum and the checker accepts every solution.

### 6. Strengthen the model

Work in this order, one change at a time, measuring failures and time on several instances:

1. Remove symmetry by remodelling (sets, counts, dual viewpoint); see symmetry.md.
2. Break the remaining symmetry with breakers that come from one variable order and agree with the search order.
3. Add implied constraints (sums over everything, prefix counts, projections, relaxation bounds); see constraints.md.

Wrap breakers in `symmetry_breaking_constraint(...)` and implied constraints in `redundant_constraint(...)` (or a flag in other languages) so each can be switched off. Re-run step 5 with them on and off: implied constraints keep every solution; breakers keep at least one per class and the same optimum. On learning solvers (Chuffed, CP-SAT) keep a breaker only if it measurably helps.

### 7. Set search and objective

Use search.md. Bound the objective tightly, add known lower bounds, and branch only on primary decisions. On learning solvers start with the default search; on classic CP solvers start with `dom_w_deg` plus restarts or a problem-specific order. For instances that complete search cannot finish, use LNS.

### 8. Report

Tell the user: the viewpoint and the main modelling choices with their reasons, which breakers and implied constraints were kept and what they gained, test results, the solver status (OPTIMAL, FEASIBLE with gap, UNKNOWN), and everything left untested.

## Core rules

These apply in every step:

- Every variable has a finite, tight domain, including auxiliaries, `let` locals and the objective.
- Every auxiliary variable is functionally defined by the main decisions.
- A global constraint beats its decomposition, except where measurement on a learning solver says otherwise.
- Conditional constraints are implications or enforcement literals, not big-M; full reification only when the Boolean is read elsewhere.
- **Implied** constraints remove no solution. **Breakers** (symmetry and dominance) remove solutions. Keep the two kinds separate and switchable.
- Every symmetry claim is checked against the data and the objective, not against names.
- Every speed claim rests on a measurement across instances, with failures as well as time.
