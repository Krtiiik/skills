# Problem classes

Cross-class rule: choose the viewpoint that makes the core constraint a single global (`disjunctive`/`cumulative`, `regular`, `bin_packing_load`, `circuit`, `diffn`), and channel a second viewpoint when constraints are natural in both. [HSW04][CLW97]

## Scheduling (job-shop, flow-shop, open-shop, RCPSP)

- **Variables:** Start time `s[i]` per activity with fixed duration; release dates and deadlines go into the domain `r[i]..dl[i]-d[i]`. Interval variables (CP-SAT, CP Optimizer) carry start, end, size and an optional presence literal. Sequence/rank variables per machine for sequence-dependent setups. Time-indexed `x[i,t]` only for small horizons or time-dependent costs (it suits MIP). [BLPN01][LRSV18]
- **Constraints:** Precedence `s[i] + d[i] <= s[j]`; generalised lags `s[j] - s[i] >= l[i,j]` (negative l gives maximum lags). Unary machine: `disjunctive` / `no_overlap`. Renewable resource: `cumulative`. Multi-mode or alternative machines: one optional interval per mode, linked by `alternative` (exactly one present). Setups: `no_overlap` with a transition matrix, or successor model with `element` on the setup matrix. Breaks and calendars: fixed dummy tasks that occupy the resource, or domain holes. [SFSW13][Vil04][LRSV18]
  - Job-shop: chain precedences per job, one `disjunctive` per machine. Open-shop: `disjunctive` per machine **and** per job. Permutation flow-shop: one permutation channelled to starts on every machine. RCPSP: precedences plus one `cumulative` per resource.
- **Implied:** Tasks whose combined demand exceeds capacity cannot overlap: `disjunctive` over them. Makespan ≥ critical path, ≥ ceil(total energy / capacity) per resource, ≥ max machine load, ≥ max job length. [BLPN01]
- **Symmetry:** Identical tasks (same data, same predecessors and successors): `s[i] <= s[j]`. Identical parallel machines as values: value precedence. For **regular** objectives (makespan, tardiness) searching only active schedules is complete (left-shift dominance); not for earliness or levelling. [BLPN01][CS12]
- **Objective:** Makespan via `end[i] <= makespan`; weighted tardiness `sum(w[i] * max(0, end[i] - due[i]))`; max lateness. Initial horizon: sum of durations or a heuristic schedule.
- **Search:** `int_search(s, smallest, indomain_min)` (set-times). Job-shop: rank tasks on the most critical machine. Learning solvers: activity-based search with restarts beats fixed heuristics on RCPSP. Large instances: LNS freeing a time window or a random task subset. [BLPN01][SFSW11]
- **Pitfalls:** Pairwise disjunctions instead of `disjunctive`; huge horizons in time-indexed models; "duration 0 when absent" for optional tasks in non-strict `disjunctive` (a zero-length task fits anywhere: use presence literals); confusing work duration with elapsed length across breaks.

```minizinc
constraint forall(j in JOB, k in 1..m-1)(s[j,k] + d[j,k] <= s[j,k+1]);
constraint forall(mc in MACH)(disjunctive(
  [s[j,k] | j in JOB, k in TASK where mach[j,k] = mc],
  [d[j,k] | j in JOB, k in TASK where mach[j,k] = mc]));
constraint forall(j in JOB)(s[j,m] + d[j,m] <= makespan);
```

## Rostering and timetabling

