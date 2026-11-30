# Bivariate bicycle codes with the paper's depth-8 syndrome cycle and BP-OSD cross below 0.8%

Evidence for the PHYS-0001 dead end `jakeybakeypants-bb-depth8-bposd-crossing-below-0p8`.
Milestone PHYS-0001.M2 asks for a certified circuit-level depolarizing threshold p_th >= 0.8%.
This experiment measures where the logical error curves of the bivariate bicycle (BB) codes
of Bravyi et al. (Nature 627, 778 (2024), arXiv:2308.07915) cross, using the paper's own
syndrome circuit, noise model and decoder family. Nothing here is a new code or a new
decoder; it is a reproducible measurement.

## Result

The curves of the smallest and the largest simulated code, [[72,12,6]] and [[144,12,12]],
cross at **p = 0.692% (95% bootstrap interval 0.674% to 0.730%)**. Below that the larger code is better; above it, it is not.
In 0.15% of the bootstrap draws there is no crossing anywhere up to 0.8%. So the data do
not certify p_th >= 0.8%, and at these sizes they point to a crossing near 0.7%.

Between the crossing and 0.8% the two curves stay close: the larger code is somewhat worse
by point estimate, which 200 shots per point do not separate from "equal" (second table
below). What the data speak against is the larger code being better there.

The two k = 8 codes, [[90,8,10]] and [[108,8,10]], do not settle anything at 200 shots per
point: per block they are tied with [[72,12,6]] at 0.8%, per logical qubit they cross it
near 0.61% and 0.63% (third table below).

Script verdict in `results.json`: `certifies_target = False`,
`crossing_below_target_with_95_confidence = True`.

A milestone claiming M2 with a different circuit and a different round convention was
merged while this was running; the section "Relation to the merged M2 milestone" below
puts the two side by side.

Logical error rate per syndrome cycle, p_L = 1 - (1 - P)^(1/N_c), where P is the fraction of
shots with any wrong logical Z observable after N_c = d cycles. Z-basis memory, noise on
every operation. Brackets: 95% Wilson interval of P mapped through the same formula.
Parentheses: failures/shots.

| p | [[72,12,6]], 6 cycles | [[90,8,10]], 10 cycles | [[108,8,10]], 10 cycles | [[144,12,12]], 12 cycles |
|---|---|---|---|---|
| 0.30% | 0.0033 [0.0029, 0.0038] (196/10000) | not run | not run | not run |
| 0.40% | 0.0107 [0.0099, 0.0115] (623/10000) | not run | not run | not run |
| 0.50% | 0.0286 [0.0273, 0.0301] (1600/10000) | not run | not run | not run |
| 0.55% | 0.0425 [0.0408, 0.0443] (2295/10000) | not run | not run | not run |
| 0.60% | 0.0600 [0.0580, 0.0621] (3101/10000) | 0.0378 [0.0296, 0.0478] (64/200) | 0.0350 [0.0272, 0.0447] (60/200) | 0.0359 [0.0284, 0.0449] (71/200) |
| 0.65% | 0.0782 [0.0758, 0.0806] (3865/10000) | 0.0651 [0.0533, 0.0786] (98/200) | 0.0563 [0.0456, 0.0687] (88/200) | 0.0577 [0.0473, 0.0695] (102/200) |
| 0.70% | 0.1019 [0.0991, 0.1047] (4753/10000) | 0.0809 [0.0671, 0.0963] (114/200) | 0.0820 [0.0680, 0.0975] (115/200) | 0.1076 [0.0907, 0.1257] (149/200) |
| 0.75% | 0.1261 [0.1230, 0.1293] (5547/10000) | 0.1023 [0.0857, 0.1202] (132/200) | 0.1077 [0.0904, 0.1263] (136/200) | 0.1462 [0.1233, 0.1698] (170/200) |
| 0.80% | 0.1582 [0.1545, 0.1619] (6442/10000) | 0.1576 [0.1333, 0.1827] (164/200) | 0.1553 [0.1314, 0.1801] (163/200) | 0.1746 [0.1465, 0.2030] (180/200) |

