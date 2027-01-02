# Maintaining AZ10 downloads

Use the [permanent download page](https://github.com/deadsound/Azimuth-AZ10/releases/tag/downloads) for website buttons and bookmarks. Older versioned links keep serving the original packages.

## Shipping a release

1. Stage signed packages in a draft release tagged `apps-preview-N` or `apps-vX.Y.Z`. Keep the established filenames with the three-part version, for example `AZ10-Player-1.6.2-Windows-x64.msi`. For Windows Encoder, ship the MSI and portable ZIP together with identical application executables.
2. Include the matching third-party archives and a `SHA256SUMS` file. Each line contains the SHA-256 digest, two spaces and the exact filename. Publish once all files are present.
3. Follow [Refresh AZ10 downloads](https://github.com/deadsound/Azimuth-AZ10/actions/workflows/downloads.yml). It automatically updates the permanent links and then `updates.json` on `main`. No separate feed edit is needed.

## Verification and notifications

The workflow selects the highest numeric version per package, using publication time to break ties. A release may update only part of the catalog. Use a fresh release tag when publishing a new build of an existing version.

A read-only job checks the versioned packages against their published digests and inspects the version inside each installer. It does not install or launch them.

| Feed key | Version and build |
|---|---|
| `player-windows-x64` | Four numeric file version fields in the signed Player executable inside the MSI |
| `encoder-windows-x64` | Four numeric file version fields in the signed Encoder executable inside the MSI, also checked against the portable ZIP |
| `exporter-windows-x64`, `importer-windows-x64` | Four numeric file version fields in the signed plug-in (`.prm`) inside the MSI |
| `encoder-macos-arm64`, `player-macos-arm64`, `exporter-macos-arm64`, `importer-macos-arm64` | The production bundle's `CFBundleShortVersionString` and `CFBundleVersion` inside the DMG |

The Exporter reads both plug-in entries. A product without an entry gets one with its first release.

The publishing job checks the inspected package identities again before changing the permanent downloads. It verifies all nine public downloads and their combined checksums without sending credentials on the download requests. It then checks for a newer release and commits only the changed version entries in a single update to `updates.json`. A build increase alone counts as an update. The feed retains schema 1, unrelated fields and existing entries. No version changes means no commit.

A failed check, a downgrade, conflicting package versions or a concurrent edit blocks the feed write. If the links were refreshed before the failure, the next run verifies them again. Correct the cause and select **Run workflow** on **main**. Release tools that use GitHub's built-in workflow token should also dispatch this workflow explicitly after publication.

## Checking the live files

Run `python3 .github/downloads.py --check` to compare the current downloads with the published versions. Add `--links website.csv` to export the permanent URLs. These commands do not edit the feed. Keep the existing `downloads` release ID, tag and numbered releases intact. If a package layout or naming convention changes, update the readers and tests together.
