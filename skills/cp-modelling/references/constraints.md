# Constraints

## Global constraints

Prefer a **global** over a hand-written decomposition. It sees the whole substructure, so it prunes values no part of a decomposition can see, and fails earlier. Example: `x1, x2 in {1,2}`, `x3 in {1,2,3}`. Pairwise `!=` prunes nothing; domain-consistent `all_different` fixes `x3 = 3`. A global is also more compact and easier to check. [Reg94][vHK06]

- A global fixes the **meaning**, not the propagation strength. The same global can be domain-, bounds- or value-consistent, or silently decomposed, depending on the solver. Check the solver docs. [MZN-fzn]
- A decomposition is as strong as the global when its parts form a chain with no cycle (`regular` as a chain of transition tables; a single `among`/`count`). It loses strength where counting constraints overlap (`sequence`, `global_cardinality`). [BCP04]
- No polynomial-size decomposition gives domain consistency for `all_different` or `nvalue`. [BKNQW09]
- On learning solvers (LCG, CP-SAT) a decomposition can match or beat the global, because the solver learns over the intermediate literals (cumulative decomposition in LCG; pairwise `!=` beat `add_all_different` on one CP-SAT graph-colouring model). Use the global by default; measure before you replace it. [Sch09][CPSAT-Primer]
- Strong propagation is per constraint. Two domain-consistent constraints that share variables are not domain-consistent together; implied constraints or a channelled second viewpoint recover cross-constraint reasoning. [Bes06]

### Consistency levels in practice

| Level | Keeps a value if... | Typical use |
|---|---|---|
| Domain (GAC) | it extends to a solution using values in the other domains | tight problems, small domains: permutations, Sudoku |
| Bounds(Z) | the bounds have integer supports inside the other ranges (holes ignored) | usual "bounds consistency" of `all_different` |
| Bounds(R) | the bounds have real supports | what linear constraints get |
| Value (forward checking) | prune only on fixed variables | pairwise `!=` |

[Bes06][CHLS06]

- Choose domain consistency for small, tight domains and bounds consistency for large numeric domains (times, loads). In MiniZinc, request it with `:: domain` / `:: bounds` where the solver honours them. [vH01][MZN-glob]
- Linear constraints ignore holes and integrality: `2*x + 2*y = 7` is not found infeasible by propagation. State parity or holes explicitly (domain, `mod`, table). [CHLS06]

### Catalogue

MiniZinc names; CP-SAT names in brackets. Index sets: MiniZinc uses the array's index set (usually 1..n), CP-SAT is 0-based. For any global not listed here, look up its semantics, filtering and decomposition in the Global Constraint Catalog. [GCC]

**Distinctness and counting**
- `all_different(x)` [`add_all_different`]: pairwise distinct. Assignments, permutations, Latin squares. Matching-based domain consistency or O(n log n) bounds consistency. If n equals the number of values it is a permutation: consider `inverse` to a dual viewpoint. [Reg94][LQTvB03]
- `all_different_except_0(x)`, `all_different_except(x, S)`: distinct except the listed values; for optional assignment with 0 as "none". Often propagates weaker than plain `all_different`. [MZN-glob]
- `global_cardinality(x, cover, counts)` or `(x, cover, lb, ub)`: how often each value occurs. Shift coverage, value usage limits. Flow-based domain consistency on x, bounds only on counts. The plain form is **open**: values outside `cover` are free; use `global_cardinality_closed` to forbid them. [Reg96][MZN-glob]
- `among(n, x, V)`, `count(x, y) = c` (`count_eq`, `count_leq`, `count_geq`): how many x take a value in V / equal y. Demand constraints. `at_least`, `at_most`, `exactly` are deprecated. Many overlapping `among`s lose strength: use `global_cardinality` or a sliding constraint. [MZN-glob]
- `nvalue(n, x)`: number of distinct values. Minimise colours, vehicles or resources used. Domain consistency is NP-hard; solvers give weak lower bounds, so add your own (a clique size for colouring). [BHHW04]

