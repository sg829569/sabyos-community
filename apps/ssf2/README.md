# Super Smash Flash 2 (Windows AIR)

Super Smash Flash 2 Beta 1.4.0.1, the Windows Adobe AIR build, for sabyOS.

## What it does

- Installs the game to `/opt/ssf2-win`.
- Adds `/opt/ssf2-win/run-ssf2` and a **Super Smash Flash 2** Start menu entry.
- Runs the game with sabyOS Wine 11 (`sabyos-windows-app --wine --arch win64`).
- Installs Wine 11 first when it is missing.

## Download

The game zip is too large for the repository, so it is stored as a GitHub
Release asset of this repository (release `ssf2-1.4.0.1`):

- File: `SSF2BetaWindows.v.1.4.0.1.portable.zip`
- Size: 934,499,269 bytes (about 892 MB)
- SHA-256: `8f527325ce33d8c537b7019b0ac49b7107e6635b23419fd93179f69e16c8cce6`

sabyOS Store downloads this file over HTTPS, checks the SHA-256 and installs it.

## Source and license

- Game: Super Smash Flash 2 Beta by McLeodGaming, <https://www.supersmashflash.com/>
- License: Freeware (the game files are not open source)
- This app folder: sabyOS Community, MIT
