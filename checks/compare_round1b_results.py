"""compare_round1b_results.py -- the runner's round-1b analysis against checks/candidate_rehearsal.py.

  same counts: <runner_results> is results_round1b.json from analyze-round1b, <candidate_same> the
      output of candidate_rehearsal.py --counts on that runner folder. The two analyses were written
      separately and must agree in the profiles (raw and ODR), their bootstrap errors (the same
      replicates by construction: same seed, same resampling order, same outcome order), the keep
      factors, the meson numbers and the largest deviation at x = 5..8. Where a site has no ODR value
      the two differ by convention (the runner gives no meson number and counts the site as failing;
      candidate_rehearsal.py sums and maximises over the other sites), so those two numbers are then
      compared only as "both have a site without a value". Both use the runner's _pair_correct for the
      readout inversion: that part is shared code, not an independent check.
  other sample (optional): <candidate_sim> is candidate_rehearsal.py's own simulation on the same
      fake backend, ring and transpiler settings. Only the shot sampling differs, so the ODR profiles
      should differ by about their combined bootstrap error; reported, not gated.

Usage: python -I checks/compare_round1b_results.py <runner_results> <candidate_same> <out_json> [<candidate_sim>]
"""

import json
import sys
from pathlib import Path

import numpy as np

FIELDS = (("odr", "odr"), ("odr_err", "odr_err"), ("raw", "raw"), ("raw_err", "raw_err"),
          ("keep_string", "odr_keep_factor_string"), ("keep_vacuum", "odr_keep_factor_vacuum"))


def arr(v):
    return np.array([np.nan if x is None else x for x in v], float)


def diff(a, b):
    """Largest |a - b|, a value missing on one side only counting as infinite."""
    a, b = arr(a), arr(b)
    one = np.isnan(a) != np.isnan(b)
    d = np.where(np.isnan(a) & np.isnan(b), 0.0, np.abs(a - b))
    return float(np.inf) if one.any() else float(np.max(d))


def main(runner, same, out, sim=None):
    r = json.loads(Path(runner).read_text())["by_time"]
    c = json.loads(Path(same).read_text())["by_time"]
    rows, worst = {}, 0.0
    for t, rr in r.items():
        cc = c[t.removeprefix("t=")]
        d = {fr: diff(rr[fr], cc[fc]) for fr, fc in FIELDS if fr != "odr_err"}
        # the runner gives no error where it has no value; candidate_rehearsal.py gives the replicates' spread
        has = [x is not None for x in rr["odr"]]
        d["odr_err"] = diff([e for e, h in zip(rr["odr_err"], has) if h], [e for e, h in zip(cc["odr_err"], has) if h])
        if any(x is None for x in rr["odr"]):             # a site without a value: compare the convention only
            d["meson_number_odr"] = 0.0 if rr["meson_number"]["odr"] is None else float("inf")
            d["max_abs_dev_sites_5to8"] = 0.0 if any(rr["odr"][x] is None for x in range(5, 9)) == (
                rr["odr_max_abs_dev_sites_5to8"] is None) else float("inf")
        else:
            d["meson_number_odr"] = abs(rr["meson_number"]["odr"] - cc["meson_number"]["odr"])
            d["max_abs_dev_sites_5to8"] = abs(rr["odr_max_abs_dev_sites_5to8"] - cc["odr_max_abs_dev_sites_5to8"])
        d["meson_number_raw"] = abs(rr["meson_number"]["raw"] - cc["meson_number"]["raw"])
        worst = max(worst, *d.values())
        rows[t] = {k: (x if np.isfinite(x) else None) for k, x in d.items()}     # None: a value on one side only
    rep = dict(same_counts=dict(by_time=rows, max_abs_difference=worst if np.isfinite(worst) else None,
                                agree=bool(worst <= 1e-9)))
    if sim:
        s = json.loads(Path(sim).read_text())["by_time"]
        z = {}
        for t, rr in r.items():
            ss = s[t.removeprefix("t=")]
            dz = (arr(rr["odr"]) - arr(ss["odr"])) / np.sqrt(arr(rr["odr_err"]) ** 2 + arr(ss["odr_err"]) ** 2)
            z[t] = dict(max_abs_z_sites_5to8=float(np.nanmax(np.abs(dz[5:9]))),
                        max_abs_dev_runner=rr["odr_max_abs_dev_sites_5to8"],
                        max_abs_dev_candidate_rehearsal=ss["odr_max_abs_dev_sites_5to8"])
        rep["other_sample"] = dict(by_time=z, note="the same noisy distribution sampled twice; differences are "
                                                   "shot noise, in units of the combined bootstrap error")
    Path(out).write_text(json.dumps(rep, indent=1))
    print(f"round 1b: runner vs candidate_rehearsal.py on the same counts: max |difference| {worst:.1e} "
          f"over profiles, errors, keep factors, meson numbers and the largest deviation at x=5..8 -> "
          f"{'agree' if rep['same_counts']['agree'] else 'DIFFER'}")
    if sim:
        print(" other sample (candidate_rehearsal.py's own simulation), ODR max|dev| at x=5..8, runner / other, and max |z|: "
              + "; ".join(f"{t} {v['max_abs_dev_runner']:.3f} / {v['max_abs_dev_candidate_rehearsal']:.3f} "
                          f"({v['max_abs_z_sites_5to8']:.1f})" for t, v in rep["other_sample"]["by_time"].items()))
    return 0 if rep["same_counts"]["agree"] else 1


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:5]))
