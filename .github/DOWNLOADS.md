# Maintaining AZ10 downloads

Use the [permanent download page](https://github.com/deadsound/Azimuth-AZ10/releases/tag/downloads) for website buttons and bookmarks. Direct files in the README use the same unversioned names as this page. Existing versioned URLs keep serving their original builds.

## Shipping a new build

1. Publish the signed and verified assets in a separate release. Use the existing tag format `apps-preview-N` or `apps-vX.Y.Z`. Put the numeric version in each filename, for example `AZ10-Player-1.6.2-Windows-x64.msi`. Keep the platform, product and extension consistent with the previous release.
2. Include the corresponding third-party archives and a `SHA256SUMS` file with the SHA-256 digest, two spaces and the exact filename on each line. Stage all files before publishing the release.
3. Check [Refresh AZ10 downloads](https://github.com/deadsound/Azimuth-AZ10/actions/workflows/downloads.yml). It selects the highest numeric version for each package independently, using publication time to break ties. It keeps packages that did not change and verifies replacement files against both the checksums and GitHub's asset digests. The workflow also runs when `updates.json` changes on main.
4. Verify the public links before announcing the update to users. Run `python3 .github/downloads.py --check` to compare all nine public downloads with their versioned originals. Add `--links website.csv` for a list of current URLs. Update `updates.json` for the shipped apps with their actual versions and build numbers.

Use **Run workflow** on **main** to retry an interrupted refresh, or if an automated release does not trigger an event. The workflow manages the files on the existing `downloads` release. Keep its tag, release ID and original numbered releases intact. Changes to the set of products, supported packaging formats or file naming conventions require updating the selection rules and tests together.
