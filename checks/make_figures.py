"""make_figures.py -- the report's figures, from files already in the repository (no simulation).

  fig1_profiles.(png|svg)  vacuum-subtracted charge profile at t = 1, 2, 3: the paper's published
                           classical column, the paper's protocol simulated exactly with the paper's
                           angles, and round 1's two arms (no U_dag)
  fig2_meson_number.(png|svg)  meson number 1/2 sum_x D_x against t: the same series plus the
                           paper's ibm_torino hardware points with their error bars
  fig3_rehearsal.(png|svg) [if the rehearsal results exist] deviation from the exact reference at
                           the pre-registered sites x = 5..8, round 1 (raw, ODR-lite, per-site) and
                           candidate round 1b (paper-style ODR), on the FakeMarrakesh snapshot, with
                           the paper's ibm_torino deviations from its own classical column for scale
  fig4_armN.(png|svg)      [if the Arm N check exists] round 2: interior mean(D6, D7) against alpha at
                           t = 1, 2, 3 and boundary mean(D5, D8) at t = 3: the circuits' exact values,
                           continuous-time evolution, PREREGISTRATION_armN.md's table and, if run, the
                           FakeMarrakesh rehearsal (readout-corrected, joint-bootstrap errors)

Colours: the data-viz reference palette. Figs. 1-2 use slots 1-3 (validated all-pairs in light mode);
Figs. 3-4 are line charts and add slot 4 (validated on the adjacent pairlist). Slots 3 and 4 sit below 3:1
on the light surface, so relief is required: the legend names every series and the report's tables give
the numbers. Blue always means the paper's protocol. The paper's own data are in primary/secondary ink.
Light surface only: these are static figures for a document.

Usage: python -I checks/make_figures.py <results_dir> <out_dir>
"""

import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

REPO = Path(__file__).resolve().parent.parent
SURFACE, INK, INK2, MUTED, GRID, AXIS = "#fcfcfb", "#0b0b0b", "#52514e", "#898781", "#e1e0d9", "#c3c2b7"
S1, S2, S3, S4 = "#2a78d6", "#eb6834", "#1baf7a", "#eda100"   # blue, orange, aqua, yellow
plt.rcParams.update({
    "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE,
    "axes.edgecolor": AXIS, "axes.labelcolor": INK2, "xtick.color": MUTED, "ytick.color": MUTED,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "axes.spines.top": False,
    "axes.spines.right": False, "font.size": 9, "axes.titlesize": 10, "axes.titlecolor": INK,
    "legend.frameon": False, "legend.labelcolor": INK2, "svg.hashsalt": "su2hq", "svg.fonttype": "none",
    "path.simplify": False})


def load(p):
    p = Path(p)
    return json.loads(p.read_text()) if p.exists() else None


def save(fig, out, name):
    for ext in ("png", "svg"):
        fig.savefig(out / f"{name}.{ext}", dpi=200 if ext == "png" else None, bbox_inches="tight",
                    metadata={"Date": None} if ext == "svg" else {"Software": None})
    plt.close(fig)


