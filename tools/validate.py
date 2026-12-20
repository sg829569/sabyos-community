#!/usr/bin/env python3
"""Validate index.json for the sabyOS Community repository."""
import json
import re
import sys

ID_RE = re.compile(r"^[a-z0-9][a-z0-9._+-]{1,80}$")
PKG_RE = re.compile(r"^[a-z0-9][a-z0-9+.-]+$")
FLATPAK_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._+-]*$")
SHA_RE = re.compile(r"^[0-9a-f]{64}$")
CATEGORIES = {"Apps", "Games", "Creativity", "Developer", "System"}


def main(path="index.json"):
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    errors = []
    if not isinstance(data, dict):
        print("index.json must be an object")
        return 1
    if data.get("schema") != 1:
        errors.append("schema must be 1")
    apps = data.get("apps")
    if not isinstance(apps, list):
        print("apps must be a list")
        return 1
    seen = set()
    for pos, app in enumerate(apps, 1):
        where = "apps[%d]" % (pos - 1)
        if not isinstance(app, dict):
            errors.append(where + " must be an object")
            continue
        appid = app.get("id")
        if not isinstance(appid, str) or not ID_RE.match(appid):
            errors.append(where + ": bad id")
        elif appid in seen:
            errors.append(where + ": duplicate id " + appid)
        else:
            seen.add(appid)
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
        elif kind in ("deb", "appimage"):
            if not ref.startswith("https://") or any(c.isspace() for c in ref):
                errors.append(where + ": ref must be an https:// URL without spaces")
            sha = app.get("sha256")
            if not isinstance(sha, str) or not SHA_RE.match(sha):
                errors.append(where + ": sha256 must be 64 lowercase hex characters")
        else:
            errors.append(where + ": kind must be apt, flatpak, deb or appimage")
    if errors:
        print("Invalid index.json:")
        for error in errors:
            print(" - " + error)
        return 1
    print("index.json is valid: %d app(s)." % len(apps))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1] if len(sys.argv) > 1 else "index.json"))
