# Testing and debugging models

## Correct first, fast later

A fast wrong model has no value. Make the model correct on tiny instances, then improve speed one change at a time. [CPSAT-Primer]

## Correctness checks

- **Tiny instances with known answers.** Get the answers from published counts, from a hand solution, or from a brute-force enumerator: plain code that tries every assignment of an instance small enough to enumerate (up to about 10^6 assignments). Enumerate all solutions (`minizinc -a`, CP-SAT `enumerate_all_solutions`) and compare the count:
  - count too high → a free auxiliary variable, a missing constraint, or symmetry you did not intend;
  - count too low → an over-constraint, a wrong domain, a partiality error, or a symmetry breaker that removes too much.
  [MZN-eff][MZN-basic]
  - When you count, print all decision variables: solutions with identical output can be merged (MiniZinc 2.11 with `output []` printed one of the 92 eight-queens solutions).
- **Independent checker.** Verify every solution with plain code that reads the problem statement, not the model. This catches models that are too weak.
- **Breakers on and off.** Solve with and without symmetry-breaking and implied constraints (`-D mzn_ignore_symmetry_breaking_constraints=true`, `-D mzn_ignore_redundant_constraints=true`). Implied constraints must not change the solution set; symmetry breakers must keep at least one solution per class and the same optimum.
- **Cross-solver check.** Solve with a second solver. A different optimum or feasibility verdict points to a model bug (partiality, solver-specific decomposition) or a solver bug. [CPMpy]
- **Regression tests on objective values**, not exact solutions; solvers may return a different solution of equal quality. [CPSAT-Primer]
- **Test submodels alone**: they are simpler to check than the whole problem.

## Unexpected infeasibility

1. Check the data first: negative capacities, impossible ranges, wrong units, off-by-one index sets. `assert` in MiniZinc catches these at compile time. [MZN-basic]
2. If you know a solution, add it as constraints; the constraint that fails is the culprit. [CPMpy]
3. Find a minimal unsatisfiable subset (MUS):
   - MiniZinc `findMUS` (`minizinc --solver findMUS --paramset hint model.mzn data.dzn`): name constraints with string annotations (`constraint forall(i in R)(all_different(row(x,i)) :: "row \(i)");`), start with `--paramset hint`, go to `mzn` or `fzn` for detail. It needs complete data. A set printed at timeout may not be minimal. [MZN-findMUS][LT17]
   - CP-SAT: put enforcement literals on constraint groups, pass them as assumptions, solve with 1 worker, read `sufficient_assumptions_for_infeasibility()` (minimised, not guaranteed minimal).
4. Fixing one MUS may not restore feasibility; several conflicts can exist. A minimal correction set shows what to relax. [CPMpy]
5. Otherwise remove constraints one group at a time, or widen domains, until the model becomes feasible.

## Unexpected solutions

- Enumerate solutions of a tiny instance and look for unwanted patterns; each one names a missing constraint.
- Check option-type and partial-function semantics (silent `false` in a sub-context, absent values ignored by `sum`).
- Print the flattened model (`minizinc -c`, `--fzn` output) or `model.Validate()` in CP-SAT, and inspect what the solver actually received.

## Performance measurement

- Measure **failures/nodes** as well as time (`minizinc --statistics`); failures show propagation strength independent of machine speed. Fewer nodes does not always mean less time. [MZN-eff][SSW00]
- Change one thing at a time: a global, an implied constraint, a breaker, a search annotation. Keep each change only if it helps across instances.
- Benchmark on several instances of different sizes and with several random seeds. Report solved counts, time to optimum, and anytime quality (best objective over time). Do not tune for one instance. [CPSAT-Primer]
- Read the solver log (CP-SAT `log_search_progress`): presolve reductions, LP bound, which workers find solutions. Slow runs are sometimes caused by model-building code, not by the solver.
- Compare at least two solvers when the language allows it (MiniZinc: Gecode, Chuffed, CP-SAT, a MIP backend).
