# Release Boundary

## Purpose

This public repository contains data-free engineering support and a concise qualitative account of two completed, separate observational analyses. The status record states their bounded supportive and non-supportive outcomes without exposing research artifacts, numerical outputs, or source-specific operational details.

## Permitted material

Permitted material includes a high-level project description, qualitative outcome statements with explicit limitations, conceptual methods scope, contribution guidance, ignore rules, a read-only boundary scanner, and synthetic tests. Outcome statements must avoid numerical values, source identifiers, access records, and causal, mechanistic, or cross-system interpretation.

## Excluded material

The tree must not contain raw, intermediate, or derived research artifacts; figures or figure specifications; downloaded files; archives; notebooks; third-party source material; external metadata; access or activity logs; internal indexes; data-dependent tests; or tests that write to repository data, result, figure, download, archive, or output locations. These exclusions apply to the whole tree except for the documented exemptions listed below.

## Documented exemptions

The scanner waives a specific rule for a specific tracked path. Every waiver is scoped to the rules it needs, so a file that is exempt from one check is still subject to every other check: no exemption disables the whole rule set for a file. The scanner prints how many tracked paths a waiver covers on every run, so the size of the blind spot stays visible in the command output.

| Tracked path | Waived rule | Rationale |
|---|---|---|
| `docs/INTRODUCTION.md` | network address | The file carries the project's verified reference list. |
| `docs/INTRODUCTION.md` | DOI-like identifier | The same reference list carries citation identifiers. |
| `docs/EXTENDED_INTRODUCTION.md` | network address | The file carries a verified reference list. |
| `docs/figures/` | path rules | Owner-approved generated conceptual illustrations. The tracked schematic carries no research output, measurement, or result. |

No other tracked path is exempt. A file that is added to the tree later is subject to every rule unless an owner-approved waiver is added to the table above and to the scanner at the same time.

## Boundary check

`tools/release_boundary_scan.py` obtains the tracked-file list from Git, checks only those paths, and reads only tracked text files. It does not enumerate untracked files, open local data, access the network, or create artifacts. The check is a safeguard rather than a substitute for owner review.

The scan always covers the **whole** Git working tree. The root is resolved through Git rather than taken from the current directory, so starting the command in a subdirectory reports the same tracked paths, and the same findings, as starting it at the root. A directory that is not inside a Git working tree is reported as unavailable (exit status 2) rather than scanned.

Run it from a Git working tree:

```bash
python3 tools/release_boundary_scan.py
```

A nonzero exit status identifies paths or text requiring review. Review changes manually as well, especially documentation changes that could introduce numerical results, source-specific records, or claims beyond the documented observational inference.
