"""noise_rehearsal.py -- offline dress rehearsal of the hardware path on a fake IBM backend.

Unlike `run_on_ibm.py all --synthetic` (ideal circuits + a global depolarizing mix,
which is exactly the noise model the ODR-lite rescaling inverts), this drives the
runner's OWN hardware code path end to end, with nothing sent to IBM:

  find_rings(backend)            -> ring choice on the device's real coupling map
  submit(JOB_W) / fetch(witness) -> transpiled_job() + SamplerV2 with the runner's
                                    twirling / dynamical-decoupling options, executed in
                                    qiskit-ibm-runtime *local testing mode*
  validate                       -> witness suite on the simulated counts
  submit(JOB_P) / fetch(physics) -> same, physics job
  analyze                        -> readout correction, bootstrap, comparison to reference

The backend is a qiskit-ibm-runtime fake backend (calibration snapshot); local mode
runs it on qiskit-aer with the noise model derived from that snapshot (gate depolarizing
+ thermal relaxation + readout error). Local mode ignores twirling and dynamical
decoupling (it warns), and the noise model has no crosstalk, leakage, drift or idle
errors, so this is a plausibility check, not a substitute for hardware.

Only two runner functions are replaced, because they need an IBM account:
`get_backend` returns the fake backend and `get_service().job(id)` returns the local job.

Usage:
  python -I checks/noise_rehearsal.py --code <dir with run_on_ibm.py> --run <empty run dir>
         [--backend FakeMarrakesh] [--method density_matrix] [--seed 20261104]
"""

import argparse
import json
import os
import shutil
import sys
import time
import warnings
from pathlib import Path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--code", required=True)
    ap.add_argument("--run", required=True)
    ap.add_argument("--backend", default="FakeMarrakesh")
    ap.add_argument("--method", default="density_matrix")
    ap.add_argument("--seed", type=int, default=20261104)
    a = ap.parse_args()
    code, run = Path(a.code).resolve(), Path(a.run).resolve()
    run.mkdir(parents=True, exist_ok=True)
    if not (run / "bundle" / "reference.json").exists():
        shutil.copytree(code / "bundle", run / "bundle", dirs_exist_ok=True)
    sys.path.insert(0, str(code))
    os.chdir(run)

    import qiskit
    import qiskit_aer
    import qiskit_ibm_runtime as qir
    from qiskit_ibm_runtime import fake_provider

    import run_on_ibm as R

    be = getattr(fake_provider, a.backend)()
    be.set_options(method=a.method, seed_simulator=a.seed)
    props = be.properties()
    log = {"backend": be.name, "backend_version": be.backend_version,
           "calibration_snapshot": str(getattr(props, "last_update_date", None)),
           "aer_method": a.method, "seed_simulator": a.seed,
           "versions": dict(qiskit=qiskit.__version__, qiskit_aer=qiskit_aer.__version__,
                            qiskit_ibm_runtime=qir.__version__),
           "stages": {}}

    jobs = {}
    orig_run = qir.SamplerV2.run

    def recording_run(self, pubs, *args, **kw):
        job = orig_run(self, pubs, *args, **kw)
        jobs[job.job_id()] = job
        return job

    qir.SamplerV2.run = recording_run

    class LocalService:
        def job(self, job_id):
            return jobs[job_id]

        def backend(self, name):
            return be

    R.get_service = lambda: LocalService()
    R.get_backend = lambda name: be

    def stage(name, fn):
        t = time.time()
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")
            fn()
        log["stages"][name] = dict(seconds=round(time.time() - t, 1),
                                   warnings=sorted({str(x.message)[:300] for x in w}))
        print(f"[{name}] {log['stages'][name]['seconds']} s", flush=True)

    def rings():
        top, twoq = R.find_rings(be)
        log["rings_top5"] = [dict(score=s, err2q=e, err_ro=r, ring=c) for s, e, r, c in top]
        log["twoq_gate"] = twoq
        R.save_session(dict(ring=top[0][3], backend=be.name))
        print("ring:", top[0][3], flush=True)

    def call_main(*argv):
        sys.argv = ["run_on_ibm.py", *argv]
        R.main()

    stage("rings", rings)
    stage("submit-witness", lambda: call_main("submit-witness"))
    stage("fetch-witness", lambda: R.fetch("witness"))
    stage("validate", lambda: call_main("validate"))
    if not Path("manifest_verified.json").exists():
        log["result"] = "WITNESS FAIL"
        Path("rehearsal_log.json").write_text(json.dumps(log, indent=1))
        print("witness failed; physics not submitted")
        return 1
    stage("submit-physics", lambda: call_main("submit-physics"))
    stage("fetch-physics", lambda: R.fetch("physics"))
    stage("analyze", lambda: call_main("analyze"))
    log["result"] = "completed"
    Path("rehearsal_log.json").write_text(json.dumps(log, indent=1, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
