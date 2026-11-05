# Reference experiment: source of the published numbers

A. N. Ciavarella, "String breaking in the heavy quark limit with scalable circuits",
Phys. Rev. D 111, 054501 (2025), DOI 10.1103/PhysRevD.111.054501; arXiv:2411.05915
(v1 2024-11-08, v2 2025-02-10). The arXiv listing of v2 carries a CC BY 4.0 licence: its abstract
page links http://creativecommons.org/licenses/by/4.0/ as "Rights to this article". That page is
saved as `notes/research-2026-11-04/literature_metadata/arxiv_abs_2411.05915v2.html` (fetched
2026-11-05 02:03 UTC; sha256 `a5e016ef935f74828e6887f5df4c2d4978d0852851f3879f2e75a4d4fcc378a3`).
The research notes also record CC BY 4.0 on the eScholarship (LBNL) copy of v2. Crossref lists the
APS default licence for the journal version, so everything reproduced here comes from the arXiv v2
source. The data below are reproduced under CC BY 4.0, with this attribution.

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
are in `notes/research-2026-11-04/`. The values are labelled "digitized" wherever they appear. They
are cross-checked by recomputing the SC²-VQE optimum from the paper's equations
(`checks/paper_compare.py`, section `sc2vqe`).

The journal's version of record could not be read, because the APS page returned HTTP 403. Crossref
holds 98 of its references, numbered up to 115 as in arXiv v2, so the count does not show that its
text differs. Nothing here depends on the journal's text.
