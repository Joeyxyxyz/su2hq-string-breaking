# Reference experiment: source of the published numbers

A. N. Ciavarella, "String breaking in the heavy quark limit with scalable circuits",
Phys. Rev. D 111, 054501 (2025), DOI 10.1103/PhysRevD.111.054501; arXiv:2411.05915
(v1 2024-11-08, v2 2025-02-10). The arXiv listing carries a CC BY 4.0 licence; the data below
are reproduced under it, with this attribution.

`ciavarella2025_appendixB_tables.json` holds Appendix B of arXiv v2: Tables I–XIII (12 staggered
sites, t = 1..13) and Tables XIV–XVIII (104 staggered sites, t = 1..5). Each row has x, the
"Classical Simulation" value and the error-mitigated `ibm_torino` value with its error. Both columns
are vacuum-subtracted: the string state minus the vacuum, both time-evolved. The observable is
P0,x P1,x+1 + P1,x P0,x+1 (a quark or antiquark on the site between links x and x+1).

How the file was made, and how to re-make it:

    mkdir -p .cache/paper
    curl -fsSL -o .cache/paper/arXiv-2411.05915v2.tar.gz https://arxiv.org/src/2411.05915v2
    python3 -I checks/extract_paper_tables.py .cache/paper/arXiv-2411.05915v2.tar.gz reference_paper/ciavarella2025_appendixB_tables.json

The script refuses a tarball whose sha256 is not
`131cd01db902bfe8016f0956ef66406ed29f8ab0a5cfffd9e07042958bbbae21`. It reads only `main.tex`
and parses the table rows as text; nothing in the tarball is executed. It needs only the Python
standard library. `./verify.sh --network` repeats both steps and requires an identical file.

The paper also reports values it only plots: the SC²-VQE angles θ₁(L) and θ₂(L) (Figs. 6–7),
the average fidelity O(L) (Fig. 5) and the meson dispersion (Fig. 13). The values used in
`checks/paper_compare.py` were read from the vector data of those figure PDFs, in the same arXiv
source, on 2026-11-04. Two separate Claude Code research passes did this; their scripts and outputs
are in `notes/research-2026-11-04/`. The values are labelled "digitized" wherever they appear. They are cross-checked by recomputing the SC²-VQE
optimum from the paper's equations (`checks/paper_compare.py`, section `sc2vqe`).

The journal's version of record could not be read, because the APS page returned HTTP 403. Crossref
lists 98 references for it against 114 in arXiv v2, so its text may differ from v2. Nothing here
depends on text that might differ.
