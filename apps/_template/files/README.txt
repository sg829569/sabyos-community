Put your .deb or AppImage file in this folder (under 90 MB).
Then set "ref": "files/your-file-name" and "sha256" in ../app.json.
For files 90 MB or larger, upload the file to a GitHub Release or another permanent HTTPS host and put that https link in "ref" instead.
