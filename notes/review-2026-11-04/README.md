# Adversarial prose review, 2026-11-04 (round 1 of the review)

Before the write-up was called done, it was reviewed adversarially, following the standard of
Joey's earlier deposits. Four separate Claude Code reviewers each read README.md, REPORT.md,
COMPARISON.md, DECISIONS.md, PREREGISTRATION_AMENDMENT_1.md, CHANGES.md and the generated
checklist. Each worked read-only, with one lens:

* **facts:** every number traced to its source;
* **framing:** overclaiming, simulation against hardware, credit;
* **paper:** every statement about the reference paper checked against its TeX source;
* **usability:** a fresh reader following README, run.sh and verify.sh.

A separate verifier for each lens then tried to refute every finding.

| Lens | Findings | Confirmed | Partly | Refuted |
|---|---|---|---|---|
| facts | 19 | 13 | 5 | 1 |
| framing | 35 | 32 | 3 | 0 |
| paper | 17 | 12 | 5 | 0 |
| usability | 23 | 15 | 8 | 0 |

`review_round1.json` holds every finding, with its quote, evidence and proposed fix, and every
verdict, with its reason. All confirmed and partly confirmed findings were acted on, using the
verifiers' corrected fixes where they gave one.

The main corrections were:

* **The pass rule on the paper's own data.** The draft said a device of the paper's quality "with
  80× fewer shots would still fail" round 1's 3σ rule. That inverts the logic: fewer shots give
  larger errors and an easier 3σ test. With the paper's own error bars the rule fails at t = 2 and
  3. With round 1's rehearsal errors the same deviations would sit near |z| ≈ 2. The documents now
  say this, and recommend an absolute tolerance.
* **The key.** The README said the key "never goes into a file". qiskit-ibm-runtime stores it in
  plain text in `~/.qiskit/qiskit-ibm.json`, which `save-account` makes owner-only. The documents
  now say so.
* **The submission guard.** It was weaker than described. It now requires a pinned CRN and
  refuses an unreadable plan unless overridden explicitly. The `--yes` flag was removed. Twenty
  offline tests cover it.
* **The manual fallback.** The checklist pointed at QASM files that cannot run on hardware.
  `export-isa` now writes the hardware-ready circuits without submitting.
* **Checkability.** The research notes the documents cite were only in a temporary scratch
  folder. They are now in `notes/research-2026-11-04/`. `CHECKSUMS.sha256` was listed but did not
  exist; `checksums.sh` now writes it. `verify.sh` now re-reads the verdicts the report states.
* **Reconstructions and inferences.** The depth formula 16n + 12 and its U + U† reading are now
  labelled as reconstructions, since the paper quotes only totals. The sampling of the paper's
  classical column is labelled an inference. The "two independent readers" are named as AI
  research passes.
* **Precision.** The arm-A fit's starting points and the second local minimum with U†, the |z|
  bound over 156 values, the Fig. 13 lattice size, the calibration-error inflation by noise model,
  and the timings are now stated exactly.
