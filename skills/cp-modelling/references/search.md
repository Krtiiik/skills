# Search and optimization

## Principles

- Branch only on the **primary** decision variables; let propagation fix auxiliaries, counts and the objective. [MZN-eff]
- Variable selection matters more than value selection. N-queens, n = 20: `input_order` 20,511 failures, `first_fail` 27. [MZN-search]
- **Fail first** for variables: branch where failure is most likely (smallest domain, most constrained), so failures happen high in the tree. [HE80][vBeek06]
- **Succeed first** for values: pick values that lead to a solution, or toward a better objective. [vBeek06]

## Variable selection

| Heuristic | Picks | Use |
|---|---|---|
| `first_fail` (dom) | smallest domain | default on classic CP solvers [HE80] |
| `dom_w_deg` | smallest domain / weighted degree; a constraint's weight grows each time it fails | robust default with restarts; focuses on the hard core [BHLS04] |
| impact-based | the variable whose assignments shrink the search space most | with restarts [Ref04] |
| activity-based | the variable whose domain propagation changes most often | robust black-box choice [MvH12] |
| `smallest` / `largest` | smallest or largest value in the domain | when the value is the objective, e.g. earliest start first in scheduling |
| `input_order` | array order | only when the order encodes knowledge (a priority rule) |

## Value selection

- `indomain_min` / `indomain_max`: toward the better objective (`indomain_min` on start times for makespan).
- `indomain_split`: halve the domain; for large numeric domains (costs, loads).
- `indomain_random`, `indomain_median`: with restarts.
- Value from the best known solution (solution-based phase saving): imitates LNS inside a complete solver. MiniZinc `warm_start`, CP-SAT `add_hint`. [DCS18]

## MiniZinc search annotations

```minizinc
solve :: seq_search([
    int_search(start, smallest, indomain_min),
    int_search([makespan], input_order, indomain_min)])
  minimize makespan;
```

- `seq_search` runs phases in order; `bool_search`, `float_search` for other types. Solvers ignore annotations they do not support; search is not part of the model's meaning. [MZN-search]
- Use one restart annotation only; two give undefined behaviour.

## Restarts and randomization

- Complete backtracking search shows heavy-tailed run times: a few runs take orders of magnitude longer than the median. Restarts with randomization cut them off (speed-ups up to two orders of magnitude). [GSCK00]
- Restart only a search that changes between runs (randomized values, `dom_w_deg`, activity, impact). A deterministic static search repeats the same tree.
- Prefer Luby restarts without prior knowledge; they are optimal up to a log factor for unknown run-time distributions. [LSZ93]

```minizinc
solve :: int_search(q, dom_w_deg, indomain_random) :: restart_luby(100) satisfy;
```

- Consider limited discrepancy search when the value heuristic is good but early mistakes are costly. [HG95]

## Learning solvers: default search first

- On LCG and CP-SAT solvers (Chuffed, OR-Tools CP-SAT), start with the default search: activity-based (VSIDS) heuristics, learning, restarts and portfolios usually beat a static user strategy. [CPSAT-Primer][MZN-solvers]
- With Chuffed or CP-SAT under MiniZinc, if you give a search annotation, also allow free search (`-f`) so the solver alternates between your strategy and its own. [MZN-solvers]
- CP-SAT follows `add_decision_strategy` strictly only with `search_branching = FIXED_SEARCH`.
- Write a custom search for a learning solver only for knowledge the solver cannot discover (a dispatch rule), and measure it against the default.

## Hints and warm starts

- Give a hint when a similar problem was solved before, or the solver struggles to find a first solution.
- MiniZinc: `warm_start(x, vals)` (`<>` for unknown), inside `seq_search` for CP solvers; some MIP backends support it. [MZN-search]
- CP-SAT: give **complete** hints; check feasibility with `fix_variables_to_their_hinted_value`. Wrong hints mislead search. [CPSAT-Primer]

## Objective formulation

- Bound the objective tightly, from a quick heuristic solution or a relaxation. Huge objective domains slow bound propagation and can overflow. [MZN-eff]
- Min-max: `obj >= x[i]` for all i, then minimise obj; better than `obj = max(x)`. Cost functions: `y >= f(x)` when minimising, `y <= f(x)` when maximising. [CPSAT-Primer]
- Keep coefficients small integers; scale decimals only as far as needed.
- Lexicographic objectives: solve in stages. Optimise the first, fix it (or bound it within a tolerance), then optimise the next, using the previous solution as a hint. Weighted sums for lex order need large weights, which weaken propagation and risk overflow. [CPSAT-Primer]

## Branch and bound

- After each solution with value t, the solver adds `obj < t` (minimising); the last solution is optimal when the rest is infeasible. The **optimality proof** is an infeasibility proof and is often the hard part. [Smith08]
- Add known lower bounds as constraints (`makespan >= max machine load`, critical path, energy / capacity), so the solver recognises an optimum as soon as it finds one. [Smith08][Hooker06]
- Branch toward good objective values early so the incumbent improves fast and pruning grows.
- With tight bounds and cheap checks, branching on the objective from its best value upward makes the first solution optimal.

## Large neighbourhood search (LNS)

- For instances complete search cannot finish: keep most of the incumbent fixed, free a structured part, and re-solve that part with CP. [Sha98][PR10]
- Design neighbourhoods from structure: related customers (close in space or time), a time window, one machine, a high-cost region. Use several neighbourhoods and choose adaptively.
- Give each iteration a time or failure limit; shrink the neighbourhood when it times out, grow it when it finishes fast.
- MiniZinc: `on_restart` library (`basic_lns`, `round_robin`) or Gecode `relax_and_reconstruct(x, pct)`. CP-SAT runs LNS workers automatically with two or more workers. [MZN-onrestart][CPSAT-Primer]
- Always set a time limit and report the status honestly: OPTIMAL and FEASIBLE differ. Use a gap limit when a proven gap is enough.

## Mistakes

- Branching on auxiliaries or the objective before the primary decisions.
- Restarts with a deterministic static search; two restart annotations.
- A rigid custom search on a learning solver without free search.
- Incomplete or infeasible hints.
- Re-solving with the previous objective bound as a hard constraint in CP-SAT; use a hint instead.
- Tuning solver parameters before improving the model.
- Treating FEASIBLE as OPTIMAL.
