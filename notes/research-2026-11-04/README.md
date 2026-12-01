# Research notes of 2026-11-04 (working notes, not a publication)

These are the working notes, scripts and outputs of the research passes behind COMPARISON.md and
REPORT.md. They were produced on 2026-11-04 by separate **Claude Code research passes**, AI agents
run under Joey's direction. They are not independent human reviewers. They are kept so that every
statement in the documents that cites them can be checked. They are not peer reviewed.

| Path | What it is |
|---|---|
| `paper_extract_A.md`, `paper_extract_A_body.md` | Reader A: a full extraction of Ciavarella, PRD 111, 054501 (arXiv:2411.05915v1/v2), read from the arXiv TeX source and the figures' vector data |
| `paper_extract_B.md` | Reader B: the same extraction, done separately |
| `physics_audit.md` | Auditor C: reconciles A and B against the source, and audits the bundle's physics against the paper (the arm-A fit, the frame of the observable, ODR-lite) |
| `code_audit.md` | The code, statistics and run-instruction audit of the bundle as received |
| `survey.md` | Literature survey of related hardware experiments, with the citation checks |
| `figdata_section.md`, `tables_section.md` | Reader A's notes on the digitized figure data and the tables |
| `reader_A_tools/`, `reader_A_outputs/` | Reader A's scripts (a whitelist QASM parser and simulator, statistics checks) and their outputs |
| `reader_B_scripts/`, `reader_B_digitized/` | Reader B's scripts, including the PDF vector digitizer, and the digitized values of Figs. 1–7, 9–11, 13, 14 and 16 |
| `auditor_C_scripts/`, `auditor_C_outputs/` | Auditor C's scripts and outputs: `fit_frames.out` (the arm-A fit), `compare_tables.out`, `overlap_check.out` (Fig. 5), `odr_lite_noise*` |
| `literature_metadata/` | The arXiv-API and INSPIRE responses the survey's citation checks rest on, the Crossref record of the paper, the paper's arXiv abstract page for v2 (`arxiv_abs_2411.05915v2.html`, saved for its licence line during review round 2, at 2026-11-05 02:03 UTC), and the small query scripts. The Semantic Scholar count was read through WebFetch and is not saved. On 2026-12-01 the 23 abstracts that INSPIRE's CC0 waiver does not cover were removed from `insp_cites_2411.05915.json` and `.txt` (NOTICE, section 2b). |

**Not copied** (licensing or size):
* the PDFs and TeX sources of the paper and of the other papers;
* full-text dumps of the paper;
* the contents of the unlicensed repository `zhiyaol/string-breaking`;
* web pages, except the arXiv abstract page listed above;
* a 0.7 MB probability dump that the scripts regenerate.

The paper's tables used in this working copy are in `reference_paper/`, under CC BY 4.0;
`reference_paper/SOURCE.md` gives the evidence for that licence. The figure values digitized here
come from the paper's figures, under the same licence, and are attributed to it.

**Absolute paths.** The scripts and notes refer to the session's temporary scratch directory
(`/tmp/claude-1000/.../scratchpad/research/`), where they ran. Relative to this folder, that
directory's layout maps onto the names above.

**Status.** Where these notes and the repository's checks disagree, the repository's checks under
`checks/`, with their outputs in `results/`, are authoritative. They were rerun from the
one-command pipeline. The notes record how the conclusions were first reached.
