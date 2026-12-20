# Submit an app to sabyOS Community

Thank you for sharing an app. You can submit:

1. A **Debian 12 package** that is already in Debian 12 (`kind: apt`).
2. A **Flatpak** app that is already on Flathub (`kind: flatpak`).
3. A **.deb file** you built or ported, hosted at an HTTPS URL (`kind: deb`).
4. An **AppImage** you built or ported, hosted at an HTTPS URL (`kind: appimage`).

## Steps

1. Fork this repository.
2. Add your app to the `apps` list in `index.json`. Use the fields below.
3. Put the download file on a stable HTTPS host. The URL must return the exact file. Do not use a login page, a file host that deletes the file after a short time, or an HTTP URL.
4. For `deb` and `appimage`, add the SHA-256 of the file (`sha256sum FILE`).
5. Open a pull request. The validation workflow checks `index.json` on every push and pull request.
6. A maintainer reviews the app, its license and its source link before merging.

## Entry fields

| Field | Required | Notes |
| --- | --- | --- |
| `id` | yes | Lowercase letters, numbers, `.`, `_`, `+`, `-`. 2 to 81 characters. Must be unique. |
| `name` | yes | App name, up to 80 characters. |
| `description` | yes | Short description, up to 240 characters. |
| `kind` | yes | `apt`, `flatpak`, `deb` or `appimage`. |
| `ref` | yes | Debian package name, Flatpak app id, or HTTPS download URL. |
| `sha256` | for `deb` and `appimage` | 64 lowercase hex characters. |
| `author` | yes | Your name or GitHub username. |
| `category` | yes | `Apps`, `Games`, `Creativity`, `Developer` or `System`. |
| `homepage` | recommended | Project page or source repository. |
| `license` | recommended | License name, for example `GPL-3.0-or-later` or `MIT`. |
| `version` | recommended | App version in the hosted file. |
| `size` | recommended | For example `45 MB`. |
| `icon` | optional | Icon theme name from the desktop, for example `vlc`. |

See [`examples/app-entry.json`](../examples/app-entry.json).

## Rules

- Only submit apps you made, or apps you have the legal right to share. Include the license and a source link.
- The download must work without an account, cookies or JavaScript.
- No malware, miners, DRM circumvention, spyware or apps that ask for passwords they do not need.
- `.deb` files must install cleanly on sabyOS 1.5 (Debian 12 bookworm). State their dependencies in the control file.
- AppImages should run with `--appimage-extract-and-run` when FUSE is not available.
- The maintainers can remove an entry at any time, for example for a broken download or a security problem.
