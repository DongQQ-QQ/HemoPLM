"""Regenerate MANIFEST.sha256 after an intentional release change."""

import hashlib
from pathlib import Path


def digest(path: Path) -> str:
    result = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(8 * 1024 * 1024), b""):
            result.update(chunk)
    return result.hexdigest()


root = Path(__file__).resolve().parents[1]
excluded_parts = {".git", "__pycache__", ".pytest_cache", "runs", "outputs"}
files = sorted(
    path
    for path in root.rglob("*")
    if path.is_file()
    and path.name != "MANIFEST.sha256"
    and not excluded_parts.intersection(path.relative_to(root).parts)
)
lines = [f"{digest(path)}  {path.relative_to(root).as_posix()}" for path in files]
(root / "MANIFEST.sha256").write_text("\n".join(lines) + "\n", encoding="utf-8")
print(f"Recorded {len(lines)} files")

