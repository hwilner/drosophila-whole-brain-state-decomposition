#!/usr/bin/env python3
"""Check Git-tracked material against the public release boundary.

The scanner intentionally asks Git for tracked paths and reads text only from that
list. It does not enumerate untracked files, access the network, or write files.

The scan always covers the whole Git working tree. The root is resolved through
Git rather than taken from the current working directory, so starting the scan
in a subdirectory cannot quietly narrow it to that subtree.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence


_BLOCKED_PATH_PARTS = (
    "data/",
    "datasets/",
    "results/",
    "outputs/",
    "figures/",
    "artifacts/",
    "metadata/",
    "downloads/",
    "archives/",
    "external/",
    "external_docs/",
    "external_sources/",
    "source_material/",
    "third_party/",
    "notebooks/",
    "logs/",
    "access_logs/",
)
_BLOCKED_SUFFIXES = (
    ".csv",
    ".tsv",
    ".tab",
    ".json",
    ".xml",
    ".parquet",
    ".feather",
    ".h5",
    ".hdf5",
    ".nwb",
    ".mat",
    ".npy",
    ".npz",
    ".pkl",
    ".pickle",
    ".ipynb",
    ".tif",
    ".tiff",
    ".png",
    ".jpg",
    ".jpeg",
    ".pdf",
    ".xls",
    ".xlsx",
    ".zip",
    ".7z",
    ".rar",
    ".tar",
    ".gz",
)
_TEXT_RULES = (
    ("network address", re.compile(r"https?://", re.IGNORECASE)),
    (
        "email address",
        re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.IGNORECASE),
    ),
    ("DOI-like identifier", re.compile(r"\b10\.\d{4,9}/\S+", re.IGNORECASE)),
    (
        "outcome-style claim",
        re.compile(
            r"\b(?:we|this (?:study|analysis))\s+(?:found|showed|demonstrated|observed)\b",
            re.IGNORECASE,
        ),
    ),
)

# Exemptions are declared once, scoped to the single rule (or rules) each one
# needs. A file that is exempt from one check stays subject to every other
# check, so an exemption can never silently disable the whole rule set for a
# file. Every entry here is listed in docs/RELEASE_BOUNDARY.md.
_TEXT_RULE_EXEMPTIONS: dict[str, tuple[str, ...]] = {
    # The project reference list carries verified links and citation
    # identifiers, so those two rules are waived; every other rule still
    # applies to the file.
    "docs/INTRODUCTION.md": ("network address", "DOI-like identifier"),
    "docs/EXTENDED_INTRODUCTION.md": ("network address",),
}
_PATH_EXEMPTIONS: dict[str, str] = {
    # Owner-approved generated conceptual illustrations. The tracked schematic
    # carries no research output, measurement, or result.
    "docs/figures/": "owner-approved generated conceptual illustrations",
}
_PATH_RULE_LABEL = "path rules"


@dataclass(frozen=True)
class Violation:
    """Describe one tracked path or text item that requires release review.

    Attributes:
        path: Repository-relative path of the item.
        reason: Concise explanation of the boundary concern.
    """

    path: Path
    reason: str


@dataclass(frozen=True)
class ScanResult:
    """Describe the outcome of one scan of a Git working tree.

    Attributes:
        violations: Items that require owner review.
        exempted_paths: Tracked paths covered by at least one declared exemption.
    """

    violations: list[Violation]
    exempted_paths: list[Path]


def _working_tree_root(start: Path) -> Path:
    """Return the Git working-tree root that contains ``start``.

    Args:
        start: Directory from which to locate the enclosing working-tree root.

    Returns:
        Absolute path of the enclosing Git working-tree root.

    Raises:
        RuntimeError: If Git cannot locate a working-tree root.
    """
    completed = subprocess.run(
        ["git", "-C", str(start), "rev-parse", "--show-toplevel"],
        check=False,
        capture_output=True,
    )
    if completed.returncode != 0:
        message = completed.stderr.decode("utf-8", errors="replace").strip()
        raise RuntimeError(message or "Git could not locate a working-tree root.")
    top_level = completed.stdout.decode("utf-8", errors="replace").strip()
    if not top_level:
        raise RuntimeError("Git reported an empty working-tree root.")
    return Path(top_level)


def _tracked_files(root: Path) -> list[Path]:
    """Return repository-relative tracked paths obtained from Git.

    Args:
        root: Root of the Git working tree to inspect.

    Returns:
        Tracked repository-relative paths.

    Raises:
        RuntimeError: If Git cannot provide the tracked-file list.
    """
    completed = subprocess.run(
        ["git", "-C", str(root), "ls-files", "-z"],
        check=False,
        capture_output=True,
    )
    if completed.returncode != 0:
        message = completed.stderr.decode("utf-8", errors="replace").strip()
        raise RuntimeError(message or "Git could not list tracked files.")
    return [Path(item) for item in completed.stdout.decode("utf-8").split("\0") if item]


def declared_exemptions() -> tuple[tuple[str, str], ...]:
    """Return every declared exemption as a (tracked path, waived rule) pair.

    Returns:
        One pair per declared exemption, in declaration order.
    """
    pairs = [
        (path, rule)
        for path, rules in _TEXT_RULE_EXEMPTIONS.items()
        for rule in rules
    ]
    pairs.extend((prefix, _PATH_RULE_LABEL) for prefix in _PATH_EXEMPTIONS)
    return tuple(pairs)


def text_rule_labels() -> tuple[str, ...]:
    """Return the labels of the text rules the scanner applies.

    Returns:
        One label per text rule, in application order.
    """
    return tuple(label for label, _ in _TEXT_RULES)


def _exemptions_for(relative_path: Path) -> tuple[str, ...]:
    """Return the labels of the rules waived for one tracked path.

    Args:
        relative_path: A repository-relative tracked path.

    Returns:
        The waived rule labels, empty when the path has no exemption.
    """
    waived = list(_TEXT_RULE_EXEMPTIONS.get(relative_path.as_posix(), ()))
    normalized = relative_path.as_posix().lower()
    if any(normalized.startswith(prefix) for prefix in _PATH_EXEMPTIONS):
        waived.append(_PATH_RULE_LABEL)
    return tuple(waived)


def _text_rules_for(relative_path: Path) -> tuple[tuple[str, re.Pattern[str]], ...]:
    """Return the text rules that apply to one tracked path.

    Args:
        relative_path: A repository-relative tracked path.

    Returns:
        The text rules that are not waived for that path.
    """
    waived = set(_TEXT_RULE_EXEMPTIONS.get(relative_path.as_posix(), ()))
    if not waived:
        return _TEXT_RULES
    return tuple(rule for rule in _TEXT_RULES if rule[0] not in waived)


def _path_reason(relative_path: Path) -> str | None:
    """Return a release-boundary concern for a tracked path, if present.

    Args:
        relative_path: A repository-relative tracked path.

    Returns:
        A reason string when the path is excluded, otherwise ``None``.
    """
    normalized = relative_path.as_posix().lower()
    if any(normalized.startswith(prefix) for prefix in _PATH_EXEMPTIONS):
        # Owner-approved exemption: generated conceptual illustrations.
        return None
    if any(part in normalized for part in _BLOCKED_PATH_PARTS):
        return "path is within an excluded local-material area"
    if normalized.endswith(_BLOCKED_SUFFIXES):
        return "path has an excluded data, notebook, or archive suffix"
    return None


def scan_repository(root: Path | None = None) -> ScanResult:
    """Scan a Git working tree and report both findings and waived paths.

    Args:
        root: Directory from which to locate the Git working-tree root. Uses the
            current working directory when omitted. The scan always covers the
            whole working tree, even when this directory is a subdirectory of it.

    Returns:
        The violations found and the tracked paths covered by a declared exemption.

    Raises:
        RuntimeError: If the working-tree root cannot be located or tracked paths
            cannot be listed.
    """
    working_root = _working_tree_root(root if root is not None else Path.cwd())
    violations: list[Violation] = []
    exempted_paths: list[Path] = []
    for relative_path in _tracked_files(working_root):
        if relative_path.is_absolute() or ".." in relative_path.parts:
            violations.append(Violation(relative_path, "tracked path is not safely relative"))
            continue
        if _exemptions_for(relative_path):
            exempted_paths.append(relative_path)
        path_reason = _path_reason(relative_path)
        if path_reason:
            violations.append(Violation(relative_path, path_reason))
        absolute_path = working_root / relative_path
        if absolute_path.is_symlink():
            violations.append(Violation(relative_path, "tracked symbolic link requires review"))
            continue
        if not absolute_path.is_file():
            continue
        try:
            text = absolute_path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for label, pattern in _text_rules_for(relative_path):
            if pattern.search(text):
                violations.append(Violation(relative_path, f"tracked text contains {label}"))
    return ScanResult(violations=violations, exempted_paths=exempted_paths)


def scan_tracked_tree(root: Path | None = None) -> list[Violation]:
    """Inspect only Git-tracked paths and decodable tracked text for boundary issues.

    Args:
        root: Directory from which to locate the Git working-tree root. Uses the
            current working directory when omitted. The scan always covers the
            whole working tree, even when this directory is a subdirectory of it.

    Returns:
        Violations found in tracked paths or tracked UTF-8 text.

    Raises:
        RuntimeError: If the working-tree root cannot be located or tracked paths
            cannot be listed.
    """
    return scan_repository(root).violations


def main(argv: Sequence[str] | None = None) -> int:
    """Run the release-boundary scan and print a reviewable summary.

    Args:
        argv: Optional command-line arguments, excluding the program name.

    Returns:
        Zero when no violations are found; one for violations; two when Git cannot
        locate the working-tree root or provide a tracked-file list.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--root",
        type=Path,
        default=None,
        help=(
            "Directory from which to locate the Git working-tree root "
            "(default: the current directory)"
        ),
    )
    args = parser.parse_args(argv)
    try:
        result = scan_repository(args.root)
    except RuntimeError as error:
        print(f"release-boundary scan unavailable: {error}", file=sys.stderr)
        return 2
    if result.violations:
        for violation in result.violations:
            print(f"{violation.path}: {violation.reason}")
    else:
        print("release-boundary scan: no tracked-path or tracked-text concerns found")
    # Report the size of the declared exemptions so that the blind spot they
    # create stays visible in the command output.
    print(
        f"release-boundary scan: {len(result.exempted_paths)} tracked path(s) "
        "covered by a declared exemption"
    )
    return 1 if result.violations else 0


if __name__ == "__main__":
    raise SystemExit(main())