[[144,12,12]] against [[72,12,6]], point by point (negative: the larger code is better):

| p | ln(p_L [[144,12,12]] / p_L [[72,12,6]]) | 95% bootstrap interval |
|---|---|---|
| 0.60% | -0.51 | -0.76 to -0.29 |
| 0.65% | -0.30 | -0.51 to -0.12 |
| 0.70% | +0.05 | -0.11 to +0.22 |
| 0.75% | +0.15 | -0.01 to +0.32 |
| 0.80% | +0.10 | -0.06 to +0.28 |

Crossing = the lowest p at which ln p_L(larger) - ln p_L(smaller) turns from negative to
positive, by linear interpolation in ln p between simulated points (0.6% to 0.8% for the
larger codes). In parentheses: 95% bootstrap interval.

| pair | k | block error rate p_L | per logical qubit, 1 - (1 - p_L)^(1/k) |
|---|---|---|---|
| [[72,12,6]] vs [[90,8,10]] | 12 vs 8 | no crossing up to 0.8% (0.649% to above the grid) | 0.612% (below the grid to 0.646%) |
| [[72,12,6]] vs [[108,8,10]] | 12 vs 8 | no crossing up to 0.8% (0.740% to above the grid) | 0.634% (below the grid to 0.683%) |
| [[72,12,6]] vs [[144,12,12]] | 12 vs 12 | 0.692% (0.674% to 0.730%) | 0.692% (0.674% to 0.730%) |
| [[90,8,10]] vs [[108,8,10]] | 8 vs 8 | 0.696% (below the grid to above the grid) | 0.696% (below the grid to above the grid) |
| [[90,8,10]] vs [[144,12,12]] | 8 vs 12 | 0.664% (below the grid to 0.685%) | no crossing up to 0.8% (0.687% to above the grid) |
| [[108,8,10]] vs [[144,12,12]] | 8 vs 12 | larger code never better on the grid (below the grid to 0.674%) | no crossing up to 0.8% (0.648% to above the grid) |

Only [[72,12,6]] against [[144,12,12]] is a like-for-like comparison (same k = 12, distance
6 against 12), and it is the only pair the data resolve. The other pairs compare k = 12
with k = 8, where the answer depends on whether one counts errors per block or per logical
qubit (the block error rate favours the code with fewer logical qubits), or codes of nearly
equal distance, whose curves are almost parallel. With 200 shots per point those rows are
not resolved. Where a row says "no crossing up to 0.8%", the two codes are tied at 0.8%
within the error bars (table at the end of this section) and about half of the bootstrap
draws do have a crossing below 0.8%; no pair gives a crossing at or above 0.8% with
confidence.

Bootstrap detail for the block error rate:

| pair | crossing p | 95% bootstrap interval | draws with no crossing up to 0.8% | draws with several sign changes |
|---|---|---|---|---|
| [[72,12,6]] vs [[90,8,10]] | none: larger code better (or p_L below k p) on the whole grid | 0.649% to above the grid | 49.5% | 3.8% |
| [[72,12,6]] vs [[108,8,10]] | none: larger code better (or p_L below k p) on the whole grid | 0.740% to above the grid | 55.0% | 3.6% |
| [[72,12,6]] vs [[144,12,12]] | 0.692% | 0.674% to 0.730% | 0.1% | 14.0% |
| [[90,8,10]] vs [[108,8,10]] | 0.696% | below the grid to above the grid | 3.9% | 62.4% |
| [[90,8,10]] vs [[144,12,12]] | 0.664% | below the grid to 0.685% | 0.0% | 43.7% |
| [[108,8,10]] vs [[144,12,12]] | none: no negative point at the start of the grid | below the grid to 0.674% | 0.0% | 32.6% |

At the target p = 0.8% itself, no interpolation involved:

