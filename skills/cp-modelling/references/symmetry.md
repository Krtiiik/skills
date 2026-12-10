# Symmetry and dominance

A **symmetry** maps solutions to solutions. Breaking it pays twice: the solver skips symmetric solutions and, more important, symmetric copies of *failed* subtrees. The gain is largest for infeasible instances, optimality proofs and all-solution enumeration, and smallest for "find one solution". [GPP06][Wal12]

## Classify before you break

The breaker depends on the class. [GPP06][Wal12]

- **Variable symmetry**: permuting variables keeps solutions (identical machines, interchangeable people, rows or columns of a matrix).
- **Value symmetry**: permuting values keeps solutions (colours, bin indices, group labels, periods where only "same or different" matters).
- **Variable-value symmetry**: acts on both (n-queens rotations in the `q[row] = col` model).
- **Row/column symmetry**: a matrix whose rows and columns can be permuted independently (n!·m! symmetries). Common, with dedicated breakers. [FFH02]
- **Conditional symmetry**: holds only under a partial assignment. Break with `condition -> breaker`. [GKL05]
- **Model-introduced symmetry**: absent from the real problem, added by the encoding: a set stored as an array of k slots (k! orders), unused or padded slots that take any value, auxiliary variables not fixed by the main ones, names for objects the problem does not tell apart. [GPP06][Smith06]

## Find it while modelling

Ask for every array of decision variables, before you write constraints (the answers can change the viewpoint): [GPP06][MZN-eff]

- Are some objects **indistinguishable**, with the same data in every parameter array? Their variables are interchangeable.
- Are some **resources interchangeable** (colours, bins or vehicles with the same capacity and cost, staff with the same skills and no individual preferences)? Their indices, used as values, are interchangeable.
- Is there **geometry**: reflections, rotations, reversal of a sequence, rotation of a cycle?
- Does the **objective** stay the same under the mapping? If not, the mapping is not a symmetry of the optimization problem. It can still be a dominance (below).

Check candidates against the data, not the names: two vehicles with equal capacity but different fixed cost are not interchangeable. Automatic detection exists (instance graph automorphism; CP-SAT presolve with `symmetry_level`), but use it as a check, not a replacement. [Pug05a][ORT]

## Remove it in the model first

A viewpoint with no symmetry needs no breakers and cannot fight the search. [GPP06][Smith06]

- Use **set variables** for groups of indistinguishable members, not arrays of slots.
- **Count instead of name**: for identical items, decide how many of each type go where (`n[type, bin]`), not which item goes where.
- Pick the **dual viewpoint** when the values are what is interchangeable, or channel two viewpoints and post breakers on the side where they are simple.
- An array that encodes a set: make it strictly increasing. Unused slots: fix them to a canonical value and put used slots before unused ones. Auxiliary variables of an absent object: fix them to a constant.

## Static breakers

All named breakers derive from **lex-leader**: fix one variable order, and for each symmetry g post `X ≤lex g(X)`, which keeps the lex-smallest solution of each class. It is sound and complete, but needs one constraint per symmetry, so post a subset (generators, adjacent swaps). That is **partial** breaking and still sound. Breakers derived from the **same** variable order combine safely. [CGLR96][Wal12]

| Symptom | Breaker |
|---|---|
| k identical objects, one scalar variable each | `x[i] <= x[i+1]`; `<` if they must differ [GPP06] |
| Identical objects with vector state (rows) | `lex_lesseq` between adjacent identical rows [FFH02] |
| Matrix with interchangeable rows and columns | double-lex `lex2(x)`; try snake-lex if weak [FFH02][GMR09] |
| Labels with no meaning (colours, group ids, identical bins as values) | value precedence: `seq_precede_chain(x)` or `value_precede_chain(order, x)` [LL04] |
| Labels interchangeable only inside classes | one `value_precede_chain` per class; never mix classes in one chain [LL06] |
| Set variables with interchangeable labels | set version of `value_precede_chain` [LL04] |
| All-different variables with a variable-symmetry group | a linear number of `x[i] < x[j]` from a stabiliser chain [Pug05c] |
| Sequence or ruler with reversal symmetry | `lex_lesseq(x, reverse(x))`, or "first gap < last gap" [MZN-eff] |
| Board with rotations and reflections | `var_sqr_sym(board)`; channel to a 0/1 board if needed [MZN-glob] |
| Graph colouring, cheap partial break | fix one large clique to colours 1..k (and no conflicting chain) [GPP06] |
| Identical bins or machines with loads | `load[b] >= load[b+1]` where capacities are equal, used before unused [GPP06] |
| Swap that keeps feasibility and strictly improves | dominance constraint (below) [CS12] |

```minizinc
array[1..m, 1..n] of var 0..1: x;
constraint symmetry_breaking_constraint(lex2(x));            % rows and columns
array[Nodes] of var 1..k: colour;
constraint symmetry_breaking_constraint(seq_precede_chain(colour));
```

