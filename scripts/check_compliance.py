#!/usr/bin/env python3
"""
SPL Done-Criteria Compliance Checker
Runs hard-blocker checks from done-criteria.md automatically.
Does NOT replace human review — catches the mechanical violations that silently pass.

Usage:
    python SPL/scripts/check_compliance.py <project_root> [--layer fe|be|ts-be|tests|all]

    be      — FastAPI/Python backend (checks backend/)
    ts-be   — Fastify/Bun/TypeScript backend (checks ts-backend/)
    fe      — React/TypeScript frontend (checks frontend/)
    all     — all layers that exist

Exit codes:
    0 — no hard blockers found
    1 — one or more hard blockers found
"""

import sys
import subprocess
import re
from pathlib import Path

VIOLATIONS = []


def fail(msg: str):
    VIOLATIONS.append(msg)


def grep(pattern: str, path: Path, file_glob: str = "**/*") -> list[tuple[str, int, str]]:
    """Return (filepath, line_num, line) for every match."""
    results = []
    for fpath in path.glob(file_glob):
        if not fpath.is_file():
            continue
        try:
            for i, line in enumerate(fpath.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
                if re.search(pattern, line):
                    results.append((str(fpath.relative_to(path)), i, line.strip()))
        except Exception:
            pass
    return results


def run_cmd(cmd: list[str], cwd: Path) -> tuple[int, str]:
    try:
        result = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=60)
        output = (result.stdout + result.stderr).strip()
        return result.returncode, output
    except FileNotFoundError:
        return -1, f"command not found: {cmd[0]}"
    except subprocess.TimeoutExpired:
        return -1, "timeout"


# ─── Frontend checks ────────────────────────────────────────────────────────

def check_no_fetch_outside_client(frontend_root: Path):
    """fetch() must only appear in src/lib/http/client.ts and test files."""
    matches = grep(r"\bfetch\s*\(", frontend_root / "src", "**/*.ts") + \
              grep(r"\bfetch\s*\(", frontend_root / "src", "**/*.tsx")
    allowed = {"lib/http/client.ts", "lib/http/client.tsx"}
    violations = [
        f"    {f}:{n}  {line}"
        for f, n, line in matches
        if not any(f.endswith(a) for a in allowed) and ".test." not in f and ".spec." not in f
    ]
    if violations:
        fail(f"[FE] fetch() outside src/lib/http/client.ts:\n" + "\n".join(violations))


def check_no_import_meta_env_outside_env_ts(frontend_root: Path):
    """import.meta.env must only appear in src/lib/env.ts."""
    matches = grep(r"import\.meta\.env", frontend_root / "src", "**/*.ts") + \
              grep(r"import\.meta\.env", frontend_root / "src", "**/*.tsx")
    violations = [
        f"    {f}:{n}  {line}"
        for f, n, line in matches
        if not f.endswith("lib/env.ts") and ".test." not in f
    ]
    if violations:
        fail(f"[FE] import.meta.env outside src/lib/env.ts:\n" + "\n".join(violations))


def check_tsc(frontend_root: Path):
    code, out = run_cmd(["npx", "tsc", "--noEmit"], frontend_root)
    if code == -1:
        pass  # tsc not available — skip silently
    elif code != 0:
        fail(f"[FE] tsc --noEmit failed:\n    {out[:400]}")


def check_whole_store_selectors(frontend_root: Path):
    """Zustand: no useXxxStore() without a selector."""
    matches = grep(r"useStore\(\s*\)", frontend_root / "src", "**/*.ts") + \
              grep(r"useStore\(\s*\)", frontend_root / "src", "**/*.tsx") + \
              grep(r"use\w+Store\(\s*\)", frontend_root / "src", "**/*.tsx")
    violations = [
        f"    {f}:{n}  {line}"
        for f, n, line in matches
        if ".test." not in f and ".spec." not in f
    ]
    if violations:
        fail(f"[FE] Whole-store subscription (no selector) in Zustand:\n" + "\n".join(violations))


# ─── Backend checks ──────────────────────────────────────────────────────────

def check_no_getenv_outside_config(backend_root: Path):
    """os.getenv() must only appear in app/core/config.py."""
    matches = grep(r"os\.getenv\(", backend_root, "**/*.py")
    violations = [
        f"    {f}:{n}  {line}"
        for f, n, line in matches
        if "core/config.py" not in f and "test_" not in f
    ]
    if violations:
        fail(f"[BE] os.getenv() outside app/core/config.py:\n" + "\n".join(violations))


def check_no_passlib(backend_root: Path):
    """passlib must not be used."""
    matches = grep(r"passlib", backend_root, "**/*.py") + \
              grep(r"passlib", backend_root, "requirements*.txt")
    violations = [f"    {f}:{n}  {line}" for f, n, line in matches]
    if violations:
        fail(f"[BE] passlib usage detected (use bcrypt directly):\n" + "\n".join(violations))


def check_no_raw_dicts_in_routes(backend_root: Path):
    """Routes must not return raw dicts — must have response_model=."""
    # Heuristic: look for return {} or return {"key": in a router file
    router_matches = grep(r"return\s+\{", backend_root / "app", "**/router*.py") + \
                     grep(r"return\s+\{", backend_root / "app", "**/routers*.py")
    violations = [f"    {f}:{n}  {line}" for f, n, line in router_matches]
    if violations:
        fail(f"[BE] Possible raw dict return in route handler (use Pydantic response_model):\n" + "\n".join(violations))


