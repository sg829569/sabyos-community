# sabyOS Community

This is the community app repository for **sabyOS**. It holds apps that sabyOS users made, or ported from other Linux distributions, for the **Community** tab in **sabyOS Store**.

## For users

Open **sabyOS Store** and select **Community** in the left menu. Store reads [`index.json`](index.json) from this repository. Accepted apps appear there with an Install button.

- `apt` and `flatpak` entries install from Debian 12 or Flathub.
- `deb` and `appimage` entries download the file over HTTPS, check its SHA-256, then install it.
- To submit an app, read [`docs/SUBMIT.md`](docs/SUBMIT.md).

## Safety

Community apps are not tested by the sabyOS maintainers. Install them at your own risk. Every entry is checked by a pull request and by the validation workflow before it is merged. Never submit closed-source apps you do not have the right to share.

## Repository layout

- `index.json` - the app list that sabyOS Store downloads
- `docs/SUBMIT.md` - how to submit an app
- `docs/index.schema.json` - JSON schema for `index.json`
- `examples/app-entry.json` - example entry for a `.deb` or AppImage app
- `tools/validate.py` - validator used by the GitHub Actions workflow
