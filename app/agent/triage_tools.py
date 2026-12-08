"""Read-only repo tools for the triage agent, pure Python (no grep/subprocess).

The repo is bundled inside the deployment package at app/agent/sample_repo, so
the same code works under `agentcore dev` and on the deployed Runtime.
"""

import fnmatch
import re
from pathlib import Path

from strands import tool

REPO_ROOT = (Path(__file__).parent / "sample_repo").resolve()
MAX_OUTPUT_CHARS = 6000
MAX_MATCHES = 100


def _safe_path(rel: str) -> Path:
    """Resolve a path and refuse anything outside REPO_ROOT."""
    p = (REPO_ROOT / rel).resolve()
    if p != REPO_ROOT and REPO_ROOT not in p.parents:
        raise ValueError(f"Path escapes repo root: {rel}")
    return p


def _repo_files():
    return sorted(
        p for p in REPO_ROOT.rglob("*")
        if p.is_file() and ".git" not in p.parts and "__pycache__" not in p.parts
    )


@tool
def search_repo(pattern: str, glob: str = "*.py") -> str:
    """
    Search the repository for a regular expression.

    Args:
        pattern (str): Regular expression to search for.
        glob (str): File name glob to restrict the search, for example "*.py".

    Returns:
        str: Matching lines as "path:line:text", truncated if long.
    """
    try:
        rx = re.compile(pattern)
    except re.error as exc:
        return f"invalid regex: {exc}"
    hits = []
    for path in _repo_files():
        if not fnmatch.fnmatch(path.name, glob):
            continue
        try:
            lines = path.read_text().splitlines()
        except UnicodeDecodeError:
            continue
        for i, line in enumerate(lines, start=1):
            if rx.search(line):
                hits.append(f"{path.relative_to(REPO_ROOT)}:{i}:{line}")
                if len(hits) >= MAX_MATCHES:
                    break
        if len(hits) >= MAX_MATCHES:
            break
    return ("\n".join(hits) or "(no matches)")[:MAX_OUTPUT_CHARS]


@tool
def read_file(path: str, start_line: int = 1, end_line: int = 200) -> str:
    """
    Read part of a file from the repository.

    Args:
        path (str): File path relative to the repository root.
        start_line (int): First line to return (1-based).
        end_line (int): Last line to return (inclusive).

    Returns:
        str: The requested lines, each prefixed with its line number.
    """
    lines = _safe_path(path).read_text().splitlines()
    first = max(start_line, 1)
    chunk = lines[first - 1 : end_line]
    numbered = [f"{i}: {text}" for i, text in enumerate(chunk, start=first)]
    return "\n".join(numbered)[:MAX_OUTPUT_CHARS]


@tool
def list_files(subdir: str = ".") -> str:
    """
    List files under a directory in the repository.

    Args:
        subdir (str): Directory relative to the repository root.

    Returns:
        str: Newline-separated relative file paths (max 200).
    """
    base = _safe_path(subdir)
    files = [str(p.relative_to(REPO_ROOT)) for p in _repo_files() if base == p or base in p.parents]
    return "\n".join(files[:200])


TRIAGE_TOOLS = [search_repo, read_file, list_files]
