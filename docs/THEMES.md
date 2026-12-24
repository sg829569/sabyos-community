# Make and share a sabyOS theme

sabyOS does not lock its look. You can change the colors, the wallpaper and the
startup, shutdown, logon and logoff sounds. You can make your own theme in
**sabyOS Store > Customization** (the **Create a theme** button) and share it
here for everyone.

## Make a theme in sabyOS

1. Open **sabyOS Store > Customization**.
2. Click **Create a theme**.
3. Type a name, pick a base theme (`saby-green` or `dex-pink`), and choose the
   accent color, background color and text color. Any colors work.
4. Choose a wallpaper (PNG, JPEG or WebP). You can also add your own `.ogg`
   startup and shutdown sounds.
5. Click **OK**. The theme is installed for all users and shows in the
   Customization tab. Click **Apply** on its card to use it.
6. Click **Share** on the theme card. sabyOS saves a `<theme-id>.sabytheme`
   file in your home folder and opens a GitHub issue page. Attach the file to
   the issue, or send a pull request as described below.

From a terminal (no root needed to make your own theme):

```sh
sabyos-theme new my-theme --name "My Theme" \
  --accent "#38bdf8" --background "#071521" --text "#e6f4ff" \
  --wallpaper ~/Pictures/wall.png
sabyos-theme user-apply my-theme
sabyos-theme export my-theme ~/my-theme.sabytheme
```

Other users can install your `.sabytheme` file with:

```sh
sudo sabyos-theme import ~/my-theme.sabytheme
sabyos-theme apply my-theme
```

## Theme folder format (for this repository)

Add a folder `themes/<theme-id>/` with `theme.json` and your files. Copy one
of the example themes in [`themes/`](../themes) to start.

```text
themes/<theme-id>/
  theme.json        Required: colors and file names with SHA-256 values
  wallpaper.png     Required: PNG, JPEG or WebP, under 25 MB
  preview.jpg       Optional: small preview (under 4 MB), shown in the Store
  startup.ogg       Optional: startup sound, OGG, under 8 MB
  shutdown.ogg      Optional: shutdown sound, OGG, under 8 MB
  README.md         Optional: what the theme looks like
```

The id uses lowercase letters, numbers, `.`, `_`, `+` or `-` (2 to 49
characters) and must match the folder name.

`theme.json` example:

```json
{
  "format": 1,
  "id": "ocean-blue",
  "name": "Ocean Blue",
  "description": "Cool deep-blue theme with cyan accents and a calm ocean wallpaper.",
  "long_description": "A longer text for the Store details page (optional).",
  "author": "your-github-name",
  "version": "1.0",
  "base": "saby-green",
  "accent": "#38bdf8",
  "background": "#071521",
  "text": "#e6f4ff",
  "panel_bg": "#0b2236",
  "wallpaper": {"file": "wallpaper.png", "sha256": "<64 hex characters>"},
  "preview": {"file": "preview.jpg", "sha256": "<64 hex characters>"},
  "sounds": {
    "startup": {"file": "startup.ogg", "sha256": "<64 hex characters>"}
  }
}
```

| Field | Required? | What it is |
| --- | --- | --- |
| `id` | Yes | Theme id, same as the folder name. |
| `name` | Yes | Name in the Store, 1 to 40 characters. |
| `description` | Yes | One or two sentences for the theme card, up to 300 characters. |
| `long_description` | No | Longer text for the Store details page, up to 2000 characters. |
| `author` | Yes | Your name or GitHub username, up to 60 characters. |
| `version` | No | Text, for example `1.0`. |
| `base` | No | `saby-green` (default) or `dex-pink`. Unchanged parts of the desktop use this base. |
| `accent`, `background`, `text` | Yes | Colors as `#rrggbb`. `panel_bg` is optional. |
| `colors` | No | Extra color tokens to change one part only (for example `{"good": "#4ade80"}`). |
| `wallpaper` | Yes | The wallpaper file and its SHA-256. PNG, JPEG or WebP, under 25 MB. |
| `preview` | No | A small picture for the Store card. If missing, the Store shows the wallpaper. |
| `sounds` | No | `startup`, `shutdown`, `logoff` or `logon`, each an `.ogg` file under 8 MB. |

## Share it in this repository

1. Fork this repository on GitHub.
2. Add your folder `themes/<theme-id>/` (or upload the files with **Add file > Upload files**).
3. In the repository root, run:

   ```sh
   python3 tools/build_index.py
   python3 tools/validate.py
   ```

   `build_index.py` adds your theme to `index.json` and fills in the manifest link,
   the preview link and the SHA-256 of `theme.json`.
4. Commit `index.json` with your theme and open a **Pull Request** to `main`.
5. After the merge, the theme appears in **sabyOS Store > Customization** for all
   users. Store installs it with `sabyos-theme import-url <manifest> <sha256>`.

## Rules

- Share only themes and pictures you made, or have the right to share. Give a
  license in `README.md` when you use a wallpaper from someone else.
- AI-made pictures and sounds are OK; say so in `README.md`.
- Do not use Microsoft or other copyrighted startup sounds.
- Themes are colors and files only. They run no scripts. Do not add scripts or
  programs to a theme folder.

## Test on your PC

```sh
# Check the index and the theme folders.
python3 tools/validate.py
python3 tools/build_index.py --check

# Test your theme in the Store without sending it first.
SABYOS_COMMUNITY_FILE="$PWD/index.json" sabyos-store
```

Open the **Customization** tab, click **Install** on your theme, then **Apply**.
