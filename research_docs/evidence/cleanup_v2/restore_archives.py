"""Verify or reconstruct a retired archive's payloads without overwriting files."""

import argparse
import hashlib
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def verify_or_restore(key, destination):
    registry = json.loads((HERE / "archive_registry.json").read_text())
    entry = registry[key]
    with ZipFile(ROOT / entry["base"]) as base, ZipFile(HERE / entry["delta"]) as delta:
        for item in entry["payloads"]:
            source = base if item["source"] == "base" else delta
            content = source.read(item["path"])
            if len(content) != item["size"] or hashlib.sha256(content).hexdigest() != item["sha256"]:
                raise ValueError(f"Payload verification failed: {item['path']}")
        if destination is not None:
            with ZipFile(destination, "x", compression=ZIP_DEFLATED) as target:
                for item in entry["payloads"]:
                    source = base if item["source"] == "base" else delta
                    target.writestr(item["path"], source.read(item["path"]))
    print(f"{key}: {len(entry['payloads']):,} payloads verified")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("key", help="Archive name, or 'all' for verification")
    parser.add_argument("--out", type=Path, help="New ZIP path for payload reconstruction")
    args = parser.parse_args()
    if args.key == "all":
        if args.out:
            parser.error("Provide a single archive name when reconstructing a ZIP.")
        for key in json.loads((HERE / "archive_registry.json").read_text()):
            verify_or_restore(key, None)
    else:
        verify_or_restore(args.key, args.out)


if __name__ == "__main__":
    main()
