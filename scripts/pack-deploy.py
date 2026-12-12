#!/usr/bin/env python3
"""Build a production zip with only site-essential files for 2048hub."""
from __future__ import annotations

import fnmatch
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUT = ROOT.parent / "2048hub-deploy.zip"

# Top-level / any-depth directory names to skip entirely
SKIP_DIRS = {
    ".git",
    ".cursor",
    "node_modules",
    "scripts",
    "__pycache__",
    ".vscode",
    ".idea",
}

# Exact relative path prefixes (posix) to skip
SKIP_PREFIXES = (
    "astro-math/assets/readme/",
    "ja/astro-math/assets/readme/",
    "es/astro-math/assets/readme/",
    "fr/astro-math/assets/readme/",
    "it/astro-math/assets/readme/",
)

# Basename patterns to exclude anywhere
SKIP_NAMES = {
    ".gitignore",
    ".gitattributes",
    ".npmrc",
    ".editorconfig",
    "package.json",
    "package-lock.json",
    "yarn.lock",
    "pnpm-lock.yaml",
    "gruntfile.js",
    "Gruntfile.js",
    "gulpfile.js",
    "webpack.config.js",
    "tsconfig.json",
    "README.md",
    "README.txt",
    "LICENSE",
    "LICENSE.txt",
    "LICENSE.md",
    ".ssh-deploy.json",
    ".ssh-deploy.json.example",
}

SKIP_GLOBS = (
    "*.pyc",
    "*.pyo",
    "*.map",
    "*.md",
    "*.example",
)


def should_skip(rel: Path) -> bool:
    parts = rel.parts
    if any(p in SKIP_DIRS for p in parts):
        return True
    posix = rel.as_posix()
    if any(posix.startswith(pref) for pref in SKIP_PREFIXES):
        return True
    name = rel.name
    if name in SKIP_NAMES:
        return True
    # keep game manifests; only skip root-level noise already covered
    lower = name.lower()
    if lower in {"gruntfile.js", "gulpfile.js"}:
        return True
    for pat in SKIP_GLOBS:
        if fnmatch.fnmatch(name, pat):
            return True
    return False


def iter_files():
    for path in ROOT.rglob("*"):
        if not path.is_file():
            continue
        rel = path.relative_to(ROOT)
        if should_skip(rel):
            continue
        yield path, rel


def pack(out: Path) -> tuple[int, int]:
    if out.exists():
        out.unlink()
    count = 0
    with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for path, rel in sorted(iter_files(), key=lambda x: x[1].as_posix()):
            zf.write(path, rel.as_posix())
            count += 1
    return count, out.stat().st_size


def main() -> None:
    import sys

    out = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_OUT
    n, size = pack(out)
    mb = size / (1024 * 1024)
    print(f"Wrote {out}")
    print(f"Files: {n}")
    print(f"Size: {mb:.2f} MB")


if __name__ == "__main__":
    main()
