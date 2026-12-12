# Build and release verification

GitHub Pages uses `.github/workflows/pages.yml`. The site source is under `site/`; `vendor/` contains the large, checksum-pinned assets from the previously published v3 converter. The source engine and browser worker are preserved, with no conversion logic changes.

To stage the exact website locally, run `python3 scripts/build_site.py` and then serve `_site` over HTTP (e.g. `python3 -m http.server 8000 --directory _site`). Web Crypto requires HTTPS or localhost. The BPS patcher checks exact ROM SHA-256, patch SHA-256 and BPS source/target/patch CRCs. It rejects mismatching input and only offers an output after verifying its SHA-256. The checked patch was applied to the clean 3.06 ROM and the output compared byte-for-byte with the supplied v2.1 build. Private test ROMs/saves are not stored here. The old adaptive HTML is retained separately; the current release does not claim new end-to-end emulator tests for it or the v3.1.0 save target.

The staging script verifies each archive part and every published converter asset against a recorded hash, reconstructs the offline ZIP from the unchanged standalone HTML and notes, and rejects ROMs or personal save files at the public site level. The engine ZIP contains sparse reference data and a fresh template required by the converter; it is not a bundle of complete playable ROMs. The browser performs conversion locally. The website has no analytics or upload endpoint.

If the repository hasn't been enabled for GitHub Pages, set Settings → Pages → Build and deployment → Source to **GitHub Actions**, then run the Publish Team Rocket tools workflow. Do not publish from the root of the repo: the assets must be staged first.
