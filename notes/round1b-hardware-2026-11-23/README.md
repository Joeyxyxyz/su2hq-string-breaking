# Round 1b on ibm_marrakesh: two independent checks of the result (2026-11-23)

These are read-only checks of `hardware_run/round1b`, committed at `0ea5593` (re-made for publication
from the original `36f84db`, with the IBM instance identifier redacted; see `hardware_run/REDACTIONS.json`). Neither wrote to the
evidence folder or ran the runner. The pre-registered verdict stays as `analyze-round1b` printed it:
**FAIL**.

Both checks were made by Claude Code agents, separately from the analysis that produced the verdict:
"independent" here means separate code, not a separate party.

## 1. Recomputation from the raw counts (`recompute/`)

The agent wrote its own code from the pre-registration's Section 5, steps 1–4, and the Section 6
rule, in two implementations:
- pure Python with analytic 2×2 inverses;
- numpy with `kron`/`solve`, plus a Pauli-basis cross-check.

Both reproduce `results_round1b.json` to machine precision; the largest difference in D_odr is
7.8e-16. δ(t) = 0.0144, 0.0283 and 0.0924 at t = 1, 2, 3, so the verdict is FAIL. The one failing
point is t = 3, x = 7: D = 0.7496 against exact 0.6572. The procedure's clipping and no-value
branches were never triggered.

## 2. An adversarial reading (`reading/`)

**Confirmed:**
- **Valid.** The FAIL is real and is the pre-registered verdict:
  - adoption (276e82e) came before both jobs;
  - nothing has changed since;
  - the ring was the ranking's first;
  - the ISA hashes match the job record.
- **Not readout.** The x = 7 deviation is 0.0915 with the witness calibration and 0.0930 with no
  readout correction, against 0.0924. Site 7 uses q128 and q127, both measured below 3% readout
  error.
- **It comes in at ODR.** Site 7's keep factors are 10–13% below site 6's.

**Corrections to the first reading of the result (an unreviewed, AI-written summary given to Joey on
2026-11-23):**
- **The excess is not purely odd under the string's reflection.** x = 6 reads +0.024 and x = 7
  reads +0.092. That is an even part of +0.058 ± 0.011 plus an odd part of ±0.034 ± 0.009.
  - Mirror averaging removes only the odd part. The averaged profile is still 0.058 off at t = 3,
    passing 0.06 by 0.0016 and 5σ from exact, so it is not evidence of accuracy.
  - A simulation with a 1.5 times noisier link 8 (q127) reproduces the odd part, not the even one.
- **The meson-number agreement at t = 3 is a cancellation.** Sites 5..8 add +0.051 and the other
  sites −0.056.
- **The FakeMarrakesh rehearsal (DECISIONS item 27) ran on a different ring**, which shares no qubit
  with this one. It anticipated the circuit position x = 7, not these qubits. The hardware
  deviation is more even than the rehearsal's.
- **The error bars look too small.** Even with x = 7 left out, the profile's full-covariance χ² is
  22.4, 28.8 and 27.0 on 11 dof (p = 0.02, 0.003, 0.005). The bootstrap leaves out twirl-to-twirl
  variance. Scaled by √(χ²/dof), x = 7 is at about 3.7σ instead of 5.8σ.
- **The match with the paper's ibm_torino is in the per-time maximum only.** Site by site it
  differs. At t = 3 this run is 2.4 times the paper's deviation.

**One checklist gap, not a deviation.** README_RUN step 2 asks that the first ring's worst
backend-reported readout error be below 0.05. Every ring that day was at or above it (0.0608 for
the chosen ring). The pre-registration's text does not make this a deviation, and the witness
measured at most 0.0286.

## For a next attempt

Layout randomisation would address site-dependent (odd) noise. It would not by itself remove the
even excess at the string's centre. Error bars that include twirl-to-twirl variance would change
the σ readings.

`check-2026-11-23.json` holds both agents' full results.

Before publication, the local scratch paths in `check-2026-11-23.json` were replaced by `<scratch>`, and
its citations of the original evidence commits by those of the re-made ones (36f84db → 0ea5593, 7655793 → 7814579).
