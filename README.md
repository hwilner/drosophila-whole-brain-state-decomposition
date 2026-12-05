# Drosophila Whole-Brain State Decomposition

This independent research repository records two completed, separate observational analyses of neural–behavioural encoding in *Drosophila* and provides data-free safety and release tools.

## Introduction

The research question is whether time-varying brain-wide activity in behaving *Drosophila* can be described as a small set of state-like components that carry predictive information about behaviour. The project completed two observational routes that were deliberately kept separate: a component–motion encoding route and a distinct observational prediction route. Both are recorded with bounded, qualitative outcomes and explicit non-claims; no causality, mechanism, common neural state, learning, or cross-system conclusion is asserted. The full narrative is in [Introduction for new readers](docs/INTRODUCTION.md).

## Extended introduction

[Extended introduction for readers with no neuroscience background](docs/EXTENDED_INTRODUCTION.md) explains the project from first principles, including the worked arithmetic of the encoding model. The concept figure below summarizes the analysis shape; its tracked Mermaid source is [docs/concept_figure.md](docs/concept_figure.md), and the rendered illustration is an owner-approved exemption to the path rules (see [Release boundary](docs/RELEASE_BOUNDARY.md)).

![Concept schematic: from a brain-wide movie to components and honest prediction](docs/figures/01-concept-schematic.png)

**Figure 1.** The analysis shape this repository documents. A behaving fly is recorded brain-wide while behavioural signals are measured; the correlated movie is decomposed into a few compact components; an encoding model predicts components from behaviour; and the only verdict that counts is whether the model predicts observations it was never fitted on. Every interpretive claim stops at predictive association — causation and mechanism are explicitly out of reach.

## Materials and methods

### What is included

| Path | Contents |
|---|---|
| `tools/restricted_pickle_reader.py` | Generic fail-closed deserialization utility. |
| `tools/release_boundary_scan.py` | Tracked-text and tracked-path release-boundary scanner. |
| `tests/` | Synthetic tests for retained safety and release tooling. |
| `docs/` | Research status, methods scope, deferred directions, and contribution guidance. |

### Design decisions

Summarized from [Methods and contributor guide](docs/METHODS.md):

- **Fail-closed over fail-open.** The unpickler rejects *all* global references, and the scanner exits with status 2 when it cannot enumerate tracked files; a safety check that cannot run reports failure loudly rather than succeeding quietly.
- **Git-tracked scope only.** The scanner checks `git ls-files` output rather than walking the filesystem, because the release boundary concerns what is published, not a developer's local scratch files.
- **Synthetic tests only.** Every test fixture is constructed in code and never resembles research material, so the data-free boundary is structurally guaranteed.
- **Routes kept separate.** The two completed analyses answer different questions with different designs and are never pooled.
- **Scoped exemptions.** Each scanner exemption waives only the rules it needs and is documented with its rationale in [Release boundary](docs/RELEASE_BOUNDARY.md); no exemption disables the whole rule set for a file.
- **unittest convention.** Validation runs on the Python standard library alone; no third-party dependency is required.

### Validation

```bash
python -m unittest discover -s tests -v
python tools/release_boundary_scan.py
```

A nonzero exit from the release-boundary scanner means that one or more tracked paths or tracked text passages require review before release. The scanner is a safeguard that assists manual owner review; it does not replace it.

### Task plan

The plan is tracked as atomic GitHub issues with size estimates and dependency notes (issues #1–#25; numbers 18, 21, and 22 are not issues — 21 and 22 are open pull requests).

| Issues | Scope | Depends on |
|---|---|---|
| #1, #2, #6, #7 | Archival records of the two completed routes | — (closed) |
| #3, #5 | Association/prediction/causation wording review; gated annotation-predictor evaluation | — (closed; #5 superseded) |
| #4, #8, #9, #10 | Synthetic scanner edge-case tests | — (closed; #4 superseded) |
| #11 | Synthetic builtins-global rejection test | — (open; proposed in pull request #21) |
| #12, #13 | Scanner exit-status wording; held-out interpretation limit | — (closed) |
| #14 | Descriptive contributor-guidance link text | — (open; related pull request #22) |
| #15 | Integrate the release-scanner synthetic tests | #8, #9, #10 — all closed, prerequisites complete |
| #16 | Integrate the public documentation boundary review | #12, #13 (closed) and #14 (open — still blocked) |
| #17 | Scientific-owner gate for future data-dependent work (tracking umbrella) | — (open; children #19 and #20) |
| #19, #20 | Draft the owner-gate and data-boundary outline; draft required elements for any approved future plan | #17 (open) |
| #23, #24, #25 | Whole-tree scan from any directory; scoped, documented exemptions; checks in continuous integration | — (closed) |

## Results

The completed observational outcomes are qualitative and bounded. They are recorded in full in [Current results and discussion](docs/CURRENT_RESULTS_AND_DISCUSSION.md) and indexed in the paper-style results register [docs/RESULTS.md](docs/RESULTS.md). The automatically maintained software-verification record is [results.md](results.md); it logs executions of the repository's own checks and no scientific result.

**Table 1.** Research status.

| Completed work | Outcome |
|---|---|
| Component–motion encoding analysis | Held-out component–motion encoding was positive in the eligible animals under the fixed observational protocol. |
| Annotation-related and combined predictors | Annotation evidence was heterogeneous, and combined predictors were not uniformly better than motion-related predictors. |
| Separate observational prediction analysis | Non-supportive overall: held-out improvement relative to its fixed baseline was directionally mixed. |
| Cross-route or cross-project synthesis | Not performed; the two analyses remain separate and are not pooled. |

**Current conclusion:** one source-specific route supports a limited observational component–motion association. The second route is non-supportive for its own predictive question. Together they do **not** establish causality, a common neural state, learning, a shared mechanism, or a cross-system conclusion.

## Keywords

*Drosophila*, neural–behavioural encoding, observational analysis, held-out prediction, computational neuroscience, reproducible research safeguards.

## Contributing

Contributions are welcome for data-free software quality, synthetic tests, documentation, accessibility, and release controls. Please read [Contributing](CONTRIBUTING.md) and the [research status](docs/STATUS_AND_PLAN.md) before opening a change.

## Documentation

- [Introduction for new readers](docs/INTRODUCTION.md)
- [Extended introduction for readers with no neuroscience background](docs/EXTENDED_INTRODUCTION.md)
- [Methods and contributor guide](docs/METHODS.md)
- [Current results and discussion](docs/CURRENT_RESULTS_AND_DISCUSSION.md)
- [Results register](docs/RESULTS.md)
- [Research status and plan](docs/STATUS_AND_PLAN.md)
- [Methods scope](docs/METHODS_SCOPE.md)
- [Release boundary](docs/RELEASE_BOUNDARY.md)
- [Deferred and dropped directions](docs/DEFERRED_AND_DROPPED_DIRECTIONS.md)