| pair | ln(p_L larger / p_L smaller) at p = 0.8% | 95% bootstrap interval | draws in which the larger code is worse |
|---|---|---|---|
| [[72,12,6]] vs [[90,8,10]] | -0.00 | -0.16 to +0.17 | 48.1% |
| [[72,12,6]] vs [[108,8,10]] | -0.02 | -0.17 to +0.15 | 41.9% |
| [[72,12,6]] vs [[144,12,12]] | +0.10 | -0.06 to +0.28 | 88.4% |
| [[90,8,10]] vs [[108,8,10]] | -0.01 | -0.25 to +0.22 | 42.5% |
| [[90,8,10]] vs [[144,12,12]] | +0.10 | -0.13 to +0.34 | 80.5% |
| [[108,8,10]] vs [[144,12,12]] | +0.12 | -0.12 to +0.36 | 84.4% |

## What this adds to the earlier entry

`jakeybakeypants-9tick-schedule-osd0-subthreshold` (merged) used a 9-tick X-before-Z
schedule, OSD-0, 4 cycles for both codes and 150 shots per point, found a crossing at 0.571%,
and suggested that the paper's interleaved schedule with OSD-CS of order 7 or more would be
needed to reach 0.8%. This run uses exactly that schedule and OSD-CS order 7, d cycles, four
codes and 200 to 10,000 shots per point. The crossing moves up to about 0.7% and still
misses 0.8%.

This agrees with the paper. Its arXiv abstract (v2) says "error threshold of 0.8%", the
published Nature abstract says "error threshold of 0.7%", and the text says "the observed
pseudo-threshold for the 144-qubit and 288-qubit codes is close to 0.007". Table 1 of the
arXiv version gives pseudo-thresholds 0.0048, 0.0053, 0.0058, 0.0065 and 0.0069 for n = 72,
90, 108, 144 and 288.

## Setup

**Codes.** H_X = [A | B], H_Z = [B^T | A^T], x = S_l (x) I_m, y = I_l (x) S_m, polynomials
from Table 3 of arXiv:2308.07915: [[72,12,6]] (l, m = 6, 6; A = x^3 + y + y^2; B = y^3 + x + x^2),
[[90,8,10]] (15, 3; x^9 + y + y^2; 1 + x^2 + x^7), [[108,8,10]] (9, 6; same A, B as n = 72),
[[144,12,12]] (12, 6; same A, B). The script checks commutation, k, check weight 6 and qubit
degree 3. The repository verifier (`tools/unsolved.py verify PHYS-0001`) accepts all four and
confirms k; it certifies d = 6 exactly for n = 72 and gives upper bounds 10, 12 and 12 for
n = 90, 108, 144, so d for those three is the paper's value, not checked here.

**Circuit.** The depth-8 syndrome cycle of the paper's supplementary table "Depth-8 syndrome
measurement cycle circuit": seven CNOT layers, X-check qubits prepared in round 1 and
measured in round 8, Z-check qubits measured in round 7 and prepared again in round 8. The
layer order is the one in the paper and in the authors' released code (sX = [idle, 1, 4, 3,
5, 0, 2], sZ = [3, 5, 0, 1, 2, 4, idle]). It is written out in `build_memory_circuit`.

**Noise.** The paper's "standard circuit-based depolarizing noise", one strength p for every
operation: two-qubit depolarizing after each CNOT (`DEPOLARIZE2(p)`), single-qubit
depolarizing on each idle data qubit (`DEPOLARIZE1(p)`; the left block idles in round 1, the
right block in round 7, both in round 8), preparation of the orthogonal state with
probability p, measurement outcome flipped with probability p. This is not SI1000. In the
main run the data preparation, the first Z-check preparation and the final data measurement
are noisy too (`boundary="noisy"`). The paper instead starts from an ideal state and ends
with a noiseless cycle; that convention is used in the second experiment below.

