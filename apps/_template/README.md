# Your App Name

Write what your app does, where the source code is, its license, and how to build it.

## Files in this folder

- `app.json` - Store metadata. Change every field. Keep `id` the same as this folder name.
- `README.md` - This file. Describe your app here.
- `files/` - Put your `.deb` or AppImage here and use `"ref": "files/name"`. For files over 90 MB, use a GitHub Release link in `ref` instead.
- `screenshots/` - Optional screenshots (PNG or JPG).
- `icon.png` - Optional 256x256 icon for this GitHub page.

After editing `app.json`, run `python3 tools/build_index.py` in the repository root and commit `index.json`.
