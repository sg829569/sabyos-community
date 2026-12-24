#!/usr/bin/env python3
"""Build or check index.json from apps/*/app.json folders."""
import argparse
import datetime
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
APPS = ROOT / "apps"
THEMES = ROOT / "themes"
RAW_BASE = "https://raw.githubusercontent.com/sg829569/sabyos-community/main/apps"
RAW_THEMES_BASE = "https://raw.githubusercontent.com/sg829569/sabyos-community/main/themes"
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

# --- OS customization themes (themes/<id>/theme.json) ----------------------
THEME_ID_RE = re.compile(r"^[a-z0-9][a-z0-9._+-]{1,48}$")
HEX_RE = re.compile(r"^#[0-9a-fA-F]{6}$")
THEME_BASES = ("saby-green", "dex-pink")
THEME_SOUND_KEYS = ("startup", "shutdown", "logoff", "logon")
THEME_LIMITS = {"wallpaper": 25 * 1024 * 1024, "preview": 4 * 1024 * 1024,
                "sound": 8 * 1024 * 1024}
THEME_FIELDS = ("id", "name", "description", "long_description", "author", "version",
                "base", "accent", "background", "text", "manifest", "sha256", "preview")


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


def _sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _check_theme_file(entry, folder, exts, limit, label, errors, where, required=False):
    if entry is None:
        if required:
            errors.append(where + ": " + label + " is missing")
        return
    if not isinstance(entry, dict):
        errors.append(where + ": " + label + " must be an object with file and sha256")
        return
    name = entry.get("file")
    sha = entry.get("sha256")
    if (not isinstance(name, str) or not name or "/" in name or "\\" in name
            or ".." in name or name.startswith(".") or not name.lower().endswith(exts)):
        errors.append(where + ": bad " + label + " file name")
        return
    target = folder / name
    if not target.is_file():
        errors.append(where + ": " + label + " file not found: " + name)
        return
    if target.stat().st_size > limit:
        errors.append(where + ": " + label + " is larger than %d MB" % (limit // (1024 * 1024)))
        return
    if not isinstance(sha, str) or not sha or _sha256_file(target) != sha.lower():
        errors.append(where + ": " + label + " sha256 does not match " + name)


def validate_theme(theme, folder, folder_name):
    where = "themes/%s/theme.json" % folder_name
    errors = []
    if not isinstance(theme, dict):
        return [where + " must be a JSON object"]
    tid = theme.get("id")
    if not isinstance(tid, str) or not THEME_ID_RE.match(tid):
        errors.append(where + ": bad id (2 to 49 lowercase letters, numbers, . _ + -)")
    elif tid != folder_name:
        errors.append(where + ": id must match the folder name")
    if theme.get("format") not in (None, 1):
        errors.append(where + ": format must be 1")
    name = theme.get("name")
    if not isinstance(name, str) or not name.strip() or len(name.strip()) > 40:
        errors.append(where + ": name must be 1 to 40 characters")
    desc = theme.get("description")
    if not isinstance(desc, str) or not desc.strip() or len(desc.strip()) > 300:
        errors.append(where + ": description must be 1 to 300 characters")
    long_desc = theme.get("long_description")
    if long_desc is not None and (not isinstance(long_desc, str) or len(long_desc) > 2000):
        errors.append(where + ": long_description must be text up to 2000 characters")
    author = theme.get("author")
    if not isinstance(author, str) or not author.strip() or len(author.strip()) > 60:
        errors.append(where + ": author is required")
    version = theme.get("version", "1.0")
    if not isinstance(version, str) or len(version) > 20:
        errors.append(where + ": version must be text up to 20 characters")
    base = theme.get("base", "saby-green")
    if base not in THEME_BASES:
        errors.append(where + ": base must be saby-green or dex-pink")
    for key in ("accent", "background", "text"):
        val = theme.get(key)
        if not isinstance(val, str) or not HEX_RE.match(val):
            errors.append(where + ": %s must be a color like #2be879" % key)
    panel = theme.get("panel_bg")
    if panel is not None and (not isinstance(panel, str) or not HEX_RE.match(panel)):
        errors.append(where + ": panel_bg must be a color like #07110c")
    colors = theme.get("colors")
    if colors is not None:
        if not isinstance(colors, dict):
            errors.append(where + ": colors must be an object of color tokens")
        else:
            for key, val in colors.items():
                if not isinstance(val, str) or not HEX_RE.match(val):
                    errors.append(where + ": color %s must be like #2be879" % key)
    _check_theme_file(theme.get("wallpaper"), folder, (".png", ".jpg", ".jpeg", ".webp"),
                      THEME_LIMITS["wallpaper"], "wallpaper", errors, where, required=True)
    _check_theme_file(theme.get("preview"), folder, (".png", ".jpg", ".jpeg", ".webp"),
                      THEME_LIMITS["preview"], "preview", errors, where)
    sounds = theme.get("sounds")
    if sounds is not None:
        if not isinstance(sounds, dict):
            errors.append(where + ": sounds must be an object")
        else:
            for key, entry in sounds.items():
                if key not in THEME_SOUND_KEYS:
                    errors.append(where + ": unknown sound name: " + str(key))
                    continue
                _check_theme_file(entry, folder, (".ogg", ".oga"), THEME_LIMITS["sound"],
                                  "sound " + key, errors, where)
    return errors


def load_themes():
    """Read themes/<id>/theme.json folders and build the index theme list."""
    entries = []
    errors = []
    seen = set()
    if not THEMES.is_dir():
        return [], []
    for folder in sorted(THEMES.iterdir()):
        if not folder.is_dir() or folder.name.startswith(("_", ".")):
            continue
        manifest = folder / "theme.json"
        if not manifest.is_file():
            errors.append("themes/%s/theme.json is missing" % folder.name)
            continue
        try:
            theme = json.loads(manifest.read_text(encoding="utf-8"))
        except Exception as exc:
            errors.append("themes/%s/theme.json: %s" % (folder.name, exc))
            continue
        bad = validate_theme(theme, folder, folder.name)
        if bad:
            errors.extend(bad)
            continue
        if theme["id"] in seen:
            errors.append("duplicate theme id: " + theme["id"])
            continue
        seen.add(theme["id"])
        preview_name = ""
        for key in ("preview", "wallpaper"):
            entry = theme.get(key)
            if isinstance(entry, dict) and entry.get("file"):
                preview_name = entry["file"]
                if key == "preview":
                    break
        entry = {
            "id": theme["id"],
            "name": theme["name"].strip(),
            "description": theme["description"].strip(),
            "author": theme["author"].strip(),
            "version": str(theme.get("version") or "1.0"),
            "base": theme.get("base", "saby-green"),
            "accent": theme["accent"].lower(),
            "background": theme["background"].lower(),
            "text": theme["text"].lower(),
            "manifest": "%s/%s/theme.json" % (RAW_THEMES_BASE, folder.name),
            "sha256": _sha256_file(manifest),
        }
        if theme.get("long_description"):
            entry["long_description"] = theme["long_description"].strip()
        if preview_name:
            entry["preview"] = "%s/%s/%s" % (RAW_THEMES_BASE, folder.name, preview_name)
        entries.append(entry)
    return entries, errors


def build(update=None):
    old = {}
    try:
        old = json.loads((ROOT / "index.json").read_text(encoding="utf-8"))
    except Exception:
        old = {}
    apps, errors = load_apps()
    themes, theme_errors = load_themes()
    errors = errors + theme_errors
    data = {
        "schema": 1,
        "name": old.get("name") or "sabyOS Community",
        "updated": update or datetime.date.today().isoformat(),
        "repository": "https://github.com/sg829569/sabyos-community",
        "apps": apps,
        "themes": themes,
    }
    return data, errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="check index.json without writing")
    parser.add_argument("--updated", default=None, help="date text for the updated field (YYYY-MM-DD)")
    args = parser.parse_args()
    data, errors = build(args.updated or (old_update(args.check) if args.check else datetime.date.today().isoformat()))
    if errors:
        print("Invalid app or theme folders:")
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
        if (current.get("schema") != 1 or current.get("apps") != data["apps"]
                or current.get("themes") != data["themes"]):
            print("index.json is out of date. Run: python3 tools/build_index.py")
            return 1
        print("index.json is valid: %d app(s), %d theme(s)." % (len(data["apps"]), len(data["themes"])))
        return 0
    index_path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("Wrote index.json: %d app(s), %d theme(s)." % (len(data["apps"]), len(data["themes"])))
    return 0


def old_update(check):
    try:
        current = json.loads((ROOT / "index.json").read_text(encoding="utf-8"))
        return current.get("updated") or None
    except Exception:
        return None


if __name__ == "__main__":
    sys.exit(main())
