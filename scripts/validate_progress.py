#!/usr/bin/env python3
"""
SPL Progress Validator
Run after every milestone to catch stale/broken progress.md before the next agent reads it.

Usage:
    python SPL/scripts/validate_progress.py <project_root>

Exit codes:
    0 — all checks passed
    1 — validation errors found (blocks proceeding)
"""

import sys
import re
from pathlib import Path

# ── Exact section names from the actual progress templates ──────────────────

ROOT_REQUIRED_SECTIONS = [
    "Current State",
    "API Contracts",
    "Decision Log",
    "Module Map",
    "Env Registry",
    "Pattern Index",
    "Development Log",
]

BACKEND_REQUIRED_SECTIONS = [
    "Backend Current State",
    "Resume Point",
    "File Map",
    "Backend Pattern Index",
    "Backend Dev Log",
]

FRONTEND_REQUIRED_SECTIONS = [
    "Frontend Current State",
    "Resume Point",
    "File Map",
    "Frontend Pattern Index",
    "Frontend Dev Log",
]

TESTS_REQUIRED_SECTIONS = [
    "Tests Current State",
    "Resume Point",
    "Test File Map",
    "Coverage Snapshot",
    "Test Pattern Index",
    "Tests Dev Log",
]

LAYER_SECTIONS = {
    "backend": BACKEND_REQUIRED_SECTIONS,
    "frontend": FRONTEND_REQUIRED_SECTIONS,
    "tests": TESTS_REQUIRED_SECTIONS,
}

# File Map sections differ per layer — the validator searches for any of these
FILE_MAP_SECTION_NAMES = {"File Map", "Test File Map"}

# Matches lines in the code-block file map format:
#   router.py       — POST /api/v1/auth/login, /register, /refresh
#   auth/router.py  — POST /api/v1/auth/login
# Also matches table-style:  | `path/file.py` | what it does |
FILE_IN_MAP_PATTERNS = [
    re.compile(r"^\s+(\S+\.[a-zA-Z0-9]+)\s+[—–-]"),       # indented: file.ext  — description
    re.compile(r"^\s*`([^`]+\.[a-zA-Z0-9]+)`"),             # `path/file.ext`
    re.compile(r"^\s*[-*]\s+`?([^\s`]+\.[a-zA-Z0-9]+)`?"), # - path/file.ext or * path
]

# Matches "Last updated: YYYY-MM-DD" in the current state block
LAST_UPDATED_PATTERN = re.compile(r"\*\*Last updated:\*\*\s*(\d{4}-\d{2}-\d{2})", re.IGNORECASE)


def find_section_body(content: str, section_name: str) -> str | None:
    """Return the text body of a section, or None if section not found."""
    pattern = rf"##\s+{re.escape(section_name)}\s*\n(.*?)(?=\n##\s|\Z)"
    match = re.search(pattern, content, re.DOTALL)
    return match.group(1) if match else None


def check_sections(content: str, required: list[str], filepath: str) -> list[str]:
    errors = []
    for section in required:
        body = find_section_body(content, section)
        if body is None:
            errors.append(f"  MISSING SECTION: '## {section}' not found in {filepath}")
        else:
            stripped = body.strip()
            # Non-empty check: must have real content beyond template placeholders
            placeholder_only = not stripped or stripped in (
                "<!-- empty -->", "N/A", "None", "none", "-", "—",
                "<!-- Add next entry above this line. Move oldest to progress-archive.md when > 3 entries. -->",
            )
            # Allow sections that only have the comment line (dev log that's never been written)
            if placeholder_only:
                errors.append(f"  EMPTY SECTION: '## {section}' has no content in {filepath}")
    return errors


