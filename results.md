# Results

**A software-verification record. Each row of the table below is one execution of
this repository's own checks against a named commit. No scientific result, and
no research finding, is recorded in this file.**

## Verification runs

| Date | Commit | Scope | Outcome | Environment |
|---|---|---|---|---|
| 2026-11-02 | `95bc32a` | Synthetic test suite | 9 passed, 0 failed, 0 errors, 0 skipped, 0.8 s | Python 3.11, CPU-only, no GPU |

Reproduce the current state with the validation commands documented in the
README:

```bash
python3 -m unittest discover -s tests -v
python3 tools/release_boundary_scan.py
```

## What this establishes

- The code imports cleanly, and the synthetic test suite passes with no failures.
- The exact counts of each execution are in the table above.
- That is real evidence, and it is the kind of evidence this project previously
  lacked.

## What this does NOT establish

- **No scientific claim is verified by a passing unit test.** These tests check
  that functions behave as specified -- not that a biological or computational
  hypothesis holds.
- **No benchmark, metric, or comparative result was reproduced.** The unit tests
  are not experiments.
- **Coverage was not measured.** A passing suite can still leave large areas
  untested.
- **Statistical significance was not assessed.** No experiment was run, so there
  is nothing to test.

## Negative and unverified results

Recorded explicitly, so they are not mistaken for successes:

- **No empirical result was reproduced for this repository.** Any finding
  described in the README or `docs/` was not re-derived here.
- **The test suite passing is not evidence the research is correct.** It is
  evidence the code is internally consistent.

## Reproducing

```bash
python3 -m unittest discover -s tests -v
python3 tools/release_boundary_scan.py
```

The command previously recorded here was `PYTHONPATH=$PWD:$PWD/src pytest -q`.
It could not run in a clean checkout: this repository declares no dependency on
`pytest`, and it has no `src/` directory. The standard-library `unittest`
command above is the validation command documented in the README.
