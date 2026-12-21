#!/usr/bin/env python3
"""Build or check index.json from apps/*/app.json folders."""
import argparse
import datetime
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
APPS = ROOT / "apps"
RAW_BASE = "https://raw.githubusercontent.com/sg829569/sabyos-community/main/apps"
ID_RE = re.compile(r"^[a-z0-9][a-z0-9._+-]{1,80}$")
PKG_RE = re.compile(r"^[a-z0-9][a-z0-9+.-]+$")
FLATPAK_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._+-]*$")
SHA_RE = re.compile(r"^[0-9a-f]{64}$")
ICON_RE = re.compile(r"^[A-Za-z0-9._+-]+$")
SHOT_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*\.(png|jpg|jpeg)$", re.I)
MAX_SHOTS = 4
CATEGORIES = {"Apps", "Games", "Creativity", "Developer", "System"}
FIELDS = ("id", "name", "description", "long_description", "kind", "ref", "sha256",
          "author", "category", "homepage", "license", "version", "size", "icon",
          "screenshots")


def validate_entry(app, folder_name=None):
    errors = []
    where = "apps/%s/app.json" % (folder_name or app.get("id", "?"))
    if not isinstance(app, dict):
        return [where + " must be a JSON object"]
    appid = app.get("id")
    if not isinstance(appid, str) or not ID_RE.match(appid):
        errors.append(where + ": bad id")
    elif folder_name is not None and appid != folder_name:
        errors.append(where + ": id must match the folder name " + folder_name)
    name = app.get("name")
    desc = app.get("description")
    if not isinstance(name, str) or not name.strip() or len(name) > 80:
        errors.append(where + ": name must be 1 to 80 characters")
    if not isinstance(desc, str) or not desc.strip() or len(desc) > 240:
        errors.append(where + ": description must be 1 to 240 characters")
    author = app.get("author")
    if not isinstance(author, str) or not author.strip() or len(author) > 60:
        errors.append(where + ": author is required")
    if app.get("category") not in CATEGORIES:
        errors.append(where + ": category must be one of " + ", ".join(sorted(CATEGORIES)))
    homepage = app.get("homepage")
    if homepage is not None and (not isinstance(homepage, str) or not homepage.startswith("https://")):
        errors.append(where + ": homepage must start with https://")
    icon = app.get("icon")
    if icon is not None and (not isinstance(icon, str) or not ICON_RE.match(icon)):
        errors.append(where + ": bad icon name")
    long_desc = app.get("long_description")
    if long_desc is not None and (not isinstance(long_desc, str) or len(long_desc) > 4000):
        errors.append(where + ": long_description must be text up to 4000 characters")
    shots = app.get("screenshots")
    if shots is not None:
        if not isinstance(shots, list) or len(shots) > MAX_SHOTS:
            errors.append(where + ": screenshots must be a list of 1 to 4 image links or screenshots/<file> names")
        else:
            for index, shot in enumerate(shots, 1):
                if not isinstance(shot, str) or not shot.strip():
                    errors.append(where + ": screenshot %d must be a text link" % index)
                elif shot.startswith("https://"):
                    if len(shot) > 500:
                        errors.append(where + ": screenshot %d link is too long" % index)
                elif shot.startswith("screenshots/"):
                    rel = shot[len("screenshots/"):]
                    if "/" in rel or ".." in rel or not SHOT_RE.match(rel):
                        errors.append(where + ": bad screenshots/ path: " + shot)
                    elif folder_name is not None:
                        target = APPS / folder_name / "screenshots" / rel
                        if not target.is_file():
                            errors.append(where + ": screenshot file not found: " + str(target.relative_to(ROOT)))
                        elif target.stat().st_size >= 3 * 1024 * 1024:
                            errors.append(where + ": screenshot is 3 MB or larger: " + shot)
                else:
                    errors.append(where + ": screenshot %d must start with https:// or screenshots/" % index)
    kind = app.get("kind")
    ref = app.get("ref")
    if not isinstance(ref, str) or not ref.strip():
        errors.append(where + ": ref is required")
    elif kind == "apt":
        if not PKG_RE.match(ref):
            errors.append(where + ": bad Debian package name")
    elif kind == "flatpak":
        if not FLATPAK_RE.match(ref):
            errors.append(where + ": bad Flatpak app id")
    elif kind in ("deb", "appimage", "ssf2", "ssf2-linux"):
        sha = app.get("sha256")
        if not isinstance(sha, str) or not SHA_RE.match(sha):
            errors.append(where + ": sha256 must be 64 lowercase hex characters")
        if not (ref.startswith("https://") or ref.startswith("files/")):
            errors.append(where + ": ref must start with https:// or files/")
        if ref.startswith("files/"):
            rel = ref[len("files/"):]
            if not rel or "/" in rel or rel in (".", "..") or ".." in rel:
                errors.append(where + ": bad files/ path")
            elif folder_name is not None:
                target = APPS / folder_name / "files" / rel
                if not target.is_file():
                    errors.append(where + ": file not found: " + str(target.relative_to(ROOT)))
                elif target.stat().st_size >= 90 * 1024 * 1024:
                    errors.append(where + ": file is 90 MB or larger; use a release link instead")
    else:
        errors.append(where + ": kind must be apt, flatpak, deb, appimage, ssf2 or ssf2-linux")
    return errors


