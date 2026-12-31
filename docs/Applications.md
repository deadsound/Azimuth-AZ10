# AZ10 applications

## Standalone Encoder

[Public Preview 3](https://github.com/deadsound/Azimuth-AZ10/releases/tag/apps-preview-3) includes Windows Encoder 0.2.0 and Mac Encoder 0.4.0 Build 7. Both accept numbered PNGs with transparency. See the [Encoder guide](Encoder.md) for downloads, installation, frame rates and third-party libraries.

## Player and Adobe plug-ins

[Preview 3](https://github.com/deadsound/Azimuth-AZ10/releases/tag/apps-preview-3) includes Windows Player 1.6.1. [Preview 1](https://github.com/deadsound/Azimuth-AZ10/releases/tag/apps-preview-1) supplies the Mac Player and Adobe plug-ins.

Choose **AZ10 Player** for standalone playback, **Importer** to open AZ10 MOVs in Adobe applications, or **Exporter** to render from Premiere Pro and Media Encoder. Install both plug-ins to export and reimport a movie. No SDK installation is required.

| Product | Windows x64 | Apple silicon · macOS 27+ |
|---|---|---|
| AZ10 Player | [1.6.1 · MSI](https://github.com/deadsound/Azimuth-AZ10/releases/download/apps-preview-3/AZ10-Player-1.6.1-Windows-x64.msi) | [0.8.1 · DMG](https://github.com/deadsound/Azimuth-AZ10/releases/download/apps-preview-1/AZ10-Player-0.8.1-macOS-arm64.dmg) (18.0 MB) |
| Adobe Importer | [0.2.1 · MSI](https://github.com/deadsound/Azimuth-AZ10/releases/download/apps-preview-1/AZ10-Importer-0.2.1-Windows-x64.msi) (59.8 MB) | [0.2.0 · DMG](https://github.com/deadsound/Azimuth-AZ10/releases/download/apps-preview-1/AZ10-Importer-0.2.0-macOS-arm64.dmg) (11.7 MB) |
| Adobe Exporter | [1.8.0 · MSI](https://github.com/deadsound/Azimuth-AZ10/releases/download/apps-preview-1/AZ10-Exporter-1.8.0-Windows-x64.msi) (52.3 MB) | [1.1.0 · DMG](https://github.com/deadsound/Azimuth-AZ10/releases/download/apps-preview-1/AZ10-Exporter-1.1.0-macOS-arm64.dmg) (11.7 MB) |

[Windows Player checksums](https://github.com/deadsound/Azimuth-AZ10/releases/download/apps-preview-3/SHA256SUMS) · [Preview 1 Windows setup](https://github.com/deadsound/Azimuth-AZ10/releases/download/apps-preview-1/AZ10-Windows-Setup.txt) · [Preview 1 Mac setup](https://github.com/deadsound/Azimuth-AZ10/releases/download/apps-preview-1/AZ10-Mac-Setup.txt) · [Preview 1 checksums](https://github.com/deadsound/Azimuth-AZ10/releases/download/apps-preview-1/SHA256SUMS)

## Install or remove the Player or Adobe plug-ins

**Windows.** For an update, close the app and remove the earlier version of that product in **Settings → Apps → Installed apps**. Open the signed MSI and approve installation. For the Adobe plug-ins, open the target Adobe application once and quit it before running setup. Remove individual products in Windows Settings under Apps → Installed apps.

**Mac.** Open the notarized DMG and double-click Install.app in the disk image. Approve the administrator prompt. Keep the matching image for removal with Uninstall.app.

## Network playback on Windows

Player 1.6.1 opens files from Windows network shares using their full UNC paths. For example, open `\\server\share\show\intro.mp4` in File Explorer and choose AZ10 Player. A mapped drive letter is optional. If a file will not open, confirm that the same Windows account can read it in File Explorer. For a live show, test sustained playback over the network with the actual media.

## Update checks

Windows Encoder 0.2.0, Mac Encoder 0.4.0 and Windows Player 1.6.1 check a [small version file](https://github.com/deadsound/Azimuth-AZ10/blob/main/updates.json) on GitHub daily by default. Each app checks its own version. You decide whether to open the [downloads page](../README.md#downloads) and install an update. These checks send no media, filenames or queue settings.

| Application | Check now | Change the daily setting |
|---|---|---|
| Windows Encoder | Updates → Check for Updates | Automatically check for updates |
| Mac Encoder | AZ10 Encoder → Check for Updates | Automatically Check for Updates |
| Windows Player | Sliders menu → Check for updates | Automatically check daily |

In Windows Player, open the menu when playback is stopped. A badge signals an available update without interrupting playback. If you have an older version, get the new installer from the [downloads page](../README.md#downloads).

## Player and plug-in compatibility

- **Windows** requires x64. Player requires a Vulkan-capable GPU and a current graphics driver. Testing covered Premiere Pro, Media Encoder and After Effects 2027 on an RTX 3070 Laptop GPU.
- **Mac** requires Apple silicon and macOS 27 or later. Testing covered Premiere Pro and Media Encoder 2027 on a Mac mini. After Effects on macOS is unverified.
- Use progressive constant-frame-rate MOV files. The exporter supports 4:2:2 and 4:4:4 sampling with Rec. 709 or Rec. 2020 SDR. Enable alpha for v5 straight transparency. Color is compressed with a lossy transform. The 10-bit alpha channel is lossless.
- Let any renders finish and quit Adobe video apps. Remove an older packaged version with its uninstaller. For a manual installation, back up the old AZ10 folders outside MediaCore before switching builds. Keep your previous installer and avoid duplicate copies. On Mac keep the matching DMG for removal.
- Test your media, project color settings, GPU and display before a show. Short tests showed occasional presentation misses in Windows Player and Mac compatibility mode. Native Metal is recommended for AZ10 on Mac.

## Check the download

Compare the entire SHA-256 digest with the matching line in the checksum file. These examples use the Player.

**Windows PowerShell**

```powershell
Get-FileHash -Algorithm SHA256 .\AZ10-Player-1.6.1-Windows-x64.msi
```

**macOS Terminal**

```sh
shasum -a 256 AZ10-Player-0.8.1-macOS-arm64.dmg
```

Use the normal operating system security checks. If the signature or checksum fails, stop and download the package again from the official release.

## Adobe tests in Preview 1

| Platform | Test | Result |
|---|---|---|
| Windows | Media Encoder | Five short 4K60 exports matched the reference MOVs byte for byte. |
| Windows | Premiere Pro and After Effects | Each host imported six clips and rendered the first frame. Premiere also made three direct exports. |
| Apple silicon | Media Encoder | All eight combinations of sampling, SDR color space and transparency exported and reimported in Premiere. The four transparent exports preserved all 1,024 alpha levels and matched the reference PCM. |
| Apple silicon | Premiere Pro | Across 16 short playback passes, the host reported zero dropped frames. Two direct exports reimported successfully. |

The Premiere Pro playback tests on Mac used 30 and 60 fps timelines with 60 fps masters. The 30 fps sequences sampled alternate source frames. The results describe short tests on the systems above. They do not establish sustained throughput or guarantee every display refresh. Premiere and After Effects can apply different working-space conversions. Match color settings before comparing an exported frame.

Adobe, Premiere Pro, Media Encoder and After Effects are trademarks of Adobe. AZ10 is independently developed.

## Open-source components

The applications use [FFmpeg](https://ffmpeg.org/) shared libraries under the GNU Lesser General Public License, [version 3 or later on Windows](https://www.gnu.org/licenses/lgpl-3.0.html) and [version 2.1 or later on macOS](https://www.gnu.org/licenses/old-licenses/lgpl-2.1.html). Player and the Windows importer also use libplacebo. The archives include third-party source, license notices and build instructions.

- [Preview 3 Windows Player library sources](https://github.com/deadsound/Azimuth-AZ10/releases/download/apps-preview-3/AZ10-Windows-Third-Party-Sources.zip)
- [Preview 1 Windows library sources · 961 MB](https://github.com/deadsound/Azimuth-AZ10/releases/download/apps-preview-1/AZ10-Windows-Third-Party-Sources.zip)
- [Preview 1 Mac library sources · 89 MB](https://github.com/deadsound/Azimuth-AZ10/releases/download/apps-preview-1/AZ10-Mac-Third-Party.zip)

The [AZ10 codec SDK](https://github.com/deadsound/Azimuth-AZ10--Codec) is open source under the MIT license. The Player and plug-ins are free, closed-source applications. The third-party licenses apply independently to their components.

[Report an issue](https://github.com/deadsound/Azimuth-AZ10/issues/new/choose). Include your operating system, GPU, application version and steps to reproduce. Reports are public. Omit private paths, client media, account details and credentials.
