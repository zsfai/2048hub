"""Shared helpers for deploy dedupe / locale prune."""
from __future__ import annotations

import hashlib
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
from hub_lang import FOLDER_LOCALES

LOCALES = FOLDER_LOCALES
REPORTS = ROOT / "reports"

ASSET_SUFFIXES = {
    ".png",
    ".jpg",
    ".jpeg",
    ".gif",
    ".webp",
    ".svg",
    ".ico",
    ".mp3",
    ".wav",
    ".webm",
    ".mp4",
    ".woff",
    ".woff2",
    ".eot",
    ".ttf",
    ".wasm",
}
ASSET_DIR_PREFIXES = (
    "images/",
    "media/",
    "img/",
    "assets/",
    "meta/",
    "icons/",
    "sound/",
    "sounds/",
    "audio/",
    "style/fonts/",
    "2048_files/fonts/",
    "style/img/",
    "style/png/",
)


def load_pack():
    spec = importlib.util.spec_from_file_location(
        "pack_deploy", ROOT / "scripts" / "pack-deploy.py"
    )
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


def file_hash(path: Path, chunk: int = 1024 * 1024) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            block = f.read(chunk)
            if not block:
                break
            h.update(block)
    return h.hexdigest()


def is_asset_relpath(rel_posix: str) -> bool:
    rel_posix = rel_posix.replace("\\", "/")
    if any(rel_posix.startswith(p) for p in ASSET_DIR_PREFIXES):
        return True
    return Path(rel_posix).suffix.lower() in ASSET_SUFFIXES


def game_slugs() -> list[str]:
    skip = set(LOCALES) | {"guides", "fonts", "scripts", "shared", ".git", ".cursor"}
    slugs = []
    for p in sorted(ROOT.iterdir()):
        if not p.is_dir() or p.name in skip or p.name.startswith("."):
            continue
        if (p / "index.html").is_file():
            slugs.append(p.name)
    return slugs


def root_game_path(slug: str) -> Path:
    return ROOT / slug


def locale_game_path(locale: str, slug: str) -> Path:
    return ROOT / locale / slug