def extract_file_map_paths(content: str) -> list[str]:
    """Extract all file paths mentioned in any File Map section."""
    paths = []
    for map_name in FILE_MAP_SECTION_NAMES:
        body = find_section_body(content, map_name)
        if not body:
            continue
        for line in body.splitlines():
            for pattern in FILE_IN_MAP_PATTERNS:
                m = pattern.match(line)
                if m:
                    candidate = m.group(1).strip().strip("`")
                    # Skip obvious non-paths and template placeholders
                    if (
                        "." in candidate
                        and not candidate.startswith("[")
                        and not candidate.startswith("(")
                        and len(candidate) > 3
                    ):
                        paths.append(candidate)
                    break
    return paths


def check_file_map_disk_sync(content: str, project_root: Path, filepath: str) -> list[str]:
    """Every path in File Map must exist on disk."""
    errors = []
    paths = extract_file_map_paths(content)
    for rel_path in paths:
        abs_path = project_root / rel_path
        if not abs_path.exists():
            errors.append(
                f"  FILE MAP DRIFT: '{rel_path}' listed in File Map but not found on disk "
                f"(checked: {abs_path})"
            )
    return errors


def check_last_updated_present(content: str, filepath: str) -> list[str]:
    """Warn if 'Last updated:' date is missing — indicates section was never written."""
    if "**Last updated:**" not in content and "Last updated:" not in content:
        return [f"  STALE MARKER: 'Last updated:' date not found in {filepath}"]
    if "YYYY-MM-DD" in content:
        return [f"  STALE MARKER: 'Last updated:' still set to placeholder YYYY-MM-DD in {filepath}"]
    return []


def check_resume_point_not_stale(content: str, filepath: str) -> list[str]:
    """Warn if Resume Point still shows template placeholder text."""
    body = find_section_body(content, "Resume Point")
    if body and "Task [N]" in body:
        return [f"  STALE RESUME POINT: still contains template placeholder 'Task [N]' in {filepath}"]
    return []


def validate_progress_file(
    filepath: Path,
    project_root: Path,
    required_sections: list[str],
    is_root: bool,
) -> list[str]:
    if not filepath.exists():
        return [f"  MISSING FILE: {filepath} does not exist"]

    content = filepath.read_text(encoding="utf-8")
    errors = []

    errors += check_sections(content, required_sections, str(filepath.relative_to(project_root)))
    errors += check_file_map_disk_sync(content, project_root, str(filepath.relative_to(project_root)))
    errors += check_last_updated_present(content, str(filepath.relative_to(project_root)))
    if not is_root:
        errors += check_resume_point_not_stale(content, str(filepath.relative_to(project_root)))

    return errors


def main():
    if len(sys.argv) < 2:
        print("Usage: python validate_progress.py <project_root>")
        sys.exit(1)

    project_root = Path(sys.argv[1]).resolve()
    if not project_root.exists():
        print(f"ERROR: project root does not exist: {project_root}")
        sys.exit(1)

    all_errors = []
    checked = []

    # Root progress.md (required)
    root_progress = project_root / "progress.md"
    errs = validate_progress_file(root_progress, project_root, ROOT_REQUIRED_SECTIONS, is_root=True)
    label = str(root_progress.relative_to(project_root))
    if errs:
        all_errors.append(f"\n[ROOT] {label}")
        all_errors.extend(errs)
    checked.append(label)

    # Layer progress files (only validate if they exist)
    for layer, sections in LAYER_SECTIONS.items():
        layer_progress = project_root / layer / "progress.md"
        if layer_progress.exists():
            errs = validate_progress_file(layer_progress, project_root, sections, is_root=False)
            label = str(layer_progress.relative_to(project_root))
            if errs:
                all_errors.append(f"\n[{layer.upper()}] {label}")
                all_errors.extend(errs)
            checked.append(label)

    print(f"Validated: {', '.join(checked)}")

    if all_errors:
        print(f"\n❌ VALIDATION FAILED — {sum(1 for e in all_errors if e.startswith('  '))} issue(s) found:\n")
        for e in all_errors:
            print(e)
        sys.exit(1)
    else:
        print("✓ All progress files valid")
        sys.exit(0)


if __name__ == "__main__":
    main()
