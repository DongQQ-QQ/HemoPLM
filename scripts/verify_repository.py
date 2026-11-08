"""Verify all files recorded in MANIFEST.sha256 without modifying the repository."""

import hashlib
from pathlib import Path


def digest(path: Path) -> str:
    result = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(8 * 1024 * 1024), b""):
            result.update(chunk)
    return result.hexdigest()


root = Path(__file__).resolve().parents[1]
manifest = root / "MANIFEST.sha256"
failures = []
recorded = set()
for line in manifest.read_text(encoding="utf-8").splitlines():
    if not line.strip():
        continue
    expected, relative = line.split("  ", 1)
    if relative in recorded:
        failures.append((relative, "UNIQUE MANIFEST ENTRY", "DUPLICATE ENTRY"))
        continue
    recorded.add(relative)
    path = root / relative
    observed = digest(path) if path.is_file() else "MISSING"
    if observed != expected:
        failures.append((relative, expected, observed))

excluded_parts = {".git", "__pycache__", ".pytest_cache", "runs", "outputs"}
released = {
    path.relative_to(root).as_posix()
    for path in root.rglob("*")
    if path.is_file()
    and path.name != "MANIFEST.sha256"
    and not excluded_parts.intersection(path.relative_to(root).parts)
}
for relative in sorted(released - recorded):
    failures.append((relative, "RECORDED IN MANIFEST", "UNRECORDED FILE"))
for relative in sorted(recorded - released):
    if not any(item[0] == relative for item in failures):
        failures.append((relative, "RELEASED FILE", "NOT IN RELEASE TREE"))

if failures:
    for relative, expected, observed in failures:
        print(f"FAIL {relative}: expected {expected}, observed {observed}")
    raise SystemExit(1)
print(f"Verified hashes and manifest coverage for {len(recorded)} files")
