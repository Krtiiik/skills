# Viewpoints, variables and domains

A **viewpoint** is a choice of decision variables and their domains; a model is a viewpoint plus constraints. Choosing the viewpoint is the central modelling decision: it fixes which constraints are easy to state, which globals apply, how much symmetry exists and what search branches on. [Smith06][FJHM05]

## Judging a viewpoint

- Prefer the viewpoint in which the constraints are **easiest to state**: easy statements usually map onto globals that propagate well. Magic square: "variables are cells" gives simple constraints; the dual does not. [Smith08]
- Make the variables match the **real decisions**. Open stacks: the true decision is which customer's stack opens next, so a customer-based viewpoint beats a product-sequence one. [Smith08]
- Count the **symmetry** the viewpoint introduces. Interchangeable objects as values add factorial symmetry: in car sequencing assign car *classes* to slots and count them, not individual cars. [Smith08]
- Prefer fewer variables (especially fewer functionally defined ones), smaller domains, more direct constraints and more globals. Then check how search behaves on it. [MZN-eff]
- Integer and set viewpoints usually propagate better than a Boolean 0/1 matrix on a classic solver. For CP-SAT and MIP backends the Boolean matrix is often the better choice. [Smith08][CPSAT-Primer]
- One viewpoint can be best for propagation and another best for search. Langford's problem: the positional model propagates best, but a channelled model branching on the direct variables gives the smallest search. [AM18]
- Write at least one alternative viewpoint before you optimise the first. [Smith08]

## Common viewpoint pairs

| Pair | First | Second | Note |
|---|---|---|---|
| Primal / dual | item → value (`slot[exam]`) | value → item (`exam[slot]`) | for permutations, channel with `inverse` [Walsh01][HSW04] |
| Successor / position | `next[i]`, `circuit` | `pos[k]` or `order[k]` | successor makes arc costs easy; position makes precedences and "k-th" easy |
| Integer / set / Boolean | `x[i] in 1..m` | `S[j] = {i \| x[i] = j}` or `b[i,j]` | sets remove order inside groups (social golfers) [Smith08] |
| Start time / time-indexed | `s[i]` with globals | `x[i,t]` | start time is the CP norm; time-indexed suits MIP and small horizons |
| Assignment / count | which item goes where | how many of each type go where | counting removes item permutation symmetry |

## Domains

- Give every variable a finite, **tight** domain derived from the data. Unbounded `var int` gives weak propagation, overflow risk, and can make the solver fail: in the MiniZinc grocery example Chuffed found nothing until the variables got bounds. [MZN-eff]
- Write index-dependent domains where elements differ: `array[t in Task] of var 0..deadline[t]: end;`. Put release dates and deadlines into domains, not constraints. [MZN-basic]
- Give `let` locals explicit bounds, unless they are defined as equal to an expression (then the compiler infers them). [MZN-eff]
- Derive bounds on auxiliary variables by reasoning (Golomb: `d[i,j] >= (j-i)*(j-i+1) div 2`); smaller domains cut time even when the node count stays the same. [SSW00]
- Restrict a domain only with a true problem fact. A wrong domain silently removes valid solutions and is hard to find. [CPSAT-Primer]
- Use enums and named index sets instead of bare `1..n`, so the compiler catches mixed-up indices. Validate data with `assert(...)`, so bad input fails clearly instead of becoming UNSAT. [MZN-basic]

## Channelling and combined models

- When some constraints are natural in viewpoint A and others in viewpoint B, keep both and link them with a **channel** (`inverse`, `int_set_channel`, `link_set_to_booleans`), not with hand-written reified equalities. [Walsh-patterns][CCLW99]
- For permutations, propagation strength is: domain-consistent `all_different` on one side > channelling constraints > pairwise `!=`; each gap can be exponential in search. [Walsh01][HSW04]
- After adding a channel, drop the constraints it makes propagation-redundant (pairwise `!=` on both sides). Keep an explicit `all_different` only if its stronger pruning pays. [CLS07][Walsh01]
- Choose the branching viewpoint on purpose: the MiniZinc all-interval example takes 126,031 nodes on one viewpoint and 35,245 on the other. The dual also gives value-ordering heuristics. [MZN-eff]
- Channelling costs propagation time; it pays most on problems with much search.

```minizinc
array[1..n] of var 1..n: q;     % column of the queen in row i
array[1..n] of var 1..n: row;   % row of the queen in column j
constraint inverse(q, row);
```