**Nurse rostering / shift scheduling**
- **Variables:** Employee × day matrix `x[e,d] in SHIFT ∪ {OFF}`; alternatively Booleans `y[e,d,s]`. Channel a coverage viewpoint (counts per day and shift). [CLW97]
- **Constraints:** Coverage per day: `global_cardinality` on each column. Per-employee patterns (forbidden successions, min/max consecutive days, full weekends): one `regular` per row; prefer several small automata over one product automaton. Windows ("≤ 5 work days in any 7"): `sliding_sum`. Totals: `count` with bounds. [Pes04]
- **Implied:** Sum of coverage over all days = sum of shifts worked by all employees.
- **Symmetry:** Employees with identical skills, contracts and no individual preferences: lex-order their rows. Rotating rosters: fix where the pattern starts.
- **Objective:** Weighted soft violations (`cost_regular`, soft gcc); fairness as min-max penalty or spread. [DPR06][MBL09]
- **Search:** Employee by employee or day by day with first-fail; LNS freeing some employees or a block of days. Very large instances: column generation with `cost_regular` pricing.
- **Pitfalls:** Ignoring history (the automaton's start state comes from the previous period); hard-coding soft rules, which makes real instances infeasible.

```minizinc
array[EMP, DAY] of var 1..S: x;              % S includes OFF
constraint forall(d in DAY)(global_cardinality(col(x,d), SH, lo[..,d], hi[..,d]));
constraint forall(e in EMP)(regular(row(x,e), Q, S, delta, q0, F));
```

**Course timetabling**: `slot[e]` and `room[e]` per event. Post `all_different` on cliques of the conflict graph (shared students or teacher), not pairwise `!=`; it is graph colouring with extras. Room clash: `all_different([slot[e] * R + room[e] | e in EVENT])`. Availability and room features via domains or `table`. Soft: idle gaps, late slots, spreading lessons. Search: most constrained event first (DSATUR-like). [Bre79]

**Sports scheduling**: round robin with `opp[t,r]`, an `inverse` per round and `all_different(opp[t,..])`; or a period × week grid with a match-id per slot linked by `table` and `all_different` over match ids. Breaks (two home or two away games in a row): at least n−2 in a single round robin; "schedule first, then breaks" or the reverse. Symmetry: team relabelling (fix round 1), round permutation, home/away mirror. Odd n needs a dummy team. [Hen01][Reg01]

## Assignment and packing

**Assignment / matching**
- **Variables:** `x[i] in RES`; one-to-one → `all_different(x)`; bijection → also `y[r] in ITEMS` with `inverse(x, y)`; branch on whichever side is better. [HSW04]
- **Objective:** `sum(i in ITEMS)(c[i, x[i]])` via `element`. CP bounds this weakly; assignment-relaxation reduced-cost filtering is the classic fix, and MIP does this natively. [FLM02]
- Generalised assignment (agent-dependent weights): one capacity sum per agent; `bin_packing` does not apply.

**Bin packing**
- **Variables:** `bin[i] in BINS` plus `load[b]`. **Constraints:** `bin_packing_load(load, bin, w)`. **Implied:** `sum(load) = sum(w)`; number-of-bins lower bounds. [Sha04]
- **Symmetry:** Bins interchangeable: sort items by decreasing weight and use value precedence on `bin`, or `load[b] >= load[b+1]`, never both without checking compatibility. Equal-weight items: `bin[i] <= bin[i+1]`.
- **Objective:** Minimise `max(bin)` or the count of non-empty loads. With identical bins both give the same optimum; `max(bin)` equals the bins used in every solution only with value precedence.
- **Search:** Largest item first, lowest-index bin first (mimics first-fit decreasing).

**Knapsack**: `knapsack(w, p, x, W, P)`. Pure 0/1 knapsack with large coefficients is MIP or dynamic programming territory; CP pays off with many side constraints. Dominance: item i at least as heavy and less valuable than j gives `x[i] <= x[j]`. [CS12]

**2-D packing**
- **Variables:** Lower-left corners `x[i], y[i]`; orientation Boolean with variable width and height if rotation is allowed.
- **Constraints:** `diffn(x, y, w, h)`. **Implied:** `cumulative(x, w, h, H)` and `cumulative(y, h, w, W)`: very strong when there is little waste.
- **Search:** Assign all x coordinates first (largest first, interval splitting), then y; this solved open square-packing instances with >1000× speed-up. **Symmetry:** Restrict the largest rectangle to one quadrant; order identical rectangles. [SO08]

**Facility location**: `open[w]` Booleans and `supplier[c] in W`; link with `open[supplier[c]]`; capacity by `count` or `global_cardinality`. Implied: `sum(cap[w] * open[w]) >= number of customers`. Pure uncapacitated location and set covering are MIP problems; CP pays off with side constraints.

## Routing, puzzles and graphs

**TSP / VRP**
- **Variables:** Successor `next[i]` with `circuit` (TSP), or `subcircuit` / one giant circuit through duplicated depots (start and end node per vehicle, `next[end_k] = start_{k+1}`). Accumulators propagate route decisions: `veh[next[i]] = veh[i]`, `load[next[i]] = load[i] + q[next[i]]`, `t[next[i]] >= t[i] + svc[i] + dist[i, next[i]]`, with time windows in the `t` domains. Alternatives: position model (`pos[k]`, `all_different`; no subtours, weak cost bounds) or a scheduling view (visits as intervals with travel transitions; strong for tight windows). [Kilby06][PGPR98]
- **Implied:** Capacity as bin packing: `bin_packing_load(vload, veh, q)`. Cost lower bound from the minimum outgoing edge per node. Time windows imply precedences (if `latest[a] < earliest[b] + travel[b,a]`, a comes before b).
- **Symmetry:** Identical vehicles: order routes by first customer or by smallest customer index. Symmetric TSP: fix the direction.
- **Search:** LNS is the workhorse: remove related customers (close in space or time) and reinsert with CP search. Tree search: `next` of the most constrained node, nearest neighbour first. [Sha98]
- **Pitfalls:** MTZ-style order variables instead of `circuit`; non-zero self-loop distances with `subcircuit`; time propagated across depot copies (time must reset per vehicle); big-M time windows.

```minizinc
array[NODE] of var NODE: next;                        % one vehicle, depot = node 1
constraint subcircuit(next) /\ next[1] != 1;         % next[i] = i: i not visited
constraint forall(i in NODE)(next[i] != i /\ next[i] in CUST ->   % no time arc back
  t[next[i]] >= t[i] + svc[i] + dist[i, next[i]]);                  % into the depot
solve minimize sum(i in NODE)(dist[i, next[i]]);      % needs dist[i,i] = 0
```

**Graph colouring**: `c[v] in 1..K`; `all_different` on maximal cliques plus `!=` on remaining edges. K ≥ largest clique; fix one large clique to 1..k, or use value precedence (not both on different orders). Minimise `max(c)` or `nvalue`; `max(c)` equals the colours used in every solution only with value precedence. Search: DSATUR (smallest domain, tie by degree), smallest colour first. [Bre79]

**Puzzles and classic benchmarks**
- N-queens: `q[i]` per row; `all_different` on `q`, `[q[i] + i]`, `[q[i] - i]`; 8-fold symmetry; first-fail with middle-out values.
- Sudoku: 27 `all_different`; with domain consistency (`:: domain`) most published puzzles need no search. [Sim05]
- Magic square: `all_different` on all cells; the magic constant `n(n²+1)/2` is implied; 8 symmetries. Large n: local search wins.
- Golomb ruler: `m[1] = 0 < m[2] < … < m[n]`, `d[i,j] = m[j] - m[i]`, `all_different(d)`; implied `d[i,j] >= (j-i)(j-i+1)/2`; mirror symmetry `d[1,2] < d[n-1,n]`. [SSW00]
- Social golfer: `g[p,w]` group of player p in week w (or set variables per group); group sizes by `global_cardinality`; each pair meets at most once. Huge symmetry: fix week 1, lex on weeks and players, value precedence on groups per week. [FFH02]
- Car sequencing: slot classes with `global_cardinality` for production counts; per option, `sliding_sum` on option Booleans; prefix/suffix implied counts; fill from one end, hardest options first. [RP97]
- Steel mill slab design: orders to slabs with `bin_packing_load`, loss via a precomputed table and `element`; slab value symmetry is best broken during search (open only one fresh empty slab), LNS also strong. [GR07]
- Langford pairs: position viewpoint `p[k]` with second copy at `p[k] + k + 1`, dual `num[pos]`, channelled; the viewpoint choice matters mostly for search. [AM18]
- Product configuration: component choices as variables, compatibilities as `table`, optional components with presence Booleans (or a "none" value) and implications.

More problem descriptions and reference models: CSPLib (csplib.org), the MiniZinc benchmarks repository, Hakan Kjellerstrand's model collection, OR-Tools examples.