**Array access and channelling**
- `element` (`v = a[i]` with variable i) [`add_element`]: cost or duration that depends on a decision; replaces case disjunctions. Cheap domain consistency for constant `a`. In MiniZinc, an out-of-range `a[i]` makes the enclosing Boolean context false (relational semantics): at the root it restricts i, inside `\/` or `not` it silently falsifies that part. Constrain i explicitly. [MZN-pred]
- `inverse(f, g)` [`add_inverse`]: `f[i] = j <-> g[j] = i`. Channels successor/predecessor, task-to-slot/slot-to-task. Implies `all_different` on both sides. [MZN-eff]
- Boolean channelling (`b[i,j] <-> x[i] = j`, `int_set_channel`, `link_set_to_booleans`): when both "which value for x" and "how many take j" views are natural. On CP-SAT, a Boolean matrix with `exactly_one` per row and column usually beats `element`/`inverse`. [CPSAT-Primer]

**Extensional**
- `table(x, T)` [`add_allowed_assignments`, `add_forbidden_assignments`]: x is one of the rows of T. Arbitrary relations on few variables: compatibility, multi-key lookup, nonlinear arithmetic on small domains. Compact-table gives domain consistency. [Dem16]
- `regular(x, Q, S, d, q0, F)`: x is accepted by a DFA (states 1..Q, symbols 1..S, `d[state, symbol]`, state 0 = fail). Shift patterns ("after night comes rest", "at most 3 nights in a row"), stretch rules. Domain consistency in O(n·|d|). Missing transitions must be 0. `regular_nfa` for NFAs. [Pes04][MZN-ext]
- `cost_regular`: `regular` plus the sum of transition costs; soft rostering patterns. `mdd` when the allowed set shares prefixes and suffixes. [DPR06][CY10]
- `sliding_sum(low, up, k, x)` (the literature's `sequence`/`among_seq`): every window of k consecutive values sums between low and up. Car sequencing, workload smoothing. A set of per-window `among`s is weaker than a dedicated propagator. MiniZinc has no `sequence` or `stretch`; encode stretch with `regular`. [vH06seq][MZN-glob]

**Scheduling and packing**
- `cumulative(s, d, r, c)` [`add_cumulative` on intervals]: running demand never exceeds capacity. Renewable resources. Time-table, edge-finding and energetic reasoning; pruning is partial. Keep start bounds tight; block a variable capacity profile with fixed dummy tasks. [AB93][BC94]
- `disjunctive(s, d)` [`add_no_overlap`]: unary resource. Edge-finding, not-first/not-last, detectable precedences in O(n log n). Far stronger than pairwise `s1+d1 <= s2 \/ s2+d2 <= s1`. MiniZinc `disjunctive` lets zero-duration tasks overlap; `disjunctive_strict` does not. [Vil04][MZN-glob]
- `diffn(x, y, dx, dy)` [`add_no_overlap_2d`]: rectangles do not overlap. Weak alone; add `cumulative` on each axis projection. Zero-size rectangles may overlap. [BC94][SO08]
- `bin_packing_load(load, bin, w)`, `bin_packing_capa`: item-to-bin with capacities and exposed loads. Shaw's pack: knapsack reasoning per bin plus a bin-count bound. If decomposed, add `sum(load) = sum(w)`. [Sha04]
- `knapsack(w, p, x, W, P)`: weight and profit sums. Most solvers decompose into two linear sums. [Tri03]

**Routing and graphs**
- `circuit(succ)` [`add_circuit` on arc literals]: one Hamiltonian cycle. TSP-like sequencing. `all_different` plus subtour elimination; add predecessor variables with `inverse` for more pruning; cost via `element` on a distance matrix. [CL97]
- `subcircuit(succ)`: circuit on a subset; `succ[i] = i` means "not visited". Set `dist[i,i] = 0`. [MZN-glob]
- `path`, `reachable`, `connected`, `tree`: subgraph choice over Boolean node and edge variables. Support is uneven; CP-SAT has `add_multiple_circuit` for VRP. [MZN-glob][ORT]
- `network_flow`, `network_flow_cost`: flow conservation; linear, so MIP backends do well. [MZN-glob]

**Ordering and extremes**
- `lex_lesseq`, `lex_less`, `lex2`, `lex_chain_*`: symmetry breaking (see `symmetry.md`). Linear-time domain consistency. [Fri02]
- `value_precede_chain`, `seq_precede_chain`: interchangeable values (see `symmetry.md`). [LL04]
- `increasing`, `strictly_increasing`, `sort(x, y)`: identical objects; sorted views.
- `minimum`, `maximum` [`add_min_equality`, `add_max_equality`], `arg_min`, `arg_max` (first index on ties). When minimising a maximum, `forall(i)(end[i] <= ms)` is enough and propagates better than `ms = max(end)`. [CPSAT-Primer]
- Boolean structure: `sum(b) <= 1`, `bool_clause` [`add_at_most_one`, `add_exactly_one`, `add_bool_or`]: cheap and strongly propagated.

## Tables: when to compile

- Compile a sub-problem into a table when it has few variables (arity 2 to 5), small domains, and is awkward to state: nonlinear arithmetic, a disjunction of conjunctions, a multi-key lookup. The table gets domain consistency; the original expression usually does not. [Dem16]
- Estimate the size first (rows × arity, at worst the product of domain sizes). Keep it to thousands or low hundreds of thousands of rows; above that use `regular`/`mdd` or keep the constraint intensional.
- Use a forbidden-tuples table when forbidden tuples are few.
- Build tables from instance data in preprocessing, never by enumerating solutions of the whole problem.

```minizinc
% weak: (x=1 /\ y=2) \/ (x=3 /\ y=5) \/ (x=4 /\ y=1)
constraint table([x, y], [| 1,2 | 3,5 | 4,1 |]);
```

## Reification, logic and disjunction

- Reified `b <-> C` must enforce C, enforce not C, and detect entailment. Most globals have no reified propagator; MiniZinc then uses the reified decomposition, which is large and weak. Keep globals at the root context. [MZN-fzn]
- Prefer **half-reification** `b -> C` when one direction is enough; MiniZinc picks `_imp` versions in positive contexts. In CP-SAT use enforcement literals (`only_enforce_if`). Enforced `circuit`, `routes`, `no_overlap`, `no_overlap_2d` and `cumulative` can be less efficient in CP-SAT. [FSS11][ORT]
- Disjunction prunes nothing until one side is false. Reformulate:
  - one variable, several values → domain: `x in {3, 7}`;
  - a choice among parameter cases → `element` with a choice variable;
  - a disjunction of conjunctions on few variables → `table`;
  - "task i before j or j before i" on a resource → `disjunctive` / `cumulative`;
  - "task runs on machine A or B" → optional intervals (presence literals) on each machine plus exactly one presence; in MiniZinc `alternative` with `opt` variables. [LR08][ORT]
- Use reified Booleans as a modelling device only for counting and soft constraints, and prefer the counting global (`count`, `among`) that does the same with one propagator.

```minizinc
var index_set(cost): choice;
var int: c = cost[choice];   % element instead of a disjunction of cases
```

## Linear and arithmetic constraints

- Give every variable tight explicit bounds, including `let` locals and the objective. Unbounded intermediates get default bounds that overflow or propagate nothing. [MZN-eff]
- Replace big-M (`s1 + d1 <= s2 + M*(1-b)`) with an implication (`b -> s1 + d1 <= s2`) or a scheduling global. Big-M propagates nothing until b is fixed and invites overflow. [CPSAT-Primer]
- Scale fractional data only to the precision the problem needs. One CP-SAT model went from 0.02 s to over 15 min when its resolution was scaled ×10,000. [CPSAT-Primer]
- Write sums of Booleans as cardinality constraints (`sum(b) <= k`, `count`, at-most-one); learning solvers handle these well.
- Prefer linear and Boolean constraints over `*`, `div`, `mod`, `pow`, which propagate weakly. Linearise products of Booleans (`p -> x`, `p -> y`, `x /\ y -> p`). Keep 0 out of every divisor's domain.
- Replace `m = max(x)` with `x[i] <= m` when m is only minimised (symmetric for min/maximise).

## Implied (redundant) constraints

An **implied** constraint follows from the model, so it removes no solution; it only prunes earlier. This separates it from symmetry and dominance breakers, which remove solutions. [Smith06][Walsh-patterns]

How to find them:
- Look at partial assignments search visits that are "obviously wrong", and ask which constraint would refute them earlier. [Smith08]
- **Sum over everything**: magic series `s[i]` counts occurrences of i, so `sum(s) = n` and `sum(i * s[i]) = n` (failures for n = 16 fell from 117 to 14). Coverage totals: sum of demands = sum of shifts worked. Bin packing: `sum(load) = sum(w)`. [MZN-eff]
- **Prefix and suffix counts**: in car sequencing, the cars with option o left over after a prefix must fit into the remaining slots. [Smith08][RP97]
- **Distinctness bounds**: Golomb ruler, `d[i,j] >= (j-i)*(j-i+1) div 2`. [SSW00]
- **Projections**: 2-D packing gets `cumulative` on each axis. Tasks whose combined demand exceeds capacity cannot overlap: add `disjunctive` over them. [SO08]
- **Cliques**: `all_different` on maximal cliques of a `!=` graph.
- **Relaxation bounds** on the objective: critical path, total energy / capacity, LP or assignment relaxation. [Hooker06]
- **Auxiliary counts** that expose a quantity worth reasoning about (rings per node, items per bin).

When they help:
- Prefer an existing global that subsumes them; implied constraints often stand in for a global that does not exist. [Smith08]
- They act only if search reaches the variables they touch: an implied constraint on slots the search fills last does nothing early.
- With an LP inside (MIP backends, CP-SAT), add constraints that tighten the linear relaxation; enforcement-literal constraints relax badly. [CPSAT-Primer]
- Add one at a time and measure failures and time on several instances. Wrap each in `redundant_constraint(...)` so it can be switched off with `-D mzn_ignore_redundant_constraints=true`. [MZN-eff]

## Soft constraints and preferences

- One violation variable per soft constraint, penalised in the objective. With a Boolean, half-reify `not viol[i] -> C_i`; minimisation pushes viol to false. [FSS11]
- Use a graded violation when "how much" matters: `viol >= demand - cover, viol >= 0`.
- Use soft globals (soft `all_different`, soft `gcc`, `cost_regular`) where available: they propagate the cost globally. [vHPR06][DPR06]
- Weighted sums: small integer weights, bounded objective.
- Priority levels: solve level by level, fixing each optimum, or use a weighted sum whose weights exceed the range of all lower levels (watch overflow; large weights weaken bound propagation).
- Keep hard rules hard. Soften only rules the user really trades off; an all-soft model prunes nothing.

```minizinc
array[1..m] of var bool: viol;
constraint forall(i in 1..m)(not viol[i] -> load[i] <= cap[i]);
solve minimize sum(i in 1..m)(w[i] * viol[i]);
```

## Mistakes

- Pairwise `!=` instead of `all_different` on tight permutation-like structure; pairwise disjunctions instead of `disjunctive`; `diffn` without axis projections.
- Open `global_cardinality` where values outside `cover` must be forbidden.
- Off-by-one: MiniZinc index sets, CP-SAT 0-based, `regular` state 0 = fail.
- Out-of-range `a[i]` inside a disjunction or negation.
- Globals inside `\/`, `->` or `not`, forcing a reified decomposition.
- Big-M, unbounded variables, large coefficients from scaling or lexicographic weights.
- Tables that enumerate the whole problem, or tables where `regular` would be exponentially smaller.
- Expecting linear propagation to detect parity or holes.
- `subcircuit` without `dist[i,i] = 0` and visit Booleans that respect the self-loop.
- Making every rule soft.
