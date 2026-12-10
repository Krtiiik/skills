---
name: cp-modelling
description: Constraint programming modelling - build, review, debug or speed up a constraint model (MiniZinc, OR-Tools CP-SAT, CPMpy, Choco, CP Optimizer). Use when the user wants to write or improve one, or to solve a scheduling, rostering, timetabling, assignment, packing, routing or puzzle problem with a constraint solver.
---

Build a constraint model that is **correct first, fast second**. The knowledge here is solver-agnostic and the examples are MiniZinc; translate them to the language the user works in.

Detail lives in the files under `references/`. Each step names the file it needs; read it when the step comes up. [sources.md](references/sources.md) holds the full references behind the `[Tag]` citations; point the user there for deeper reading.

Two solver families need different advice. A **learning solver** (lazy clause generation: Chuffed, OR-Tools CP-SAT) learns nogoods from conflicts. A **classic solver** (Gecode, Choco) relies on propagation and search only.

## Workflow

For a new model, run every step. For an existing model, run step 1 in its rebuild form, then step 2, then one branch:

- **Review**: check the model against the core rules, the `## Mistakes` list of every reference file, and the Pitfalls of its problem class in [problem-classes.md](references/problem-classes.md), where listed. If a solver is available, also run the tiny-instance checks of step 5. Done when every item is marked as holds, violated (with its location) or not applicable. Report with the review form of step 8.
- **Debug**: go to step 5.
- **Speed up**: run step 5, then steps 6 and 7.

### 1. Specify the problem

Write the problem in five parts: **parameters** (data), **decisions**, **hard constraints**, **soft constraints** (preferences with weights or priorities), **objective**. Ask the user with AskUserQuestion about every gap: hard or soft, priority of objectives, instance sizes, whether optimal or good-enough is needed, time limit.

Check the paradigm fit with the "Paradigm choice" table in [solvers.md](references/solvers.md). When the problem is mostly linear, continuous, huge, or pure routing, tell the user which paradigm fits better and let them decide.

For an existing model, rebuild the five parts from the model, its data and the user's description. A constraint in the model can be a bug, not a rule: mark each rule that you found only in the model, and confirm those rules with the user before you use them.

Done when every rule of the problem statement sits in exactly one part and the instance sizes are known.

### 2. Settle the language and the solver

1. Scout the project for the signals in [solvers.md](references/solvers.md) (imports, file extensions, build files) and read the prompt.
2. If the signals agree, use them and tell the user what you found. If they conflict or are missing, ask with AskUserQuestion and a recommendation: MiniZinc for prototyping and solver comparison, CP-SAT for a Python, Java or C# application.
3. Check that a solver is installed (`minizinc --solvers`, `python -c "import ortools"`, ...). If it is missing, ask the user before you install it. If they decline, continue and deliver the model as untested, and say so.
4. Look up the target's documentation for every construct you plan to use: its global constraint list, reification or enforcement literals, interval and optional variables, search controls. Then translate with the checklist in [solvers.md](references/solvers.md).

Done when the language and solver are settled and a trivial model runs on the solver, or the user declined the install.

### 3. Choose the viewpoint

Look up the problem class in [problem-classes.md](references/problem-classes.md) first. Then write at least two candidate viewpoints and pick with the criteria in [viewpoints.md](references/viewpoints.md): constraints easiest to state, variables that match the real decisions, the least symmetry, the most globals. Channel two viewpoints when constraints are natural in both.

Done when the user has seen the candidates and the reason for the choice, and every variable has a domain derived from the data.

### 4. State the constraints

Use [constraints.md](references/constraints.md). Prefer one global over many small constraints, keep globals at the root context, write conditionals as implications, replace disjunctions with domains, `element`, `table` or scheduling globals, and model optional activities with presence literals. Keep data out of the model so one model runs on many instances.

Done when every rule of the step 1 spec maps to a constraint or a domain, and every constraint maps back to a rule.

### 5. Make it correct

Use [testing.md](references/testing.md). Write a brute-force enumerator in plain code that reads the problem statement, not the model: it gives the expected solution count or optimum of each tiny instance, and it is also the independent checker for every solution. Use published counts where they exist. Confirm at least one expected answer by hand or with the user, because the enumerator and the model can share a misreading of the problem. Then enumerate all solutions of the model and compare.

Done when every tiny instance gives the expected solution count or optimum and the checker accepts every solution.

### 6. Strengthen the model

Work in this order, one change at a time, measuring failures and time on several instances:

1. Remove symmetry by remodelling (sets, counts, dual viewpoint); see [symmetry.md](references/symmetry.md).
2. Break the remaining symmetry with breakers that come from one variable order and agree with the search order.
3. Add implied constraints (sums over everything, prefix counts, projections, relaxation bounds); see [constraints.md](references/constraints.md).

Wrap breakers in `symmetry_breaking_constraint(...)` and implied constraints in `redundant_constraint(...)` (or a flag in other languages) so each can be switched off. Re-run step 5 with them on and off: implied constraints keep every solution; breakers keep at least one per class and the same optimum. On a learning solver keep a breaker only if it measurably helps.

Done when every breaker and implied constraint you kept shows a gain across several instances, and step 5 passes with them on and off.

### 7. Set search and objective

Use [search.md](references/search.md). Bound the objective tightly, add known lower bounds, and branch only on primary decisions. On a learning solver start with the default search; on a classic solver start with `dom_w_deg` plus restarts or a problem-specific order. For instances that complete search cannot finish, use LNS.

Done when a time limit is set and every search setting that differs from the solver default shows a gain across several instances.

### 8. Report

Tell the user: the viewpoint and the main modelling choices with their reasons, which breakers and implied constraints were kept and what they gained, test results, the solver status (OPTIMAL, FEASIBLE with gap, UNKNOWN), and everything left untested.

For a review, report the findings, most severe first. For each finding, give the rule or Mistakes item, the location in the model, the effect (wrong solutions, lost solutions, slow solving) and the fix. Then list what you could not check and why.

## Core rules

These apply in every step:

- Every variable has a finite, tight domain, including auxiliaries, `let` locals and the objective.
- Every auxiliary variable is functionally defined by the main decisions.
- A global constraint beats its decomposition, except where measurement on a learning solver says otherwise.
- Conditional constraints are implications or enforcement literals, not big-M; full reification only when the Boolean is read elsewhere.
- **Implied** constraints remove no solution. **Breakers** (symmetry and dominance) remove solutions. Keep the two kinds separate and switchable.
- Every symmetry claim is checked against the data and the objective, not against names.
- Every speed claim rests on a measurement across instances, with failures as well as time.
