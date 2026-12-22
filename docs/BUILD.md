# Build and release verification

GitHub Pages uses `.github/workflows/pages.yml`. The site source is under `site/`; `vendor/` contains the large, checksum-pinned assets from the previously published v3 converter. The build checks the original converter assets, applies the conversion fixes in `scripts/`, then prepares the launcher and offline downloads. Player-facing wording lives in `scripts/player_copy.py`; keep conversion logic and patch data separate from copy changes.

To stage the exact website locally, run `python3 scripts/build_site.py` and then serve `_site` over HTTP (e.g. `python3 -m http.server 8000 --directory _site`). Web Crypto requires HTTPS or localhost. The BPS patcher checks exact ROM SHA-256, patch SHA-256 and BPS source/target/patch CRCs. It rejects mismatching input and only offers an output after verifying its SHA-256. The checked patch was applied to the clean 3.06 ROM and the output compared byte-for-byte with the supplied v2.1 build. Private test ROMs/saves are not stored here. The standalone localisation patcher is still available. Neither it nor the v3.1.0 save target has had a new full emulator playthrough.

The staging script verifies each archive part and every published converter asset against a recorded hash, rebuilds the offline ZIP using the final standalone HTML and patch notes, and rejects ROMs or personal save files at the public site level. The engine ZIP contains sparse reference data and a fresh template required by the converter; it is not a bundle of complete playable ROMs. The browser performs conversion locally. The website has no analytics or upload endpoint.

If the repository hasn't been enabled for GitHub Pages, set Settings → Pages → Build and deployment → Source to **GitHub Actions**, then run the Publish Team Rocket tools workflow. Do not publish from the root of the repo: the assets must be staged first.

## Writing for players

Use plain Australian English. Keep instructions short and specific, and changelogs to dot points. Say what was fixed, which versions it applies to and what still needs testing. Use first person where the author is explaining their own work. Keep the AI usage disclosure and credits. Put ROM offsets, hashes and detailed evidence in the technical docs rather than the main instructions. Don't add marketing slogans or em dashes.