**Experiment.** Z-basis memory: data in |0>, N_c = d cycles, data measured in Z. Detectors
are the Z-check measurements only (first cycle, then cycle-to-cycle differences, then the
final data parities against the last cycle), as in the paper's separate decoding of X-type
and Z-type errors. Observables are k independent logical Z operators. A shot fails if any
observable is predicted wrongly.

**Decoder.** `ldpc.BpOsdDecoder` on the detector error model (faults with equal detectors
and observables merged): min-sum BP, scaling factor 1.0, parallel schedule, at most 100
iterations, then OSD with combination sweep of order 7. Method and OSD setting are those of
the authors' released code (which asks the older ldpc for its adaptive scaling and allows
10,000 iterations; neither was reproduced here).

**Statistics.** Fixed seeds: each chunk of shots is seeded from SHA-256 of (base seed
20261130, experiment, code, p, cycles, basis, boundary, chunk index). Wilson 95% intervals
per point. Crossings and pseudo-thresholds: 2000 parametric bootstrap draws (failures
redrawn as binomial per point), 2.5 and 97.5 percentiles. A draw with no crossing on the
grid counts as "above the grid", so an interval never hides such draws.

## Checks that this is the paper's model

- The noiseless circuit gives no detection event and no observable flip in either basis.
  In the Z basis this alone proves little, since every Z product is deterministic on |0...0>;
  the X-basis run is the meaningful one for the Z-check wiring and the other way round.
- An independent enumeration of every single fault, written without Stim
  (`enumerate_single_faults`), gives exactly the same decoding-matrix columns (detectors
  and observables) as Stim's detector error model for [[72,12,6]], 3 cycles, both bases:
  1152 columns each, probabilities equal to first order in p.
- With ideal boundaries and 12 cycles, the [[144,12,12]] decoding matrix has 8784 columns,
  at most 6 ones per column and 35 per row. The paper reports 8785 and 8857 columns for its
  two matrices and the same (6, 35) sparsity; the enumeration gives 8784 and 8856 when
  it follows the paper's extra noiseless cycle (the paper's counts are one higher, which
  matches an all-zero column that this script drops).
- Stim silently leaves duplicate columns in the detector error model of a repeated block
  (11160 instead of 8784 here). The script merges them; without that BP sees split priors.
- `python bb_threshold.py validate` runs these checks.

## Second experiment: the paper's protocol (both error types, ideal boundaries)

