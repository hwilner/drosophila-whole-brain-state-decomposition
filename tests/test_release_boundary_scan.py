"""Synthetic, data-free tests for the tracked-tree release-boundary scanner."""

from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tools.release_boundary_scan import (
    declared_exemptions,
    scan_tracked_tree,
    text_rule_labels,
)

_REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
_EXEMPTION_SECTION_TITLE = "## Documented exemptions"


def _documented_exemptions(document: Path) -> list[tuple[str, str, str]]:
    """Return the rows of the documented-exemption table.

    Args:
        document: Path of the release-boundary document.

    Returns:
        One (tracked path, waived rule, rationale) tuple per documented row.
    """
    rows: list[tuple[str, str, str]] = []
    in_section = False
    for line in document.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            in_section = line.strip() == _EXEMPTION_SECTION_TITLE
            continue
        if not in_section or not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) != 3:
            continue
        if cells[0] == "Tracked path" or not cells[0].strip("- "):
            # Skip the header row and the Markdown table separator.
            continue
        rows.append((cells[0].strip("`"), cells[1], cells[2]))
    return rows


def _init_git_repository(root: Path) -> None:
    """Turn a directory into a throwaway Git working tree.

    The scanner resolves its root through Git, so a fixture that is not a Git
    working tree cannot be scanned at all.

    Args:
        root: Directory to initialize as a Git repository.
    """
    subprocess.run(
        ["git", "init", "--quiet", str(root)],
        check=True,
        capture_output=True,
    )


class ReleaseBoundaryScanTests(unittest.TestCase):
    """Exercise scanner behavior using temporary documentation-only fixtures."""

    def test_accepts_safe_tracked_text(self) -> None:
        """A tracked documentation file without boundary indicators is accepted."""
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            _init_git_repository(root)
            (root / "README.md").write_text("Independent research scaffold.\n", encoding="utf-8")
            with patch(
                "tools.release_boundary_scan._tracked_files",
                return_value=[Path("README.md")],
            ):
                self.assertEqual(scan_tracked_tree(root), [])

    def test_reports_excluded_path_and_external_address(self) -> None:
        """Excluded paths and externally addressed tracked text are reported."""
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            _init_git_repository(root)
            (root / "NOTES.md").write_text(
                "Address: " + "http" + "s://example.invalid\n",
                encoding="utf-8",
            )
            with patch(
                "tools.release_boundary_scan._tracked_files",
                return_value=[Path("data/raw/example.npy"), Path("NOTES.md")],
            ):
                violations = scan_tracked_tree(root)
            reasons = [violation.reason for violation in violations]
            self.assertIn("path is within an excluded local-material area", reasons)
            self.assertIn("tracked text contains network address", reasons)

    def test_reports_source_identifier_and_outcome_style_language(self) -> None:
        """Synthetic prohibited text patterns are reported for owner review."""
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            _init_git_repository(root)
            (root / "NOTES.md").write_text(
                "Identifier " + "10" + ".1234/example and this " + "analysis " + "showed a pattern.\n",
                encoding="utf-8",
            )
            with patch(
                "tools.release_boundary_scan._tracked_files",
                return_value=[Path("NOTES.md")],
            ):
                violations = scan_tracked_tree(root)
            reasons = [violation.reason for violation in violations]
            self.assertIn("tracked text contains DOI-like identifier", reasons)
            self.assertIn("tracked text contains outcome-style claim", reasons)

    def test_tracked_symbolic_link_requires_review(self) -> None:
        """A tracked symbolic link is flagged without reading its target."""
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            _init_git_repository(root)
            link = root / "linked_notes.md"
            # The synthetic link dangles: its target does not exist, so the
            # reported violation cannot depend on reading target content.
            link.symlink_to("absent_target.md")
            with patch(
                "tools.release_boundary_scan._tracked_files",
                return_value=[Path("linked_notes.md")],
            ):
                violations = scan_tracked_tree(root)
            self.assertEqual(len(violations), 1)
            self.assertEqual(violations[0].path, Path("linked_notes.md"))
            self.assertEqual(violations[0].reason, "tracked symbolic link requires review")

    def test_unsafe_tracked_relative_path_requires_review(self) -> None:
        """A tracked path escaping the working tree is flagged without reading it.

        The relative-path safety branch of scan_tracked_tree must reject
        parent-directory paths based on the tracked-file list alone, so the
        test patches that list and never creates or reads an outside file.
        """
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            _init_git_repository(root)
            # Only the escaping path is reported as "tracked"; nothing exists
            # at or outside the fixture root, so the violation can come solely
            # from the relative-path safety branch, not from file inspection.
            with patch(
                "tools.release_boundary_scan._tracked_files",
                return_value=[Path("../outside.md")],
            ):
                violations = scan_tracked_tree(root)
            self.assertEqual(len(violations), 1)
            self.assertEqual(violations[0].path, Path("../outside.md"))
            self.assertEqual(violations[0].reason, "tracked path is not safely relative")

    def test_raises_when_working_tree_root_is_unavailable(self) -> None:
        """A directory outside a Git working tree is surfaced, not scanned.

        The scanner resolves its root through Git, so a location that Git cannot
        resolve must fail loudly instead of falling back to some other root. The
        tracked-file listing is made to succeed here, so the assertion can only
        be satisfied by the root lookup itself failing.
        """
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            _init_git_repository(root)

            def fake_run(command: list[str], **kwargs: object) -> subprocess.CompletedProcess:
                """Fail only the root lookup and leave the tracked-file list usable."""
                if "rev-parse" in command:
                    return subprocess.CompletedProcess(
                        command, 128, stdout=b"", stderr=b"not a git repository"
                    )
                return subprocess.CompletedProcess(
                    command, 0, stdout=b"README.md\0", stderr=b""
                )

            with patch("tools.release_boundary_scan.subprocess.run", side_effect=fake_run):
                with self.assertRaisesRegex(RuntimeError, "not a git repository"):
                    scan_tracked_tree(root)

    def test_raises_when_tracked_list_is_unavailable(self) -> None:
        """A Git listing failure is surfaced rather than scanning untracked files."""
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            _init_git_repository(root)

            def fake_run(command: list[str], **kwargs: object) -> subprocess.CompletedProcess:
                """Succeed for the root lookup and fail for the tracked-file list."""
                if "rev-parse" in command:
                    return subprocess.CompletedProcess(
                        command, 0, stdout=str(root).encode("utf-8"), stderr=b""
                    )
                return subprocess.CompletedProcess(command, 1, stdout=b"", stderr=b"not a repository")

            with patch("tools.release_boundary_scan.subprocess.run", side_effect=fake_run):
                with self.assertRaisesRegex(RuntimeError, "not a repository"):
                    scan_tracked_tree(root)