- Use **strict** lex or `<` only when ties are impossible; otherwise you remove solutions. [FFH02]
- Order only the dimensions that are really symmetric.
- MiniZinc `lex_chain_*` on a 2-D array orders the **columns**; to order rows, pass the transpose or post `lex_lesseq(row(x,i), row(x,i+1))`. [MZN-glob]
- Double-lex is incomplete, but in practice it leaves few symmetric solutions (about 1 to 7 per class on EFPA instances). Complete row/column breaking is NP-hard in general. [Wal12][KNW10]
- **Variable plus value breakers together**: post value precedence on the same variable order as the lex constraints. This is safe when the values split into interchangeable classes. Other combinations (lex on variables plus a general value-symmetry method) can remove every solution of a class. [KNW10][Wal12]

## Match the breakers to the search

Lex-leader keeps the **smallest** solution in its variable order. Branch on the variables in that order with min-value first; otherwise the breakers cut the solutions the heuristic reaches first and the first solution arrives later. [GPP06][Wal12]

- If the heuristic must go another way (max-first, another order), change the breaker: any symmetry applied to a sound breaker set is again sound, so `≥lex`, reversed order or Gray-code orders are legal. Pick the one that agrees with search and objective. [KW10][NW13]
- With a dynamic heuristic (dom/wdeg, activity, impact) you cannot align: use weak static breaking (a few orderings) or a dynamic method. [Wal12]

## Dynamic methods

- **SBDS** adds, after a failed `var = val`, the symmetric nogoods for each listed symmetry. **SBDD** prunes a node whose symmetric image is dominated by an explored subtree; it needs only a dominance checker and scales to huge groups. **Dynamic lex** posts lex constraints in the order search picks variables. [GS00][FSS01][Pug06]
- Prefer them with a dynamic heuristic, a huge group, or when the first solution must come fast. Prefer static breakers when you want propagation or the solver lacks the dynamic method.

## Dominance breaking

Dominance generalises symmetry for optimization: prune assignments that are provably no better than another feasible assignment. It prunes without an objective bound. [CS12][CS15]

Hand recipe [CS12]:
1. Pick a mapping σ that might improve a solution: swap two variables or values, move or reverse a subsequence, shift a task earlier.
2. Find `scond`: when σ(solution) is still feasible.
3. Find `ocond`: when σ(solution) is strictly better.
4. Post `not (scond /\ ocond)`, simplified. Each dominance constraint is optional: drop any that propagates too slowly.

Templates: knapsack, item i weighs at least as much as j and is worth less → `x[i] <= x[j]`; scheduling with a regular objective → each task starts at 0 or at the end of another task (left shift); rostering → forbid same-day shift swaps between two nurses that would satisfy more preferences. [CS12]

- To combine several dominance and symmetry breakers safely, derive **all** of them from one strict order, the refined objective `lex(f, x1..xn)`. Breakers proved one at a time from different orders can loop and remove every optimum. [CS12]
- Short nogoods are enough: automatic dominance breaking with 2 to 4 variable nogoods gave up to three orders of magnitude speed-up. By hand, list swaps of two or three variables and forbid each one that is feasible and strictly better. [LZ20]

## Learning and LNS solvers

- Nogood learning in LCG solvers already does some dynamic dominance breaking. On RCPSP, static dominance constraints made LCG **slower**. Static breakers can also conflict with activity-based search. [CS12][CBMS14]
- CP-SAT detects and breaks symmetry itself in presolve and search (`symmetry_level`); that presolve breaking can make your solution hints infeasible. [ORT][CPSAT-Primer]
- On these solvers, start without breakers and add them only if a measurement shows a gain.

## How much to break

- Start with cheap partial breaking that agrees with the search order: order identical objects, value precedence on labels, double-lex on matrices. [Wal12]
- Add stronger breaking only when measurement shows symmetric search remains (long optimality or infeasibility proofs, many equal-cost solutions).
- Wrap every breaker in `symmetry_breaking_constraint(...)` so it can be switched off with `-D mzn_ignore_symmetry_breaking_constraints=true`, and compare with and without on several instances and each target solver. [MZN-eff]
- Test that you did not break too much: enumerate all solutions of tiny instances and compare with known class counts (n-queens, n = 1..10, all symmetries broken: 1, 0, 0, 1, 2, 1, 6, 12, 46, 92). [MZN-eff]

## Mistakes

- Breaking a symmetry that the data does not have (objects that differ in capacity, cost, release date, skill).
- Breaking a symmetry of the constraints that changes the objective.
- Breakers from different variable orders, for example a fixed clique plus a precedence chain on a node order that does not start with that clique.
- Strict ordering where ties are feasible; ordering a dimension that is not symmetric.
- Breakers that fight the heuristic (symptom: smaller tree, but the first solution arrives later).
- Complete breaking whose propagation costs more than it saves.
