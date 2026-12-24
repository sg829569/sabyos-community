# sabyOS Media (image, audio and video viewer)

A light viewer for pictures, music and videos.

- **Pictures**: PNG, JPEG, GIF, WebP, BMP, TIFF, ICO and SVG. Fit to window, zoom, rotate, previous/next.
- **Audio**: MP3, OGG, Opus, FLAC, WAV, M4A, AAC and more. Pause, resume, stop, seek.
- **Video**: MP4, MKV, WebM, AVI, MOV, WMV, FLV, OGV and more. Video plays inside the window when the graphics driver allows it, or in its own window.
- Drag a file into the window, or use **File > Open**. The file list shows all media files in the same folder.

The app is one Python file with a small Qt window. Audio and video use FFmpeg (`ffplay`).

## Files in this folder

- `files/sabyos-media_1.6.0_all.deb` - the Debian package (about 20 KB). Needs `python3`, `python3-pyqt5` and `ffmpeg` (all in sabyOS).
- `app.json` - Store metadata.
- `icon.png` - the app icon.

## Install

From **sabyOS Store > Community**, or by hand:

```sh
sudo apt-get install ./sabyos-media_1.6.0_all.deb
```

sabyOS Media is also in the live desktop and can be kept in the installed system on the "Apps and features" page of the sabyOS installer.

## Source and license

- Source: https://github.com/sg829569/sabyos (`overlay/usr/local/bin/sabyos-media`)
- License: GPL-3.0-or-later
