# sabyOS Community

Apps made by sabyOS users, or ported from other Linux distributions, for the **Community** tab in **sabyOS Store**.

Open **sabyOS Store > Community** to install accepted apps. Store reads [`index.json`](index.json) from this repository.

## Repository structure: what goes where

Copy the [`apps/_template`](apps/_template) folder for each new app. Use a lowercase app id as the folder name.

```text
sabyos-community/
  index.json                     App list for sabyOS Store (generated, do not edit by hand)
  README.md                      This guide
  docs/
    SUBMIT.md                    Full submission guide
    index.schema.json            JSON schema for app entries
  examples/
    app-entry.json               Example app.json
  tools/
    build_index.py               Builds index.json from apps/*/app.json
    validate.py                  Checks every app folder and index.json
  apps/
    _template/                   Copy this folder and rename it to your app id
      app.json                   Required: app metadata
      README.md                  Required: app page (source, license, build steps)
      files/                     Optional: put your .deb or AppImage here (under 90 MB)
      screenshots/               Optional: PNG/JPG screenshots (1 to 4 images)
      icon.png                   Optional: 256x256 PNG icon for the repo page
    your-app-id/
      app.json
      README.md
      files/
      screenshots/
      icon.png
```

| Path | What goes in it | Required? |
| --- | --- | --- |
| `apps/<id>/app.json` | App name, description, kind, download URL, SHA-256 and other fields | Yes |
| `apps/<id>/README.md` | App page: what it does, source link, license, build steps | Yes |
| `apps/<id>/files/` | Small `.deb` or AppImage files, if you do not use an external link | Only when `ref` starts with `files/` |
| `apps/<id>/icon.png` | 256x256 PNG icon for the GitHub page (Store uses the `icon` field) | No |
| `apps/<id>/screenshots/` | 1 to 4 PNG or JPG screenshots (put them in the `screenshots` list in `app.json`) | No |
| `index.json` | The list that sabyOS Store downloads. It is built from `app.json` files | Auto-generated |

## How to upload an app

1. Make a GitHub account and **Fork** this repository.
2. In your fork, prepare a folder `apps/<your-app-id>/` with `app.json` and `README.md`. Copy `apps/_template/` and rename it. Use lowercase letters, numbers, `.`, `_`, `+` or `-` for the id.
3. Choose how Store will get the app. See the table below.
4. On GitHub, open **Add file > Upload files**, drag your `apps/<your-app-id>` folder into the page, and commit to your fork. You can also use **Add file > Create new file** to create `apps/<your-app-id>/app.json` and `apps/<your-app-id>/README.md` by hand.
5. Run `python3 tools/build_index.py` in your fork to update `index.json` from your `app.json` files. Commit `index.json` too. (You can run `python3 tools/build_index.py --check` to see if it is up to date.)
6. Open a **Pull Request** to `main`. The validation workflow checks `app.json`, `README.md`, the SHA-256 value and `index.json`.
7. A maintainer reviews the app, its license, its source link and the download. After the pull request is merged, the app appears in **sabyOS Store > Community**.

To update an app, edit its folder, run `python3 tools/build_index.py`, and open a new pull request. To remove an app, delete its folder, rebuild `index.json`, and open a pull request.

## How Store gets your app (the `kind` field)

| `kind` | `ref` | `sha256` | Where the file is |
| --- | --- | --- | --- |
| `apt` | Debian 12 package name, for example `vlc` | No | Debian 12 repository |
| `flatpak` | Flathub app id, for example `org.gimp.GIMP` | No | Flathub |
| `deb` | `https://...` link to a `.deb` file, or `files/name.deb` | Yes | External HTTPS host or `apps/<id>/files/` |
| `appimage` | `https://...` link to an AppImage, or `files/name.AppImage` | Yes | External HTTPS host or `apps/<id>/files/` |
| `ssf2` | `https://...` link to the Super Smash Flash 2 Windows AIR zip | Yes | GitHub Release of this repo (or other HTTPS host) |
| `ssf2-linux` | `https://...` link to the Super Smash Flash 2 Linux tar | Yes | GitHub Release of this repo (or other HTTPS host) |

