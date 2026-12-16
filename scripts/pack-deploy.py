#!/usr/bin/env python3
"""Build a production zip with only site-essential files for 2048hub.

Fixed production entry point:

  python scripts/pack-release.py
  pack.bat

That entry always passes --full --fast and writes 2048hub-deploy.zip
in the repo root. Do not switch the default pack to slim.
"""
from __future__ import annotations

import fnmatch
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUT = ROOT / "2048hub-deploy.zip"

# Top-level / any-depth directory names to skip entirely.
# Do NOT put "scripts" here — Construct games ship runtime under */scripts/
# (main.js, c3runtime.js, …). Only the repo tooling folder is skipped below.
SKIP_DIRS = {
    ".git",
    ".cursor",
    "node_modules",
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

# Never bundle previous deploy archives (zip-in-zip balloons to tens of GB).
SKIP_DEPLOY_ZIP_NAMES = frozenset({"2048hub-deploy.zip"})

# Folder locales: keep hub HTML + per-locale game index.html only (assets at site root).
FOLDER_LOCALES = frozenset({"ja", "es", "fr", "it", "pt", "de", "tr", "ko"})
LOCALE_SECTIONS = frozenset({"guides", "parity"})


def should_skip(rel: Path) -> bool:
    parts = rel.parts
    # Repo packaging / i18n tooling only (never Construct game */scripts/)
    if parts and parts[0] == "scripts":
        return True
    if any(p in SKIP_DIRS for p in parts):
        return True
    posix = rel.as_posix()
    if any(posix.startswith(pref) for pref in SKIP_PREFIXES):
        return True
    name = rel.name
    if name in SKIP_NAMES:
        return True
    if name in SKIP_DEPLOY_ZIP_NAMES or name.startswith("2048hub-deploy") and name.endswith(
        ".zip"
    ):
        return True
    # keep game manifests; only skip root-level noise already covered
    lower = name.lower()
    if lower in {"gruntfile.js", "gulpfile.js"}:
        return True
    for pat in SKIP_GLOBS:
        if fnmatch.fnmatch(name, pat):
            return True
    return False


def slim_skip_locale_blob(rel: Path) -> bool:
    """Omit duplicate game assets under /{locale}/{slug}/ (typical ~90MB deploy)."""
    parts = rel.parts
    if not parts or parts[0] not in FOLDER_LOCALES:
        return False
    if parts[1] in LOCALE_SECTIONS:
        return False
    if len(parts) >= 3 and rel.name != "index.html":
        return True
    return False


def iter_files(*, slim: bool = False):
    for path in ROOT.rglob("*"):
        if not path.is_file():
            continue
        rel = path.relative_to(ROOT)
        if should_skip(rel):
            continue
        if slim and slim_skip_locale_blob(rel):
            continue
        yield path, rel


def pack(out: Path, *, fast: bool = False, slim: bool = False) -> tuple[int, int]:
    out = out.resolve()
    try:
        skip_out = out.relative_to(ROOT.resolve()).as_posix()
    except ValueError:
        skip_out = None
    if out.exists():
        out.unlink()
    count = 0
    if fast:
        comp = zipfile.ZIP_STORED
        kw: dict = {}
    else:
        comp = zipfile.ZIP_DEFLATED
        kw = {"compresslevel": 6}
    with zipfile.ZipFile(out, "w", compression=comp, **kw) as zf:
        for path, rel in sorted(iter_files(slim=slim), key=lambda x: x[1].as_posix()):
            if skip_out and rel.as_posix() == skip_out:
                continue
            zf.write(path, rel.as_posix())
            count += 1
    return count, out.stat().st_size


def duplicate_waste_bytes(min_size: int = 10240) -> int:
    import hashlib
    from collections import defaultdict

    def digest(path: Path) -> str:
        h = hashlib.sha256()
        with open(path, "rb") as f:
            while block := f.read(1024 * 1024):
                h.update(block)
        return h.hexdigest()

    by_hash: dict[str, list[Path]] = defaultdict(list)
    sizes: dict[str, int] = {}
    for path, rel in iter_files():
        st = path.stat()
        sizes[rel.as_posix()] = st.st_size
        if st.st_size < min_size:
            continue
        by_hash[digest(path)].append(rel)
    waste = 0
    for paths in by_hash.values():
        if len(paths) < 2:
            continue
        sz = sizes[paths[0].as_posix()]
        waste += sz * (len(paths) - 1)
    return waste


def main() -> None:
    import sys

    argv = sys.argv[1:]
    check_dup = False
    fast = True
    slim = False
    if "--full" in argv:
        argv = [a for a in argv if a != "--full"]
    if "--fast" in argv:
        argv = [a for a in argv if a != "--fast"]
    if "--slim" in argv:
        raise SystemExit(
            "Slim packs are disabled. Production zip is always full and uncompressed. "
            "Run: python scripts/pack-release.py"
        )
    if "--check-duplicates" in argv:
        check_dup = True
        argv = [a for a in argv if a != "--check-duplicates"]
    waste_mb_threshold = 5.0
    if "--dup-threshold-mb" in argv:
        i = argv.index("--dup-threshold-mb")
        waste_mb_threshold = float(argv[i + 1])
        del argv[i : i + 2]

    out = DEFAULT_OUT
    if argv:
        out = Path(argv[0])

    if check_dup:
        waste = duplicate_waste_bytes() / (1024 * 1024)
        print(f"Deploy duplicate waste (>=10KB groups): {waste:.2f} MB")
        if waste > waste_mb_threshold:
            raise SystemExit(
                f"Duplicate waste {waste:.2f} MB exceeds {waste_mb_threshold} MB threshold"
            )
        return

    n, size = pack(out, fast=fast, slim=slim)
    mb = size / (1024 * 1024)
    print(f"Wrote {out}")
    print(f"Mode: {'slim' if slim else 'full'}{' + fast (no compression)' if fast else ''}")
    print(f"Files: {n}")
    print(f"Size: {mb:.2f} MB")
    if slim:
        print(
            "Slim: locale game folders include index.html only; JS/CSS/images ship once at site root."
        )


if __name__ == "__main__":
    main()
