# Zarankiewicz number z(18,20;3,3) = 162 (computer search, conditional on cited lemmas)

**Result (2026-12-26).** No 18 x 20 0/1 matrix with 163 ones avoids an all-ones 3 x 3 submatrix, given the cited
results of J. Davies listed under "Inputs". Together with the known 162-one matrix this gives z(18,20;3,3) = 162.
Before this work the open cases were k = 2, ..., 6, where k is the number of degree-seven columns of a
hypothetical 163-one matrix. All five are excluded here.

Calculations and the writing of this document used an AI Assistant.

## Inputs (cited, not re-run here)

- J. Davies, github.com/jasondavies/zarankiewicz-numbers (last commit 2026-12-03):
  162 <= z(18,20;3,3) <= 163; a 163-one matrix has all columns of degree >= 7 (z(18,19) = 156);
  k = 0, k = 1 and 7 <= k <= 10 are excluded (k <= 10 since z(18,9) <= 85);
  after deleting the k seven-columns, every row of the remaining core has degree <= 9 ("ten-row exclusion").
- Known values used as lemmas in the SAT model: z(17,19) <= 150, z(17,18) = 143, z(14,17) = 118.

## Method

The core is an 18 x (20-k) matrix with T = 163-7k ones whose columns have degree 8+e_j, E = sum e_j = 3+k.
For a weight alpha the score of a row is P_i = alpha*d_i + sum_{j in row} e_j, and
sum_i P_i = alpha*T + 8E + Q with Q = sum e_j^2 >= E. Mark a row of maximum score. Its t core columns and the
other 17 rows form a block design ("projection") with point loads 7+e_j and total load S = 7t + P - alpha*t.
Projections are generated up to isomorphism with Davies' generators (small_points.cpp, catalogue.cpp,
ten_points.cpp); each one is completed by Davies' marked_core.cpp, which enumerates every core consistent with
the projection and then tests every set of k legal seven-columns.

| k | alpha | P >= | t | catalogue threshold | projections | result |
|---|---|---|---|---|---|---|
| 6 | 1 | 12 | 3..10 | S >= 6t+12 | 410,481 | excluded |
| 5 | 2 | 19 | 6..9 | S >= 5t+19 | 2,931,357 | excluded |
| 4 | 2 | 19 | 6..9 | S >= 5t+19 | 2,931,357 | excluded |
| 3 | 2 | 19 | 7..9 | S >= 5t+19 | 2,923,773 | excluded |
| 2 | 3 | 28 | 8..9 | S >= 4t+28 | 1,222,992 | excluded |

The lower bound on P comes from sum_i P_i > 18(P-1); t <= 9 from the ten-row exclusion; the lower end of t
from P <= alpha*t + E.

The only change to marked_core.cpp is a per-projection time limit (code/mc_lim.cpp: wall clock;
code/mc_lim_cpu.cpp: process CPU time, used for the later passes). A projection not finished within the limit
is printed as "hard" and not decided. Every hard projection was re-run with 60 s and then 1800 s limits; for
k = 6 and k = 4 some were instead decided by a SAT model (code/gen4.py) solved with CaDiCaL 3.1.1, whose LRAT
proofs were checked with lrat-check (drat-trim repository). No projection was left undecided and no completion
to 163 ones was found. Per-case counts are in logs/*/summary.txt and logs/*/repass.txt; CHECK.txt lists every check.

## Positive controls

- Davies' k = 10 run (410,481 projections, 52 completed cores) is reproduced exactly.
- The SAT model finds the known 162-one matrix when asked for weight 162.
- lrat-check rejects a deliberately corrupted proof.

## Caveats

- The result depends on the cited lemmas above, which were not replayed here.
- The C++ enumeration is a replayable computation, not a certificate; only the SAT-decided projections have
  checked proofs. Independent replay (for example with a different completion program) would strengthen it.

## Files

- code/: scripts and the modified marked_core sources; logs/: per-case summaries, hard lists and SAT records.
