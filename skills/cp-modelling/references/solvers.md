# Languages, solvers and paradigm choice

## Detecting the modelling language

| Signal in the project | Language / solver | Primary docs |
|---|---|---|
| `.mzn`, `.dzn`, `.mpc`; `import minizinc` | MiniZinc (any backend) | docs.minizinc.dev (Handbook, global library) |
| `from ortools.sat.python import cp_model`; `com.google.ortools.sat`; `Google.OrTools.Sat` | OR-Tools CP-SAT | github.com/google/or-tools/tree/stable/ortools/sat/docs, `cp_model.proto`; d-krupke.github.io/cpsat-primer |
| `import cpmpy` | CPMpy (Python, many backends) | cpmpy.readthedocs.io |
| `from docplex.cp`; `.mod` with `using CP;` | IBM CP Optimizer (Python / OPL) | IBM docplex.cp and CP Optimizer docs |
| `org.choco-solver` in `pom.xml` / Gradle | Choco (Java) | choco-solver.org/docs |
| `#include <gecode/...>` | Gecode (C++) | gecode.org (Modeling and Programming with Gecode) |
| `pycsp3`; `.xml` XCSP3 | PyCSP3 / XCSP3 | pycsp.org |
| `.essence`, `.eprime` | Essence / Conjure / Savile Row | conjure.readthedocs.io |
| `:- use_module(library(clpfd))`; `.pi` | Prolog CLP(FD) / Picat | system manual |
| `ai.timefold`, `optaplanner` | Timefold / OptaPlanner: local search, not tree search | timefold.ai/docs |

With no signal, recommend MiniZinc for prototyping (solver-independent, try a portfolio) and CP-SAT for a Python, Java or C# application.

## Translating the solver-agnostic patterns

Look up each construct in the target's docs before you write it; APIs change. Then check these points:

- **Global support**: which globals are native and which you must decompose. MiniZinc maps globals per solver library (`fzn_*` redefinitions), so one model propagates differently per backend. [MZN-fzn]
- **CP-SAT** has a closed native set: `bool_or`, `bool_and`, `at_most_one`, `exactly_one`, `bool_xor`, `int_div`, `int_mod`, `int_prod`, `lin_max`, `linear`, `all_diff`, `element`, `circuit`, `routes`, `table`, `automaton` (regular), `inverse`, `reservoir`, `interval`, `no_overlap`, `no_overlap_2d`, `cumulative`. Build everything else (gcc, nvalue, lex, sliding sums, bin packing, set variables) from Booleans and linear constraints. The set grows between releases; check `cp_model.proto` of the installed version. [ORT]
- **Integers only** in CP-SAT and most CP solvers: scale decimals to integers, minimally.
- **Index base**: MiniZinc uses declared index sets (usually 1-based); CP-SAT, Choco, CPMpy arrays are 0-based.
- **Reification**: MiniZinc `->` / `<->`; CP-SAT enforcement literals (`only_enforce_if`) on half-reified constraints, full reification as two enforced constraints; Choco `reify` / `imply`.
- **Optional activities**: MiniZinc `opt` variables with `alternative`; CP-SAT `new_optional_interval_var`; CP Optimizer optional interval variables (and sequence variables for setups).
- **Symmetry and implied wrappers**: MiniZinc has `symmetry_breaking_constraint` / `redundant_constraint`; elsewhere, put them behind a flag in your code so they can be switched off.
- **Search**: MiniZinc annotations; CP-SAT `add_decision_strategy` + `FIXED_SEARCH`, `add_hint`, parameters; Choco `Search.*` strategies.

## Solver technologies and what they change

**Classic solvers** (Gecode, Choco): performance comes from propagation strength and search. Use globals, small domains, implied constraints and a good search (`dom_w_deg` with restarts as a robust default). There is no learning to recover from a bad search. Often struggles beyond a few thousand variables. [MZN-eff][CPSAT-Primer]

**Learning solvers** (Chuffed, OR-Tools CP-SAT): propagators record reasons, conflicts give learned nogoods and backjumping; integers are encoded lazily with bound literals. [OSC09][Stu10]
- Keep domains small; prefer Booleans and linear constraints ("generally most efficient").
- Model matchings and assignments with a Boolean matrix and `exactly_one` per row and column rather than `element`/`inverse` on integers.
- Use interval variables with `no_overlap`/`cumulative`; for discrete slots a Boolean time-indexed model can be faster; if transition times dominate, model as routing with `add_circuit`.
- Use 8 or more workers; workers share learned clauses and bounds. Leave parameters at defaults and improve the model first; turn on `log_search_progress` during development.
- Strong on scheduling with resources (cumulative with explanations). [SFSW11]
- Symmetry breakers and dominance constraints can hurt; measure (see `symmetry.md`).
[CPSAT-Primer]

**MIP backends via MiniZinc** (HiGHS, CBC, Gurobi, CPLEX, SCIP): globals are linearised and lose their structure. Make every domain tight (big-M values come from bounds), write implications rather than hand-made big-M, and avoid nested logic. A good CP model is often a poor MIP model and the reverse. [BSTW16][MZN-solvers]

**SAT / MaxSAT**: for pure Boolean feasibility or many weighted soft clauses. CP-SAT is often comparable, so a separate encoding is rarely needed. [CPSAT-Primer]

**Local search / metaheuristics**: for very large instances and "good enough" solutions without proof. Try LNS on CP or CP-SAT first. [Sha98]

## Paradigm choice

| Signals | Recommended |
|---|---|
| Many logical, disjunctive or combinatorial constraints; global structure (all-different, cumulative, circuit, regular); feasibility; tight-domain optimization | CP, preferably a learning solver [HvH18] |
| Scheduling with resources, precedences, time windows, optional activities | CP with interval variables and scheduling globals [SFSW11][LRSV18] |
| Mostly linear constraints, continuous quantities, strong LP relaxation (flows, transport, lot sizing, costed assignment, set covering, knapsack) | MIP [HvH18] |
| Pure TSP/VRP at scale with light side constraints | dedicated routing heuristics or MIP; CP-SAT `circuit` is easily beaten on large TSPs. Use CP `circuit` when routing is part of a larger model [CPSAT-Primer] |
| Pure Boolean feasibility, huge clause sets | SAT; MaxSAT for weighted soft clauses |
| Real-valued or nonlinear quantities that do not scale to small integers | MIP / MINLP |
| Very large, soft-heavy, "good enough fast" | LNS on CP / CP-SAT, then metaheuristics |
| Linear master (allocate jobs to machines) plus hard combinatorial subproblems (sequence each machine) | logic-based Benders: MIP master, CP subproblems [HO03] |
| Huge number of possible patterns (shifts, pairings, routes) with a covering master | column generation with CP pricing (`cost_regular` for shifts) [DPR06] |
| Unsure | one MiniZinc model, run a portfolio (Gecode, Chuffed, CP-SAT, HiGHS), choose by measurement [MZNC14] |

No single technology wins every MiniZinc Challenge class; measure on the user's instances. [MZNC14]
