# Arm N (round 2) -- how to run

PREREQ: round-1 witness has PASSED on your chosen ring (manifest_verified
.json exists). Arm N reuses that exact ring and manifest -- no new witness
needed, because every Arm-N circuit has identical qubits/depth/CX to a
round-1 physics circuit (only one rotation angle differs).

    # same session.json / manifest from round 1 must be present
    python run_on_ibm.py submit-armN        # ~1.5 min QPU, 30 circuits
    python run_on_ibm.py fetch --job armN
    python run_on_ibm.py analyze-armN

analyze-armN prints the interior-vs-alpha suppression curve against the
pre-registered exact values, the boundary-pinning check, and the
selectivity ratio, and writes results_armN.json.

Offline rehearsal (no QPU): python run_on_ibm.py armN --synthetic

Send back: session.json, manifest_verified.json, armN_counts.json,
results_armN.json.
