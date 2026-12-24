#!/usr/bin/env python3
"""Validate every apps/<id>/ folder and every themes/<id>/ folder."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_index


def main():
    entries, errors = build_index.load_apps()
    themes, theme_errors = build_index.load_themes()
    errors = errors + theme_errors
    if errors:
        print("Invalid sabyOS Community apps or themes:")
        for error in errors:
            print(" - " + error)
        return 1
    print("All app and theme folders are valid: %d app(s), %d theme(s)." % (len(entries), len(themes)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