## Auxiliary variables

- Introduce an auxiliary variable for an expression that occurs in many constraints, so they share one propagated domain. Name repeated sub-sums yourself. [Walsh-patterns][SavileRow17]
- Introduce auxiliaries when they make a global possible. Golomb ruler: `d[i,j] = m[j] - m[i]` plus one `all_different(d)` beat quaternary `!=` constraints; with implied constraints, the optimal 10-mark ruler was found 50 times faster. One large global beats many small constraints. [SSW00]
- Define every auxiliary **functionally** from the main decisions. A free auxiliary multiplies the solution count, adds symmetry and wastes search. Detect it by enumerating all solutions of a tiny instance. [MZN-pred]
- Each auxiliary has a cost. Add it only for sharing, a global, or a tighter domain. Avoid hidden-variable and dual binary encodings: fewer nodes, but slower. [SSW00]

## Structured variables

**Sets.** A fixed-size set over universe U has two encodings: occurrence (`array[U] of var bool` with `sum = k`; no symmetry) and explicit (`array[1..k] of var U`; compact when k ≪ |U|, but k! orderings, so add `strictly_increasing`). Variable-size explicit sets need a size variable and fixed dummy values for unused positions. Expert models channel several encodings of the same set. MiniZinc `var set of` works only over int or enum. [FJHM05][MZN-basic]

**Graphs.** Represent a chosen subgraph with node and edge Booleans over fixed `from`/`to` arrays and use the graph globals (`connected`, `reachable`, `tree`, `path`, `dag`, `subgraph`); do not hand-code reachability. Tours use the successor representation with `circuit`/`subcircuit`. [MZN-glob]

**Intervals and optional activities.** Model an activity that may not happen as an **optional** object with a presence literal, not with big-M or "duration 0 when absent". MiniZinc: `var opt` start times with `alternative` and `disjunctive`; CP-SAT and CP Optimizer: optional interval variables. [LRSV18][MSS14]

## Reification, logic and partiality

- Write conditional constraints as implications (`b -> C`, half-reification). Use full reification (`<->`, `bool2int`) only when the Boolean is read elsewhere (counted, in the objective); then both directions are necessary, or the indicator takes values that do not match its meaning. [FSS11][ORT]
- When you write a negated branch by hand, get the integer complement exact: not (`load <= 80`) is `load >= 81`. [ORT]
- Option types: `var opt T` adds the absent value `<>`. Globals and `sum` ignore absent elements; relations with an absent operand are true. Test with `occurs(x)` / `absent(x)`, read with `x default v`. A comprehension over a variable set, or a `where` that depends on variables, silently creates optional elements. [MZN-opt]
- **Partiality**: in MiniZinc, an undefined result (`div` by zero, variable index out of range) makes the nearest enclosing Boolean context false, not the whole model. At the root it restricts the variable; inside `\/` or `not` it silently falsifies that part. Guard it (`d != 0 -> q = n div d`), filter with `where` on data, or use `default`. [MZN-spec]
- A local variable that is not functionally defined must not occur under negation; define it functionally (`let { var int: y = x div 2 }`). [MZN-pred]

```minizinc
constraint forall(t in Task)(late[t] -> end[t] > due[t]);  % half-reified
constraint nlate = sum(t in Task)(end[t] > due[t]);       % full reification: counted
```

## Lessons from automatic modelling

- Specify with abstract types first (sets, multisets, functions, relations, partitions, as in Essence); then choose a representation for each object deliberately. Conjure's generated candidates include most published hand-written models. [Essence08][FJHM05]
- Refining an abstract object into variables introduces symmetry; break it when you refine (order the slots of a set).
- Simple reformulations give large gains: common subexpression elimination (Savile Row: geometric-mean speed-ups 2.15× with SAT, 5.96× with CP), removing constraints made redundant by a channel, tightening domains. [SavileRow17][CLS07]

## Mistakes

- Unbounded or "safe" huge domains (`0..1000000`).
- Sums of reified Booleans, pairwise `!=` or hand-written channels where `global_cardinality`, `all_different` or `inverse` exist.
- Full reification where an implication is enough; one-way enforcement for an indicator read elsewhere.
- Big-M disjunctions instead of implications or optional activities.
- Free auxiliary variables.
- Unguarded `div`, `mod` or variable indices; hidden option types.
- Interchangeable objects as values; explicit sets without ordering.
- Committing to the first viewpoint; judging a model by node count alone.
