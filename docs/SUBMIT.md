# Submit an app to sabyOS Community

The full guide, file structure and field table are in [`README.md`](../README.md).

## Folder format

Create `apps/<app-id>/` from the template [`apps/_template/`](../apps/_template/):

```text
apps/<app-id>/
  app.json          # required metadata
  README.md         # required app page
  files/            # optional .deb or AppImage under 90 MB
  screenshots/      # optional screenshots
  icon.png          # optional icon for the repo page
```

Do not edit `apps/_template/` for your app. Copy it to a new folder and rename the folder to your app id.

## Steps

1. Fork this repository on GitHub.
2. Copy `apps/_template/` to `apps/<app-id>/` in your fork. Change `app.json` and `README.md`.
3. Put small packages in `apps/<app-id>/files/` and use `"ref": "files/your-file.deb"`, or use a permanent HTTPS link for larger files.
4. Run `python3 tools/build_index.py` and commit `index.json`.
5. Open a pull request. The workflow runs `python3 tools/validate.py` and `python3 tools/build_index.py --check`.
6. Wait for a maintainer review. After the merge, the app appears in **sabyOS Store > Community**.

## Rules

- Only submit apps you made or have the right to share. Include the license and a source link.
- The download must work without an account, cookies or JavaScript.
- No malware, miners, spyware, DRM circumvention, or apps that ask for passwords they do not need.
- `.deb` files must install cleanly on sabyOS 1.5 (Debian 12 bookworm).
- AppImages should support `--appimage-extract-and-run`.
- The maintainers can remove an entry at any time.
