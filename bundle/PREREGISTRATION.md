# Pre-registered analysis -- round 1 (written before any hardware run)

Target: reproduce the 12-qubit string-breaking dynamics of Ciavarella,
PRD 111, 054501 (Tables I-V regime) on an IBM Heron r2 device, and compare
two variational state-preparation points.

## Arms
- Arm A (reproduction): theta = (0.116298, 0.248276) -- the basin consistent
  with the paper's published dynamics and its Fig. 5 fidelity decay.
- Arm B (improvement candidate): theta = (0.178684, 0.105872) -- higher,
  non-decaying average overlap in classical SC2-VQE. Pre-registered
  prediction: Arm B's exact curves (in reference.json) differ from Arm A's;
  hardware must track each arm's OWN exact reference.

## Primary observable
Vacuum-subtracted charge profile D_x(t) = <C_x>_string - <C_x>_vacuum,
C_x = P(bit_x != bit_{x+1}), after per-pair tensored readout correction
from cal_0/cal_1, errors by multinomial bootstrap (200 resamples).

## Controls and gates (in order)
1. Witness suite (R3) passes on-device before physics submission: every
   walk_k modal outcome decodes to link k alone; per-link readout error
   < 5%. Physics decoding is REFUSED without a verified manifest (R2).
2. Mirror circuits A_mirror_n: return probability to the string basis
   state, per depth. No hard threshold; used as the decay calibration and
   for the ODR-lite rescaled columns (divide subtracted profile by
   sqrt(P_return(n)), floored at 0.05).
3. Scrambled control scram_n10: must match ITS OWN exact profile within
   errors and show no Arm-A-like boundary structure. Any "string physics"
   appearing here falsifies the analysis chain.

## Pass criteria (round 1)
- Witness: PASS as defined above, else stop.
- t <= 3 (2Q depth <= 108): raw or rescaled D_x agrees with the arm's exact
  reference within 3 sigma at the boundary sites (x=5,8) and interior
  (x=6,7).
- t = 4,5: report agreement level; decay expected; no pass/fail claimed.
- Scrambled: chi^2/dof vs its exact profile ~ O(1); boundary-structure
  score |D-like contrast| consistent with 0 within 3 sigma.

## Explicitly out of scope for round 1
Pauli-twirled ODR with forward-backward reference (round 2 if needed);
any claim about the nullification operator; any claim beyond 12 qubits.

## Budget
15 x 2000 + 26 x 8000 shots ~ 240k shots, est. 2-3 min QPU on the open
plan (10 min available).