def main(res, out):
    res, out = Path(res), Path(out)
    out.mkdir(parents=True, exist_ok=True)
    tab = load(REPO / "reference_paper/ciavarella2025_appendixB_tables.json")["twelve_sites"]
    r1 = load(REPO / "bundle/reference.json")
    cand = load(REPO / "candidates/round1b/bundle/reference.json")
    pc = load(res / "checks/paper_compare.json")
    xs = list(range(12))

    # ---- fig 1: profiles at t = 1, 2, 3
    fig, axes = plt.subplots(1, 3, figsize=(10, 3.2), sharey=True)
    for ax, n in zip(axes, (2, 4, 6)):
        t = f"{n * 0.5:.1f}"
        ax.plot(xs, cand["arm_P"][str(n)]["subtracted"], color=S1, lw=1.6, label="paper's protocol, paper's angles (exact)")
        ax.plot(xs, r1["arm_A"][str(n)]["subtracted"], color=S2, lw=1.6, label="round 1, arm A (no U†)")
        ax.plot(xs, r1["arm_B"][str(n)]["subtracted"], color=S3, lw=1.6, label="round 1, arm B (no U†)")
        ax.plot(xs, [r["classical"] for r in tab[t]], ls="none", marker="o", ms=4.5, mfc=INK, mec=SURFACE,
                mew=1.0, label="paper, published classical column")
        ax.set_title(f"t = {n * 0.5:.0f}  ({n} Trotter steps)")
        ax.set_xlabel("site x")
        ax.set_xticks(xs)
    axes[0].set_ylabel("vacuum-subtracted charge  Dₓ")
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, loc="upper center", ncols=4, fontsize=8, handlelength=1.6, bbox_to_anchor=(0.5, 1.07))
    save(fig, out, "fig1_profiles")

    # ---- fig 2: meson number against t
    fig, ax = plt.subplots(figsize=(6.4, 3.4))
    ts = list(range(1, 14))
    if pc:
        mn = pc["protocols"]["paper_protocol_theta_paperL6"]["meson_number"]
        ax.plot(ts, [mn[f"{t:.1f}"] for t in ts], color=S1, lw=1.6, label="paper's protocol, paper's angles (exact)")
    ax.plot(range(1, 6), [sum(r1["arm_A"][str(2 * t)]["subtracted"]) / 2 for t in range(1, 6)], color=S2, lw=1.6,
            label="round 1, arm A (no U†)")
    ax.plot(range(1, 6), [sum(r1["arm_B"][str(2 * t)]["subtracted"]) / 2 for t in range(1, 6)], color=S3, lw=1.6,
            label="round 1, arm B (no U†)")
    ax.plot(ts, [sum(r["classical"] for r in tab[f"{t:.1f}"]) / 2 for t in ts], ls="none", marker="o", ms=4.5,
            mfc=INK, mec=SURFACE, mew=1.0, label="paper, published classical column")
    hw = [sum(r["ibm"] for r in tab[f"{t:.1f}"]) / 2 for t in ts]
    hwe = [0.5 * sum(r["ibm_err"] ** 2 for r in tab[f"{t:.1f}"]) ** 0.5 for t in ts]
    ax.errorbar(ts, hw, yerr=hwe, ls="none", marker="s", ms=4, mfc=SURFACE, mec=INK2, ecolor=INK2, elinewidth=0.8,
                capsize=2, label="paper, ibm_torino (table errors in quadrature)")
    ax.set_xlabel("t")
    ax.set_ylabel("meson number  ½ Σₓ Dₓ")
    ax.set_xticks(ts)
    ax.legend(loc="upper left", bbox_to_anchor=(1.01, 1.0), fontsize=7.5, ncols=1)
    save(fig, out, "fig2_meson_number")

    # ---- fig 3: rehearsal accuracy at x = 5..8
    nz = load(res / "noise/fake_marrakesh_results.json")
    cr = load(res / "candidate/fake_marrakesh_rehearsal.json")
    if nz and cr:
        fig, axes = plt.subplots(1, 2, figsize=(10, 3.2), sharey=True)
        for ax, arm in zip(axes, ("A", "B")):
            tt, raw, glob, site = [], [], [], []
            for n in (2, 4, 6, 8, 10):
                r = nz["per_arm"][arm][str(n)]
                ex = r["exact"]
                tt.append(n * 0.5)
                raw.append(max(abs(r["subtracted"][x] - ex[x]) for x in (5, 6, 7, 8)))
                glob.append(max(abs(r["rescaled"][x] - ex[x]) for x in (5, 6, 7, 8)))
                site.append(max(abs(r["site_rescaled_exploratory"][x] - ex[x]) for x in (5, 6, 7, 8)))
            ax.plot(tt, raw, color=S2, lw=1.6, marker="o", ms=4, label="round 1, raw")
            ax.plot(tt, glob, color=S3, lw=1.6, marker="o", ms=4, label="round 1, ODR-lite (global mirror)")
            ax.plot(tt, site, color=S4, lw=1.6, ls="--", marker="o", ms=4, label="round 1, per-site mirror (exploratory)")
            ct = sorted(cr["by_time"], key=float)
            ax.plot([float(t) for t in ct], [cr["by_time"][t]["odr_max_abs_dev_sites_5to8"] for t in ct], color=S1, lw=1.6,
                    marker="s", ms=4, label="round 1b, paper-style ODR")
            ax.plot([float(t) for t in ct], [cr["by_time"][t]["paper_ibm_torino_max_abs_dev_sites_5to8"] for t in ct],
                    ls="none", marker="o", ms=4.5, mfc=INK, mec=SURFACE, label="paper's ibm_torino (published)")
            ax.set_title(f"arm {arm} (round 1)  ·  round 1b and paper for reference")
            ax.set_xlabel("t")
        axes[0].set_ylabel("max |Dₓ − exact| at x = 5..8")
        h, l = axes[0].get_legend_handles_labels()
        fig.legend(h, l, loc="upper center", ncols=3, fontsize=8, bbox_to_anchor=(0.5, 1.12))
        save(fig, out, "fig3_rehearsal")

    # ---- fig 4: Arm N (round 2) against alpha
    rn = load(REPO / "bundle_armN/reference_armN.json")
    ac = load(res / "armN/armN_check.json")
    fn = load(res / "noise/fake_marrakesh_armN_results_armN.json")
    if rn and ac:
        al = rn["meta"]["alphas"]
        keys = [f"a{int(round(a * 100)):03d}" for a in al]
        fig, axes = plt.subplots(1, 4, figsize=(12, 3.2))
        panels = [(n, "interior") for n in (2, 4, 6)] + [(6, "boundary")]
        for ax, (n, what) in zip(axes, panels):
            t = f"t={n * 0.5:.1f}"
            ax.plot(al, [rn[k][str(n)][what] for k in keys], color=S2, lw=1.6, marker="o", ms=4,
                    label="the circuits, exact (reference_armN.json)")
            ax.plot(al, [ac["model_vs_reference"]["per_alpha"][k][t][f"continuous_{what}"] for k in keys], color=S3,
                    lw=1.6, ls="--", label="continuous-time exp(−iH(α)t)")
            if what == "interior" and n == 6:
                tab_ = ac["prereg_table"]["rows"]
                ax.plot(al, [tab_[k]["table"] for k in keys], ls="none", marker="o", ms=5, mfc=SURFACE, mec=INK, mew=1.2,
                        label="PREREGISTRATION_armN.md table")
            if fn:
                ax.errorbar(al, [fn["per_alpha"][k][t][what] for k in keys],
                            yerr=[fn["per_alpha"][k][t][f"{what}_err_joint"] for k in keys], color=S4, lw=1.6,
                            marker="s", ms=4, capsize=2, label="FakeMarrakesh rehearsal (readout-corrected)")
            if what == "boundary":
                ax.axhline(0.7, color=INK2, lw=0.9, ls=":", label="pre-registered boundary floor 0.7")
            else:
                ax.axhline(0.0, color=MUTED, lw=0.8)
            ax.set_title(f"{what}, t = {n * 0.5:.0f}")
            ax.set_xlabel("α  (P1 hopping scaled by 1 − α)")
            ax.set_xticks(al)
        axes[0].set_ylabel("vacuum-subtracted mean D")
        hs, ls_ = [], []
        for ax in axes:
            for h, l in zip(*ax.get_legend_handles_labels()):
                if l not in ls_:
                    hs.append(h)
                    ls_.append(l)
        fig.legend(hs, ls_, loc="upper center", ncols=3, fontsize=8, bbox_to_anchor=(0.5, 1.12))
        save(fig, out, "fig4_armN")
    print("figures written to", out)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
