# Results Register

**A qualitative, paper-style register of completed outcomes and of software validation. The automatically maintained software-verification log is [results.md](../results.md) at the repository root and is not hand-edited; this register is the curated record. No numerical research result, source identifier, or research artifact is recorded here, per the [release boundary](RELEASE_BOUNDARY.md).**

## Completed outcomes

**Table 1.** Research component status. Supportive, non-supportive, and mixed outcomes are all retained.

| Component | Status | Outcome (bounded, qualitative) |
|---|---|---|
| Component–motion encoding route | Completed; archived (issues #1, #6) | Limited supportive held-out association in the eligible animals under the fixed observational protocol |
| Annotation-related and combined predictors | Completed; archived (record within issues #1, #6; gated follow-up #5 closed as superseded) | Annotation evidence heterogeneous; combined predictors not uniformly better than motion-related predictors |
| Separate observational prediction route | Completed; archived (issues #2, #7) | Non-supportive overall; held-out improvement relative to the fixed baseline directionally mixed |
| Cross-route or cross-project synthesis | Not performed | The two routes remain separate and are not pooled |

**Table 2.** Software-safeguard record.

| Safeguard | Behavior | Synthetic-test status |
|---|---|---|
| `tools/restricted_pickle_reader.py` | Rejects every pickle global reference; basic structures still load | Covered by `tests/test_restricted_pickle_reader.py` |
| `tools/release_boundary_scan.py` | Whole-tree scan of Git-tracked paths and text; fail-closed when Git is unavailable; exemptions scoped per rule and documented | Covered by `tests/test_release_boundary_scan.py` |

**Table 3.** Validation record. Each row is one execution of the repository's own checks; no row covers any research claim.

| Date | Commit / scope | Outcome | Environment |
|---|---|---|---|
| 2026-11-02 | `95bc32a`; synthetic test suite | 9 passed, 0 failed | Python 3.11, CPU-only |
| 2026-11-29 | `0da2ea1`; fresh clone of `main`: test suite and scanner | 19 passed, 0 failed; scanner reported no concerns and 3 tracked paths covered by a declared exemption | Python 3.11, CPU-only |
| 2026-11-29 | `0da2ea1`; continuous integration run 46235533369 on Python 3.10, 3.11, 3.12 | 3 of 3 legs succeeded, each running both checks | GitHub Actions, ubuntu-latest |
| 2026-12-05 | Clean-room reconstruction of `main` for the documentation restructuring: test suite and scanner before and after the edits | 19 passed, 0 failed in both states; scanner reported no concerns in both states | Python 3.12, CPU-only, standard library only |

The 2026-12-05 row was produced in a clean-room reconstruction that rebuilt every tracked text file except two pre-existing reference documents (`docs/INTRODUCTION.md`, `docs/EXTENDED_INTRODUCTION.md`) and the pre-existing illustration (`docs/figures/01-concept-schematic.png`); the exempted-path count in that reconstruction therefore differs from the full-tree count recorded for 2026-11-29, and the full tree remains covered by continuous integration. The two fork pull requests open at the time of that run (#21, #22) were not executed; they are deferred to owner review.

## Pre-registered structure for any approved future evaluation

**Table 4.** Pre-registered shell for any future owner-approved evaluation. Empty by design: a row may be added only after the scientific-owner gate (issue #17, drafted through children #19 and #20) approves a separately governed data boundary, and after intended inference, eligibility rules, predictors, baseline, held-out partition, and success criteria are stated before outcomes are inspected.

| Route | Intended inference | Eligibility rules | Predictors | Baseline | Held-out partition | Success criteria | Outcome |
|---|---|---|---|---|---|---|---|
| — | — | — | — | — | — | — | — |

## Figure inventory

**Figure 1.** `docs/figures/01-concept-schematic.png` — concept schematic: from a brain-wide movie to components and honest prediction. Owner-approved generated illustration carrying no research output, measurement, or result; tracked Mermaid source in [concept_figure.md](concept_figure.md).

## Provenance and null-result policy

- Completed outcomes in Table 1 are qualitative and bounded by the [release boundary](RELEASE_BOUNDARY.md); the full interpretive wording, including non-claims, is in [CURRENT_RESULTS_AND_DISCUSSION.md](CURRENT_RESULTS_AND_DISCUSSION.md).
- Non-supportive and mixed outcomes are recorded with the same prominence as supportive ones; no outcome is dropped for being unfavorable.
- No empirical content is added to this register until the scientific-owner gate approves it; software-validation rows may be added whenever the repository's checks are executed.
