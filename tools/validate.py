#!/usr/bin/env python3
"""Validate every apps/<id>/ folder, its app.json and README.md."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_index


def main():
    entries, errors = build_index.load_apps()
    if errors:
        print("Invalid sabyOS Community apps:")
        for error in errors:
            print(" - " + error)
        return 1
    print("All app folders are valid: %d app(s)." % len(entries))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
