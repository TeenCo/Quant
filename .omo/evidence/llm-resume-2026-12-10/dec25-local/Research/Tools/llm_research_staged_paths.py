"""Read-only comparison of the Git index with an explicit staged-path allowlist."""

from __future__ import annotations

import subprocess
from pathlib import Path

from llm_research_record_format import Diagnostic, safe_relative

PROTECTED_PARTS = {".obsidian", ".omo", ".venv", "_generated", "lse_catalog_snapshot", "lse_daily_series", "lse_reference_exports"}
PRIVATE_PARTS = {".env", "credentials", "secrets"}
PRIVATE_FILES = {"id_rsa", "id_dsa", "id_ecdsa", "id_ed25519", "id_ecdsa_sk", "id_ed25519_sk"}
RAW_SUFFIXES = {".jsonl", ".sqlite", ".sqlite3", ".parquet", ".db", ".db-wal", ".db-shm", ".pem", ".key", ".p12", ".ppk"}


def _paths(raw: bytes, origin: str) -> tuple[tuple[str, ...], list[Diagnostic]]:
    if raw and not raw.endswith(b"\0"):
        return (), [Diagnostic(origin, "", "path", "NUL-delimited path list must end with NUL")]
    try:
        paths = tuple(piece.decode("utf-8") for piece in raw.split(b"\0")[:-1]) if raw else ()
    except UnicodeDecodeError:
        return (), [Diagnostic(origin, "", "path", "path list must contain UTF-8 paths")]
    diagnostics = []
    if len(paths) != len(set(paths)):
        diagnostics.append(Diagnostic(origin, "", "path", "duplicate path in NUL-delimited list"))
    for path in paths:
        parts = tuple(part.casefold() for part in path.split("/"))
        protected = (
            not safe_relative(path)
            or not path.startswith("Research/")
            or any(part in PROTECTED_PARTS | PRIVATE_PARTS or part.startswith(".env.") for part in parts)
            or parts[-1] in PRIVATE_FILES
            or any(suffix.casefold() in RAW_SUFFIXES for suffix in Path(path).suffixes)
            or any("credential" in part or "secret" in part for part in parts)
        )
        if protected:
            diagnostics.append(Diagnostic(path, "", "path", "unsafe or protected staged path"))
    return paths, diagnostics


def check_staged_allowlist(root: Path, allowlist: Path) -> tuple[tuple[str, ...], tuple[str, ...], tuple[Diagnostic, ...]]:
    """Compare exact paths without modifying the repository or its index."""
    if root.name != "Research" or not root.is_dir():
        return (), (), (Diagnostic(str(root), "", "root", "staged-path root must be an existing Research directory"),)
    try:
        allowed, diagnostics = _paths(allowlist.read_bytes(), str(allowlist))
    except OSError as error:
        return (), (), (Diagnostic(str(allowlist), "", "path", f"cannot read staged-path allowlist: {error}"),)
    repo = root.resolve().parent
    result = subprocess.run(
        ["git", "-C", str(repo), "diff", "--cached", "--name-only", "-z"],
        capture_output=True, check=False,
    )
    if result.returncode:
        diagnostics.append(Diagnostic(str(repo), "", "git", f"cannot read staged Git paths: {result.stderr.decode('utf-8', errors='replace').strip()}"))
        return (), allowed, tuple(diagnostics)
    staged, staged_issues = _paths(result.stdout, "Git index")
    diagnostics.extend(staged_issues)
    for path in sorted(set(allowed) - set(staged)):
        diagnostics.append(Diagnostic(path, "", "path", "allowlisted path is not staged"))
    for path in sorted(set(staged) - set(allowed)):
        diagnostics.append(Diagnostic(path, "", "path", "staged path is not on the allowlist"))
    return staged, allowed, tuple(diagnostics)