def load_apps():
    entries = []
    errors = []
    seen = set()
    if not APPS.is_dir():
        return [], ["apps/ folder is missing"]
    for folder in sorted(APPS.iterdir()):
        if not folder.is_dir() or folder.name.startswith(("_", ".")):
            continue
        manifest = folder / "app.json"
        if not manifest.is_file():
            errors.append("apps/%s/app.json is missing" % folder.name)
            continue
        if not (folder / "README.md").is_file():
            errors.append("apps/%s/README.md is missing" % folder.name)
        try:
            app = json.loads(manifest.read_text(encoding="utf-8"))
        except Exception as exc:
            errors.append("apps/%s/app.json: %s" % (folder.name, exc))
            continue
        bad = validate_entry(app, folder.name)
        if bad:
            errors.extend(bad)
            continue
        appid = app["id"]
        if appid in seen:
            errors.append("duplicate app id: " + appid)
            continue
        seen.add(appid)
        entry = {}
        for key in FIELDS:
            if key in app and app[key] not in (None, ""):
                entry[key] = app[key]
        if entry.get("kind") in ("deb", "appimage", "ssf2", "ssf2-linux") and entry["ref"].startswith("files/"):
            entry["ref"] = "%s/%s/%s" % (RAW_BASE, folder.name, entry["ref"])
        if isinstance(entry.get("screenshots"), list):
            resolved = []
            for shot in entry["screenshots"]:
                if isinstance(shot, str) and shot.startswith("screenshots/"):
                    shot = "%s/%s/%s" % (RAW_BASE, folder.name, shot)
                resolved.append(shot)
            entry["screenshots"] = resolved
        entries.append(entry)
    return entries, errors


def build(update="2026-12-20"):
    old = {}
    try:
        old = json.loads((ROOT / "index.json").read_text(encoding="utf-8"))
    except Exception:
        old = {}
    apps, errors = load_apps()
    data = {
        "schema": 1,
        "name": old.get("name") or "sabyOS Community",
        "updated": update or datetime.date.today().isoformat(),
        "repository": "https://github.com/sg829569/sabyos-community",
        "apps": apps,
    }
    return data, errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="check index.json without writing")
    args = parser.parse_args()
    data, errors = build(old_update(args.check))
    if errors:
        print("Invalid app folders:")
        for error in errors:
            print(" - " + error)
        return 1
    index_path = ROOT / "index.json"
    if args.check:
        try:
            current = json.loads(index_path.read_text(encoding="utf-8"))
        except Exception as exc:
            print("index.json cannot be read: %s" % exc)
            return 1
        if current.get("schema") != 1 or current.get("apps") != data["apps"]:
            print("index.json is out of date. Run: python3 tools/build_index.py")
            return 1
        print("index.json is valid: %d app(s)." % len(data["apps"]))
        return 0
    index_path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("Wrote index.json: %d app(s)." % len(data["apps"]))
    return 0


def old_update(check):
    try:
        current = json.loads((ROOT / "index.json").read_text(encoding="utf-8"))
        return current.get("updated") or None
    except Exception:
        return None


if __name__ == "__main__":
    sys.exit(main())