For `files/` links, keep the file under 90 MB. `tools/build_index.py` changes `files/name` into the full GitHub raw HTTPS link in `index.json`. For larger files (over 90 MB), upload the file to a GitHub Release or another permanent HTTPS host that needs no login, and put that HTTPS link in `ref`. Do not use a host that deletes files after a short time.

The `ssf2` and `ssf2-linux` kinds are for Super Smash Flash 2. Their files are large, so they are stored in the [Releases](../../releases) page of this repository. `ssf2` installs the Windows AIR build to `/opt/ssf2-win` and runs it with Wine 11. `ssf2-linux` installs the Linux build with the bundled Flash Player to `/opt/ssf2-linux`. Store downloads the file over HTTPS, checks the SHA-256, then installs it and adds a Start menu launcher.

Get the SHA-256 value with:

```sh
sha256sum my-app.deb
```

The value must be 64 lowercase hex characters. Store downloads the file over HTTPS, checks the SHA-256, then installs it. `.deb` files install with apt. AppImages install to `/opt/sabyos-community/` with a Start menu entry.

## `app.json` fields

```json
{
  "id": "my-app",
  "name": "My App",
  "description": "A short description of my app.",
  "long_description": "A longer text about my app for the Store details page.",
  "screenshots": ["screenshots/main.png", "screenshots/settings.png"],
  "kind": "appimage",
  "ref": "https://example.org/my-app-1.0-x86_64.AppImage",
  "sha256": "0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef",
  "author": "your-github-name",
  "category": "Apps",
  "homepage": "https://github.com/your-name/my-app",
  "license": "GPL-3.0-or-later",
  "version": "1.0",
  "size": "45 MB",
  "icon": "application-x-executable"
}
```

| Field | Required | Notes |
| --- | --- | --- |
| `id` | Yes | Lowercase letters, numbers, `.`, `_`, `+`, `-`. 2 to 81 characters. Must match the folder name. |
| `name` | Yes | App name, up to 80 characters. |
| `description` | Yes | Short description, up to 240 characters. |
| `long_description` | Optional | Longer description for the Store details page, up to 4000 characters. |
| `screenshots` | Optional | List of 1 to 4 screenshots for the Store details page: `screenshots/<file>.png` or `.jpg` files in your app folder (each under 3 MB), or `https://` image links. Store shows them when a user clicks your app. |
| `kind` | Yes | `apt`, `flatpak`, `deb`, `appimage`, `ssf2` or `ssf2-linux`. |
| `ref` | Yes | Package name, Flatpak id, HTTPS link, or `files/<filename>`. |
| `sha256` | For `deb`, `appimage`, `ssf2` and `ssf2-linux` | 64 lowercase hex characters. |
| `author` | Yes | Your name or GitHub username, up to 60 characters. |
| `category` | Yes | `Apps`, `Games`, `Creativity`, `Developer` or `System`. |
| `homepage` | Recommended | Project page or source code link. Must start with `https://`. |
| `license` | Recommended | SPDX name, for example `MIT` or `GPL-3.0-or-later`. |
| `version` | Recommended | Version of the app in the download. |
| `size` | Recommended | For example `45 MB`. |
| `icon` | Optional | Icon theme name, for example `vlc`, or `application-x-executable`. |

## Rules

- Submit only apps you made, or apps you have the legal right to share. Give the license and a source link in `README.md`.
- The download must work without an account, cookies or JavaScript.
- No malware, miners, spyware, DRM circumvention, or apps that ask for passwords they do not need.
- `.deb` files must install cleanly on sabyOS 1.5 (Debian 12 bookworm). List dependencies in the package control file.
- AppImages should support `--appimage-extract-and-run` when FUSE is not available.
- Do not commit files over 90 MB to this repository. Use a release link instead.
- Maintainers can remove an app at any time for a broken download, a license problem or a security problem.

## Test before you send

From the repository root:

```sh
python3 tools/validate.py
python3 tools/build_index.py --check
SABYOS_COMMUNITY_FILE="$PWD/index.json" sabyos-store
```

The last command opens sabyOS Store with your local index. Check that your app appears in the Community tab.