Pauli-frame simulation (`stim.FlipSimulator`) of N_c noisy cycles from an ideal state,
followed by an ideal readout of both syndromes. X-type and Z-type errors are decoded
separately; a logical error is any wrong logical X or Z observable. Fewer shots (1280 and
96), because each shot needs two decodes. The frame simulation was checked against Stim's
detector sampler while building the script ([[72,12,6]], p = 0.5%, 409,600 shots per basis,
three seeds: mean syndrome weights agree within 1.5 standard errors); that check is not
part of `validate`.
Per-cycle rates; "paper's fit formula" is p^(d'/2) exp(c0 + c1 p + c2 p^2) with the paper's
constants:

| code | p | Z observables only | X observables only | either (the paper's logical error) | paper's fit formula | k p |
|---|---|---|---|---|---|---|
| [[72,12,6]] | 0.40% | 0.0096 | 0.0101 | 0.0191 [0.0162, 0.0225] (140/1280) | 0.0140 | 0.0480 |
| [[72,12,6]] | 0.50% | 0.0273 | 0.0251 | 0.0476 [0.0428, 0.0529] (325/1280) | 0.0341 | 0.0600 |
| [[72,12,6]] | 0.60% | 0.0546 | 0.0518 | 0.0917 [0.0845, 0.0992] (561/1280) | 0.0711 | 0.0720 |
| [[72,12,6]] | 0.70% | 0.0931 | 0.0979 | 0.1630 [0.1526, 0.1737] (840/1280) | 0.1320 | 0.0840 |
| [[72,12,6]] | 0.80% | 0.1425 | 0.1389 | 0.2299 [0.2163, 0.2436] (1013/1280) | 0.2232 | 0.0960 |
| [[144,12,12]] | 0.60% | 0.0384 | 0.0271 | 0.0498 [0.0368, 0.0657] (44/96) | 0.0511 | 0.0720 |
| [[144,12,12]] | 0.70% | 0.0976 | 0.1155 | 0.1790 [0.1378, 0.2208] (87/96) | 0.1207 | 0.0840 |

Break-even p_L = k p (the paper's pseudo-threshold):

| code | p_L = k p measured here (either error type) | paper, Table 1 | paper's fit formula |
|---|---|---|---|
| [[72,12,6]] | 0.547% (95% bootstrap interval 0.532% to 0.561%) | 0.48% | 0.60% |
| [[144,12,12]] | 0.631% (95% bootstrap interval 0.610% to 0.648%) | 0.65% | 0.64% |

The rates measured here are close to the paper's fit for [[144,12,12]] at 0.6% and for
[[72,12,6]] at 0.8%, and 23% to 48% above it at the other points. A lower BP iteration cap
pushes in that direction, but the decoder table below shows only part of that gap for
[[72,12,6]], so the rest is unexplained (the fit itself, decoder version, or both).
For n = 72 the paper's Table 1 value (0.48%) and its own fit formula (0.60%) disagree;
the value measured here lies between them. The paper computed p_L for p >= 0.1% and does
not say up to which p the fit was made, so the fit column is an extrapolation of unknown
quality at the top of this range.

Crossing of [[72,12,6]] and [[144,12,12]] in this experiment (grid 0.6% and 0.7% only):
0.686% (95% bootstrap interval 0.655% to above the grid).

For comparison, the Z-basis memory of the main run alone, which counts only the logical Z
errors, gives p_L = k p at: [[72,12,6]] 0.649% (95% bootstrap interval 0.642% to 0.657%); [[90,8,10]] 0.625% (95% bootstrap interval 0.602% to 0.646%); [[108,8,10]] 0.640% (95% bootstrap interval 0.619% to 0.664%); [[144,12,12]] 0.677% (95% bootstrap interval 0.664% to 0.690%). Those values are not comparable with the paper's
table.

## Decoder sensitivity

| decoder, same 2000 samples of [[72,12,6]] at p = 0.7% | logical failures | p_L per cycle |
|---|---|---|
| 100 BP iterations, scaling 1.0, OSD-CS order 7 (used everywhere else) | 994/2000 | 0.1082 [0.1019, 0.1148] |
| 1,000 BP iterations, scaling 1.0, OSD-CS order 7 | 943/2000 | 0.1008 [0.0948, 0.1072] |
| 100 BP iterations, scaling 0.625 (normalized min-sum), OSD-CS order 7 | 967/2000 | 0.1043 [0.0981, 0.1107] |
| 100 BP iterations, scaling 1.0, OSD-CS order 20 | 979/2000 | 0.1060 [0.0997, 0.1125] |
| 100 BP iterations, scaling 1.0, OSD-0 only | 1087/2000 | 0.1225 [0.1156, 0.1296] |

Raising the OSD order from 7 to 20 changes nothing measurable. Ten times more BP iterations
or normalized min-sum lower the [[72,12,6]] rate by a few percent; OSD-0 alone is clearly
worse.

Because a better decoder could help the larger code more and so move the crossing up, the
two stronger BP settings were also run for both ends of the size range across the crossing,
on the first 2000 ([[72,12,6]]) and 200 ([[144,12,12]]) samples of the main run. p_L per
cycle (failures/shots):

| code | p | 100 it., scaling 1.0 | 1,000 it., scaling 1.0 | 100 it., scaling 0.625 |
|---|---|---|---|---|
| [[72,12,6]] | 0.65% | 0.0793 (782/2000) | 0.0734 (734/2000) | 0.0777 (769/2000) |
| [[72,12,6]] | 0.70% | 0.1082 (994/2000) | 0.1008 (943/2000) | 0.1043 (967/2000) |
| [[72,12,6]] | 0.75% | 0.1249 (1102/2000) | 0.1150 (1039/2000) | 0.1162 (1047/2000) |
| [[144,12,12]] | 0.65% | 0.0577 (102/200) | 0.0561 (100/200) | 0.0661 (112/200) |
| [[144,12,12]] | 0.70% | 0.1076 (149/200) | 0.0906 (136/200) | 0.0993 (143/200) |
| [[144,12,12]] | 0.75% | 0.1462 (170/200) | 0.1332 (164/200) | 0.1332 (164/200) |

| decoder | crossing of [[72,12,6]] and [[144,12,12]] on these samples (grid 0.65% to 0.75%) | draws with no crossing up to 0.75% |
|---|---|---|
| 100 it., scaling 1.0 | 0.702% (95% bootstrap interval 0.678% to 0.738%) | 1.7% |
| 1,000 it., scaling 1.0 | 0.721% (95% bootstrap interval 0.687% to above the grid) | 3.1% |
| 100 it., scaling 0.625 | 0.713% (95% bootstrap interval below the grid to above the grid) | 2.9% |

Both stronger settings move the crossing up by 0.01% to 0.02%, which is inside the
statistical error of these 200-shot points; in about 97% of the bootstrap draws it stays
below 0.75%, the end of this grid. The paper's released code allows 10,000 iterations;
that was not run.

## Relation to the merged M2 milestone

`brean0-bb-7tick-bposd-threshold-m2` (merged while this run was in progress) claims
p_th >= 0.8% for the same two codes, [[72,12,6]] and [[144,12,12]]. The numbers below are
taken from its report file, not re-run here.

| | this entry | merged milestone |
|---|---|---|
| syndrome cycle | the paper's depth-8 cycle: measurement and preparation are separate rounds, each data qubit idles twice per cycle | a 7-tick cycle with a different CNOT order, measurement and reset in one tick, each data qubit idles once per cycle |
| BP | min-sum, scaling 1.0, 100 iterations | min-sum, scaling 0.625, 50 iterations |
| OSD | combination sweep, order 7 | combination sweep, order 7 |
| shots per point | 10,000 and 200 | 800 |
| crossing, d cycles for each code (6 and 12), Z basis | 0.692% (0.674% to 0.730%) | 0.783% (0.726% to 0.827%), bootstrap probability of >= 0.8%: 0.29 |
| crossing, 6 cycles for both codes, Z basis | not run | 0.911% (0.869% to 0.965%) |
| crossing, 12 cycles for both codes, Z basis | not run | 0.826% (0.740% to 0.860%) |

The two measurements are of different circuits and do not contradict each other. With
fewer noisy locations per cycle, the merged run has lower logical error rates at the same
p: for [[144,12,12]] at p = 0.7%, 0.058 per cycle there against 0.108 here; for [[72,12,6]],
0.070 against 0.102. The decoder difference explains little of that (table above).

Where they agree: with the paper's convention of d cycles for a distance-d code, neither
run puts the crossing at or above 0.8%. The merged milestone's values above 0.8% come from
giving both codes the same number of cycles, that is, running the distance-12 code for 6
cycles or the distance-6 code for 12. Whether M2 counts as certified therefore depends on
which convention the milestone means, which its text does not say. This entry did not run
the equal-cycle protocols and takes no measurement-based position on them.

## Compute

0.94 CPU-hours of sampling and decoding for the results in `results.json`
(0.45 for the main run), measured as process CPU time of the workers, plus roughly
0.4 CPU-hours of benchmarks, checks and aborted or superseded runs while building the script. The
machine had 4 cores shared with dozens of unrelated jobs, so the wall-clock times recorded
in `results.json` say little, and the runs were cut down from the first plan: [[72,12,6]]
has 10,000 shots per point at nine values of p; the three larger codes have 200 shots per
point at five values of p between 0.6% and 0.8%. One decode of [[144,12,12]] costs 0.3 to
0.6 s of CPU.

The [[72,12,6]] points were computed by an earlier invocation of the same script, kept as a
checkpoint, and reused with `--resume` when the plan for the larger codes was reduced
(`points_reused_from_checkpoint` in `results.json`); the first decoder table was reused
the same way when the second one was added. Chunk seeds do not depend on the plan. The
sampling and decoding code did not change in between, and re-running two points with the
final script gave identical counts: [[72,12,6]] at p = 0.40%: 623/10000 against 623/10000; [[144,12,12]] at p = 0.60%: 71/200 against 71/200 (all identical).

## Limitations

- These are four finite codes, not an infinite family, so "crossing" is not a threshold in
  the strict sense. They do not have a common rate either (k/n = 0.167, 0.089, 0.074,
  0.083); only [[72,12,6]] meets the PHYS-0001 rate target k/n >= 0.15. A merged dead end
  (`borisalmonacid-abelian-two-block-bounded-distance`) records that BB codes of constant
  rate have bounded distance.
- Sizes stop at n = 144. [[288,12,18]] (more than 5 s per decode here) was not run. The
  paper's pseudo-threshold still rises from 0.0065 to 0.0069 between n = 144 and n = 288, so
  crossings with larger codes may sit somewhat higher than the one measured here. This
  entry does not show that 0.8% is unreachable by this family at any size.
- 200 shots per point for the larger codes. The interval of the main crossing is
  statistical only; interpolation between grid points 0.05% apart is not included in it.
  Above the crossing the two k = 12 curves differ by less than their error bars, so the data
  say "the larger code is not better at 0.7% to 0.8%", not "it is clearly worse".
- Decoder: plain min-sum BP capped at 100 iterations, against 10,000 in the paper's
  released code. A cap of 1,000 and normalized min-sum were tried only on a subset (section
  above). A better decoder may lower the curve of the larger code more and move the crossing
  up, so the result is a statement about BP-OSD at these settings, not about the codes
  under optimal decoding.
- The main run is a Z-basis memory. X-basis memory was simulated only inside the second
  experiment.
- Comparing codes with k = 12 and k = 8 has no normalization-free answer (see the crossing
  table). A threshold claim for this set of codes would have to say which one it uses.
- Stim seeds reproduce the same samples only for the same Stim version and the same SIMD
  width; on another machine the counts will differ within statistical error.

## Reproduce

```
pip install -r requirements.txt        # stim 1.16.0, ldpc 2.4.1, numpy 2.5.5, scipy 1.18.1; Python 3.13
python bb_threshold.py validate        # seconds
python bb_threshold.py run --plan smoke --out smoke.json
python bb_threshold.py all --outdir out --workers 4
```

`all` runs the plans `main`, `joint`, `decoder` and `repro_check` and writes
`out/results.json`, whose `headline` block holds the numbers above. The `results.json` here
was assembled by the `bundle` step from runs of the same four plans (see Compute).
`repro.json` lists the files with their SHA-256. This README's tables were filled from
`results.json` by a small formatting script that is not included.

## References

- S. Bravyi, A. W. Cross, J. M. Gambetta, D. Maslov, P. Rall, T. J. Yoder, "High-threshold
  and low-overhead fault-tolerant quantum memory", Nature 627, 778-782 (2024),
  https://doi.org/10.1038/s41586-024-07107-7, https://arxiv.org/abs/2308.07915
- Authors' released code, https://github.com/sbravyi/BivariateBicycleCodes (commit fa77e33,
  `decoder_setup.py`: schedule, noise model, BP-OSD settings). Read for comparison; not
  executed and not copied.
- Stim, https://github.com/quantumlib/Stim; ldpc (BP-OSD), https://github.com/quantumgizmos/ldpc