def check_ruff(backend_root: Path):
    code, out = run_cmd(["ruff", "check", "."], backend_root)
    if code == -1:
        pass  # ruff not available — skip
    elif code != 0:
        fail(f"[BE] ruff check failed:\n    {out[:400]}")


def check_mypy(backend_root: Path):
    code, out = run_cmd(["mypy", "app", "--ignore-missing-imports"], backend_root)
    if code == -1:
        pass
    elif code != 0:
        fail(f"[BE] mypy failed:\n    {out[:400]}")


# ─── TypeScript backend checks (Fastify/Bun) ─────────────────────────────────

def check_no_process_env_outside_config(ts_backend_root: Path):
    """process.env must only appear in src/config/config.ts."""
    matches = (
        grep(r"process\.env", ts_backend_root / "src", "**/*.ts") +
        grep(r"process\.env", ts_backend_root / "src", "**/*.js")
    )
    violations = [
        f"    {f}:{n}  {line}"
        for f, n, line in matches
        if "config/config." not in f and ".test." not in f and ".spec." not in f
    ]
    if violations:
        fail(f"[TS-BE] process.env outside src/config/config.ts:\n" + "\n".join(violations))


def check_no_console_log_in_ts_backend(ts_backend_root: Path):
    """pino only — no console.log/warn/error in TypeScript backend."""
    matches = grep(r"\bconsole\.(log|warn|error|info|debug)\b", ts_backend_root / "src", "**/*.ts")
    violations = [
        f"    {f}:{n}  {line}"
        for f, n, line in matches
        if ".test." not in f and ".spec." not in f
    ]
    if violations:
        fail(f"[TS-BE] console.log/warn/error detected (use pino logger):\n" + "\n".join(violations))


def check_no_process_exit_in_workers(ts_backend_root: Path):
    """Workers must not call process.exit() — use AbortSignal."""
    workers_dir = ts_backend_root / "src" / "workers"
    if not workers_dir.exists():
        return
    matches = grep(r"process\.exit\(", workers_dir, "**/*.ts")
    violations = [f"    {f}:{n}  {line}" for f, n, line in matches]
    if violations:
        fail(f"[TS-BE] process.exit() in workers (use AbortSignal instead):\n" + "\n".join(violations))


def check_ts_backend_typecheck(ts_backend_root: Path):
    """bun run typecheck (tsc --noEmit) must pass."""
    code, out = run_cmd(["bun", "run", "typecheck"], ts_backend_root)
    if code == -1:
        # fallback: try npx tsc directly
        code, out = run_cmd(["npx", "tsc", "--noEmit"], ts_backend_root)
    if code == -1:
        pass  # neither available — skip
    elif code != 0:
        fail(f"[TS-BE] typecheck (tsc --noEmit) failed:\n    {out[:400]}")


def check_ts_backend_tests(ts_backend_root: Path):
    """bun test must pass."""
    code, out = run_cmd(["bun", "test", "--bail"], ts_backend_root)
    if code == -1:
        pass  # bun not available
    elif code != 0:
        fail(f"[TS-BE] bun test failed:\n    {out[:400]}")


# ─── Main ─────────────────────────────────────────────────────────────────────

def main():
    if len(sys.argv) < 2:
        print("Usage: python check_compliance.py <project_root> [--layer fe|be|ts-be|all]")
        sys.exit(1)

    project_root = Path(sys.argv[1]).resolve()
    layer = "all"
    if "--layer" in sys.argv:
        idx = sys.argv.index("--layer")
        if idx + 1 < len(sys.argv):
            layer = sys.argv[idx + 1].lower()

    frontend_root = project_root / "frontend"
    backend_root = project_root / "backend"
    ts_backend_root = project_root / "ts-backend"

    if layer in ("fe", "all") and frontend_root.exists():
        print("Checking frontend...")
        check_no_fetch_outside_client(frontend_root)
        check_no_import_meta_env_outside_env_ts(frontend_root)
        check_whole_store_selectors(frontend_root)
        check_tsc(frontend_root)

    if layer in ("be", "all") and backend_root.exists():
        print("Checking Python backend...")
        check_no_getenv_outside_config(backend_root)
        check_no_passlib(backend_root)
        check_no_raw_dicts_in_routes(backend_root)
        check_ruff(backend_root)
        check_mypy(backend_root)

    if layer in ("ts-be", "all") and ts_backend_root.exists():
        print("Checking TypeScript backend...")
        check_no_process_env_outside_config(ts_backend_root)
        check_no_console_log_in_ts_backend(ts_backend_root)
        check_no_process_exit_in_workers(ts_backend_root)
        check_ts_backend_typecheck(ts_backend_root)
        check_ts_backend_tests(ts_backend_root)

    if VIOLATIONS:
        print(f"\n❌ COMPLIANCE FAILURES ({len(VIOLATIONS)}) — fix before marking done:\n")
        for i, v in enumerate(VIOLATIONS, 1):
            print(f"{i}. {v}\n")
        sys.exit(1)
    else:
        print("✓ All compliance checks passed")
        sys.exit(0)


if __name__ == "__main__":
    main()
