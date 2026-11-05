# Adversarial review of the Arm N work, 2026-11-05

The Arm N refinement (round 2, REPORT_armN.md) was reviewed adversarially in two rounds before the
final run, in the same way as round 1's write-up (`notes/review-2026-11-04/`). Every reviewer,
verifier and critic was a Claude Code agent working read-only on a scratch copy of the repository.
None is an independent human reviewer. Local paths in the records are shortened to placeholders:
`<clone>` is that scratch copy, `<scratch>` its scratch folder, `<repo>` this repository and `~`
the home folder.

## Round 1

Four reviewers each took one lens, and an adversarial verifier then tried to refute each finding:
* **safety:** every path to IBM, the submission guard, ring and backend binding, circuit pins, the
  new guard cases and the mutation harness;
* **analysis:** `analyze-armN` against the pre-registration and against `armN.py` as received;
* **pipeline:** `run.sh`, `verify.sh`, the receipt, `checks/extract_zip.py`, `checks/armN_check.py`;
* **documents:** every number and claim in the new documents against the evidence.

A completeness critic then looked for what the four had not covered.

| | Findings | Confirmed | Partly | Refuted |
|---|---|---|---|---|
| reviewers | 34 | 29 | 5 | 0 |
| critic | 3 | | | |

`review_armN_round1.json` holds every finding with its quote, evidence and proposed fix, and every
verdict with its reason. There were 7 errors, 10 imprecise findings and 20 minor ones. All were acted
on, using the verifiers' corrected fixes where they gave one. The main corrections:
* **The rule as written can pass.** The draft said it "cannot pass on any device". It passes when
  the measured α = 1 interior falls within 3σ of 0, so a device that misses the circuits' value
  can pass it. `checks/armN_check.py` now shows that a device whose P1 Y P1 rotation is 25% short
  does.
* **`fetch` erased records.** It wrote back the `session.json` it had read before waiting for
  results, so a job recorded meanwhile by another command was lost (critic C-1). It now reads the
  file again after the wait.
* **An interrupted real submission could be sent twice.** A marker is now written after the typed
  yes and before anything is sent.
* **NaN.** Every new comparison ignored NaN; they now count it as an infinite difference, as round
  1's `compare_results.py` does.
* **`verify.sh` printed the report's numbers without checking them.** It now asserts them against
  the receipt.
* **Smaller items.** These included the analysis's labels for `armN.py`'s rule, the age of the
  readout calibration, the selectivity ratio's pole, the attribution of the α = 1 residual, and
  several number slips.

## Round 2

Three reviewers checked that each round-1 finding was fixed and looked for defects the fixes had
introduced: code and tests, numbers and checks, and the documents as a whole. A verifier challenged
each finding, and a completeness critic followed.

| | Findings | Confirmed | Partly | Refuted |
|---|---|---|---|---|
| reviewers | 19 | 15 | 4 | 0 |
| critic | 3 | | | |

`review_armN_round2.json` holds them. There were no errors, 5 imprecise findings and 17 minor ones.
All were acted on. The main ones:
* a second command waiting at its prompt could still send a duplicate job; the submission now
  re-reads `session.json` after the yes, and never replaces another job's record;
* `resolve-pending` replaces the hand edit of `session.json` after an interrupted submission;
* `fetch` checks that a job's results fit its record, and records a job that ended without results;
* the inverse selectivity ratio gets the same 2σ gate as the forward one;
* `verify.sh` requires the exact number of guard cases, and checks each number to half a unit of
  the digit the report quotes;
* the draft amendment's C1 is not presented as catching a device with a mis-set state preparation:
  it tests the α-dependence only.

## The mutation test of the guard cases

`guard_mutations_armN.py` disables, one at a time, each of the 43 checks that the Arm N commands and
the new protections rely on, in a copy of the code, and runs `checks/runner_guards_test.py` against
it. Each mutation must make a named case fail; a crash of the test file does not count.
`guard_mutations_armN.json` holds the last run, on the final code and test file, whose sha256 are in
`guard_mutations_armN_inputs.sha256`. All 43 mutations were caught by a named failing case.

Earlier runs, on intermediate files, found two flaws in the test file itself, both since fixed. A
step that removed the marker crashed when a mutation had left none, and a later step called
`resolve-pending` outside the test's refusal wrapper. In each case the test stopped before its
summary instead of reporting the failing cases, although the case aimed at the mutation had failed.