class ExemptionTests(unittest.TestCase):
    """Verify that each exemption is scoped to one rule and is documented."""

    def test_introduction_file_exemption_covers_only_reference_rules(self) -> None:
        """A reference list is accepted, and only the reference rules are waived."""
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            _init_git_repository(root)
            introduction = root / "docs" / "INTRODUCTION.md"
            introduction.parent.mkdir(parents=True)
            # The fixture text deliberately matches the two waived rules; the
            # concatenation keeps the literal patterns out of this test file's
            # tracked text.
            introduction.write_text(
                "Reference " + "http" + "s://example.invalid and "
                + "10" + ".1234/example\n",
                encoding="utf-8",
            )
            with patch(
                "tools.release_boundary_scan._tracked_files",
                return_value=[Path("docs/INTRODUCTION.md")],
            ):
                self.assertEqual(scan_tracked_tree(root), [])

    def test_introduction_file_still_reports_email_address(self) -> None:
        """The email-address rule still applies to the exempted reference file."""
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            _init_git_repository(root)
            introduction = root / "docs" / "INTRODUCTION.md"
            introduction.parent.mkdir(parents=True)
            introduction.write_text(
                "Contact " + "owner" + "@" + "example.invalid\n",
                encoding="utf-8",
            )
            with patch(
                "tools.release_boundary_scan._tracked_files",
                return_value=[Path("docs/INTRODUCTION.md")],
            ):
                violations = scan_tracked_tree(root)
            reasons = [violation.reason for violation in violations]
            self.assertIn("tracked text contains email address", reasons)

    def test_introduction_file_still_reports_outcome_style_claim(self) -> None:
        """The outcome-style rule still applies to the exempted reference file."""
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            _init_git_repository(root)
            introduction = root / "docs" / "INTRODUCTION.md"
            introduction.parent.mkdir(parents=True)
            introduction.write_text(
                "In this " + "study " + "we " + "found a pattern.\n",
                encoding="utf-8",
            )
            with patch(
                "tools.release_boundary_scan._tracked_files",
                return_value=[Path("docs/INTRODUCTION.md")],
            ):
                violations = scan_tracked_tree(root)
            reasons = [violation.reason for violation in violations]
            self.assertIn("tracked text contains outcome-style claim", reasons)

    def test_extended_introduction_exemption_is_scoped_to_the_network_rule(self) -> None:
        """The extended introduction is exempt from the network rule only."""
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            _init_git_repository(root)
            extended = root / "docs" / "EXTENDED_INTRODUCTION.md"
            extended.parent.mkdir(parents=True)
            extended.write_text(
                "Reference " + "http" + "s://example.invalid\n",
                encoding="utf-8",
            )
            with patch(
                "tools.release_boundary_scan._tracked_files",
                return_value=[Path("docs/EXTENDED_INTRODUCTION.md")],
            ):
                self.assertEqual(scan_tracked_tree(root), [])
            extended.write_text(
                "Contact " + "owner" + "@" + "example.invalid\n",
                encoding="utf-8",
            )
            with patch(
                "tools.release_boundary_scan._tracked_files",
                return_value=[Path("docs/EXTENDED_INTRODUCTION.md")],
            ):
                violations = scan_tracked_tree(root)
            reasons = [violation.reason for violation in violations]
            self.assertIn("tracked text contains email address", reasons)

    def test_documented_exemptions_match_the_scanner(self) -> None:
        """Every declared exemption is documented, and every documented one exists.

        The exemption table in the release-boundary document is the reviewable
        record of the guard's blind spots, so an exemption that is not written
        down there is a defect, not a detail.
        """
        rows = _documented_exemptions(_REPOSITORY_ROOT / "docs" / "RELEASE_BOUNDARY.md")
        documented = {(path, rule) for path, rule, _ in rows}
        self.assertEqual(documented, set(declared_exemptions()))
        for path, rule, rationale in rows:
            self.assertTrue(
                rationale,
                f"the exemption for {path} and {rule} states no rationale",
            )

    def test_declared_exemptions_reference_real_rules(self) -> None:
        """Each waived rule names a rule the scanner actually applies."""
        labels = set(text_rule_labels())
        for path, rule in declared_exemptions():
            if rule == "path rules":
                continue
            self.assertIn(rule, labels, f"the exemption for {path} names an unknown rule")

    def test_scan_output_reports_the_exempted_path_count(self) -> None:
        """The command output states how many tracked paths an exemption covers."""
        completed = subprocess.run(
            [sys.executable, str(_REPOSITORY_ROOT / "tools" / "release_boundary_scan.py")],
            cwd=str(_REPOSITORY_ROOT),
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertIn("tracked path(s) covered by a declared exemption", completed.stdout)


class RepositoryRootTests(unittest.TestCase):
    """Verify that a scan covers the whole tracked tree from any starting directory."""

    def _build_repository(self, root: Path) -> Path:
        """Create a throwaway repository whose tracked file violates the boundary.

        Args:
            root: Directory to turn into a synthetic Git working tree.

        Returns:
            The working-tree root of the synthetic repository.
        """
        (root / "tools").mkdir()
        (root / "docs").mkdir()
        scanner = Path(__file__).resolve().parents[1] / "tools" / "release_boundary_scan.py"
        shutil.copyfile(scanner, root / "tools" / scanner.name)
        (root / "docs" / "safe.md").write_text("Nothing sensitive here.\n", encoding="utf-8")
        # The concatenation keeps the literal pattern out of this test file's
        # tracked text.
        (root / "NOTES.md").write_text(
            "Address: " + "http" + "s://example.invalid\n", encoding="utf-8"
        )
        _init_git_repository(root)
        subprocess.run(
            ["git", "-C", str(root), "add", "-A"],
            check=True,
            capture_output=True,
        )
        return root

    def _scan(
        self, root: Path, working_directory: Path, extra_arguments: list[str] | None = None
    ) -> subprocess.CompletedProcess:
        """Run the scanner from a chosen directory.

        Args:
            root: Root of the synthetic working tree.
            working_directory: Directory the scanner is started from.
            extra_arguments: Additional command-line arguments for the scanner.

        Returns:
            The completed process, with its captured output.
        """
        return subprocess.run(
            [sys.executable, str(root / "tools" / "release_boundary_scan.py"), *(extra_arguments or [])],
            cwd=str(working_directory),
            capture_output=True,
            text=True,
            check=False,
        )

    def test_scan_from_subdirectory_reports_root_level_violation(self) -> None:
        """A scan started below the root still reports a violation at the root."""
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = self._build_repository(Path(temporary_directory))
            completed = self._scan(root, root / "docs")
            self.assertEqual(completed.returncode, 1)
            self.assertIn("NOTES.md", completed.stdout)

    def test_scan_with_explicit_subdirectory_root_reports_root_level_violation(self) -> None:
        """An explicitly named subdirectory still resolves to the whole tree.

        The root option names a directory to search from, not the subtree to
        scan, so naming a subdirectory cannot narrow the scan.
        """
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = self._build_repository(Path(temporary_directory))
            completed = self._scan(
                root,
                root,
                extra_arguments=["--root", str(root / "docs")],
            )
            self.assertEqual(completed.returncode, 1)
            self.assertIn("NOTES.md", completed.stdout)

    def test_scan_output_is_identical_from_any_directory(self) -> None:
        """The reported violations do not depend on the directory the scan starts in."""
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = self._build_repository(Path(temporary_directory))
            from_root = self._scan(root, root)
            from_subdirectory = self._scan(root, root / "docs")
            self.assertEqual(from_root.returncode, from_subdirectory.returncode)
            self.assertEqual(from_root.stdout, from_subdirectory.stdout)


if __name__ == "__main__":
    unittest.main()
