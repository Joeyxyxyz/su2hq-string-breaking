# Pre-registration -- Round 2 (Arm N: MNF nullification sweep)

Written and verified classically BEFORE any hardware run. Builds on the
round-1 reproduction; submit on the SAME ring after the round-1 witness
passes (circuits are depth- and structure-identical to round 1, verified).

## Hypothesis (MNF, formalized)
The kinetic Hamiltonian's P1 hopping channel (coupling 1/2sqrt2) is the
sole interior string-fission mechanism. The nullification operator N
(NullopMathGuide guide 0, Def 2.1: Hermitian idempotent projector) applied
to the control-pair |1><1| subspace removes it; the alpha-parameterized
operator (guide 1, Def 2.1) scales it by (1-alpha). N + R = id, R = P1
channel carries hadronization.

## Pre-registered prediction (from the exact engine, in reference.json)
Interior charge signal D = mean(D_6, D_7), string vs vacuum, theta = paper
basin, at t=3:
  alpha=0.00 -> +0.591   (full physics)
  alpha=0.25 -> +0.450
  alpha=0.50 -> +0.284
  alpha=0.75 -> +0.131
  alpha=1.00 -> +0.025   (hard nullification, 96% suppressed)
Boundary D = mean(D_5, D_8) stays ~0.95-0.97 for ALL alpha.

## Primary test
1. Monotonicity: readout-corrected interior D(alpha) decreases monotonically
   in alpha at t=3 (and t=2), each point within 3 sigma of its own exact
   reference (bootstrap errors, 200 resamples, same pipeline as round 1).
2. Selectivity (the discriminating control): boundary D stays pinned while
   interior collapses. A flat depolarizing channel suppresses BOTH equally;
   the interior-only collapse with pinned boundaries is the physics
   signature noise cannot mimic. Report the ratio
   (interior drop)/(boundary drop) -- predicted >> 1.
3. Effect size: interior drop alpha=0 -> alpha=1 predicted 0.57, vs ~0.01
   noise floor at 8000 shots -> target ~50 sigma separation.

## Pass criteria
- PASS if interior D(alpha) is monotone decreasing within errors AND the
  alpha=1 interior is consistent with 0 (|D| < 3 sigma) AND boundary D at
  alpha=1 remains > 0.7. Partial/ambiguous otherwise; report, don't claim.
- Depth/CX identical across alpha is pre-verified, so a positive result
  CANNOT be a depth artifact.

## Out of scope for round 2
Any absolute mass/GeV number; the 2025 bitstring-era "1.5-2.5 GeV" claim
is NOT imported. This measures a dimensionless suppression curve only.
alpha extrapolation to 100+ qubits (round 3). Nothing here depends on the
retired mean-bitstring extraction.

## Budget
30 circuits x 8000 shots ~ 1.5 min QPU, same ring/witness as round 1.
