"""Manage and verify SHA-256 hashes in data/manifest.json using relative paths.

Usage (from repository root):
    .venv/bin/python scripts/snapshot_manifest.py --verify
    .venv/bin/python scripts/snapshot_manifest.py --update
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import date
from pathlib import Path

MANIFEST_PATH = Path("data/manifest.json")


def sha256_file(path: Path) -> str:
    """Return the hex SHA-256 digest of a file."""
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def verify_manifest() -> int:
    """Verify all required snapshots in data/manifest.json match on-disk SHA-256."""
    if not MANIFEST_PATH.exists():
        print(f"錯誤：找不到 {MANIFEST_PATH.as_posix()}，請於專案根目錄執行。", file=sys.stderr)
        return 1

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    failures = 0

    for entry in manifest.get("snapshots", []):
        rel_path = Path(entry["path"])
        optional = bool(entry.get("optional", False))
        if not rel_path.exists():
            if optional:
                print(f"[SKIP] {rel_path.as_posix()} (optional / not generated yet)")
                continue
            print(f"[MISS] {rel_path.as_posix()} 不存在")
            failures += 1
            continue

        actual_hash = sha256_file(rel_path)
        actual_bytes = rel_path.stat().st_size
        expected_hash = entry.get("sha256")
        if actual_hash != expected_hash:
            print(
                f"[FAIL] {rel_path.as_posix()} 雜湊不一致\n"
                f"       expected: {expected_hash}\n"
                f"       actual  : {actual_hash}"
            )
            failures += 1
        else:
            print(
                f"[OK]   {rel_path.as_posix()} | version={entry['version']} | "
                f"date={entry['acquired_date']} | bytes={actual_bytes} | sha256={actual_hash[:12]}..."
            )

    return 1 if failures else 0


def update_manifest() -> int:
    """Recompute SHA-256 and byte sizes for existing snapshots in data/manifest.json."""
    if not MANIFEST_PATH.exists():
        print(f"錯誤：找不到 {MANIFEST_PATH.as_posix()}。", file=sys.stderr)
        return 1

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    today = date.today().isoformat()
    manifest["updated_at"] = today

    for entry in manifest.get("snapshots", []):
        rel_path = Path(entry["path"])
        if not rel_path.exists():
            print(f"[SKIP] {rel_path.as_posix()} 不存在，保留原紀錄")
            continue
        entry["sha256"] = sha256_file(rel_path)
        entry["bytes"] = rel_path.stat().st_size
        entry["hash_verified_date"] = today
        print(f"[UPDATE] {rel_path.as_posix()} -> sha256={entry['sha256'][:12]}... ({entry['bytes']} bytes)")

    MANIFEST_PATH.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify or update data/manifest.json SHA-256 snapshots.")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--verify", action="store_true", help="Verify tracked snapshot hashes.")
    group.add_argument("--update", action="store_true", help="Recompute hashes for existing snapshot files.")
    args = parser.parse_args()
    return verify_manifest() if args.verify else update_manifest()


if __name__ == "__main__":
    raise SystemExit(main())
