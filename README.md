<p align="center">
  <img src="assets/azimuth.png" alt="Azimuth" width="170">
</p>

<h1 align="center">Azimuth AZ10</h1>

<p align="center"><strong>10-bit video for live visuals, playback servers and motion graphics</strong></p>

<p align="center">
  <a href="#downloads">Downloads</a> &nbsp; · &nbsp;
  <a href="docs/Getting-Started.md">Get started</a> &nbsp; · &nbsp;
  <a href="docs/Compatibility.md">Compatibility</a> &nbsp; · &nbsp;
  <a href="docs/Performance.md">Benchmarks</a> &nbsp; · &nbsp;
  <a href="https://github.com/deadsound/Azimuth-AZ10--Codec">SDK source</a>
</p>

Every AZ10 frame is independent. Jump directly to a cue, loop a section or play frames in reverse without decoding earlier pictures. AZ10 stores 10-bit video in QuickTime MOV files with optional PCM audio tracks. Version 5 adds a full-resolution, lossless 10-bit alpha plane for transparent overlays.

## Downloads

[**Public Preview 3**](https://github.com/deadsound/Azimuth-AZ10/releases/tag/apps-preview-3) updates both Encoders and Windows Player. Convert 8-bit or 16-bit PNG sequences with transparency, save to exFAT drives on Mac, and open network paths in Windows Player. [Release notes](docs/Releases.md)

### AZ10 Encoder

Drop in clips, numbered PNGs or folders. Choose 4:2:2 or 4:4:4 to create 10-bit AZ10 MOV files with optional straight alpha. Videos can include PCM audio. PNG sequences produce silent movies. Both Encoders are free and work independently of Adobe software.

| Platform | Download | Requirements |
|---|---|---|
| Windows x64 | [0.2.0 · Installer](https://github.com/deadsound/Azimuth-AZ10/releases/download/apps-preview-3/AZ10-Encoder-0.2.0-Windows-x64.msi) · [Portable ZIP](https://github.com/deadsound/Azimuth-AZ10/releases/download/apps-preview-3/AZ10-Encoder-0.2.0-Windows-x64.zip) | Windows 10 or 11 · .NET Framework 4.8 |
| Apple silicon | [0.4.0 · Build 7 · Disk image](https://github.com/deadsound/Azimuth-AZ10/releases/download/apps-preview-3/AZ10-Encoder-0.4.0-macOS-arm64.dmg) | macOS 15 or later |

[Install and encode your first batch](docs/Encoder.md) · [Preview 2 benchmarks](docs/Performance.md#standalone-encoder) · [Preview 3 checksums](https://github.com/deadsound/Azimuth-AZ10/releases/download/apps-preview-3/SHA256SUMS)

Encoder is closed source and uses [FFmpeg](https://ffmpeg.org/) shared libraries. Download the corresponding sources and build instructions for [Windows · LGPL 3+](https://github.com/deadsound/Azimuth-AZ10/releases/download/apps-preview-3/AZ10-Windows-Third-Party-Sources.zip) or [Mac · LGPL 2.1+](https://github.com/deadsound/Azimuth-AZ10/releases/download/apps-preview-3/AZ10-Mac-Third-Party.zip). [Licenses and notices](docs/Encoder.md#third-party-software)

### Player and Adobe plug-ins

Windows Player is part of [Preview 3](https://github.com/deadsound/Azimuth-AZ10/releases/tag/apps-preview-3). Mac Player and the Adobe plug-ins remain available in [Preview 1](https://github.com/deadsound/Azimuth-AZ10/releases/tag/apps-preview-1). [Installation and compatibility](docs/Applications.md)

Choose **AZ10 Player** for standalone playback, **Importer** to open AZ10 MOVs in Adobe applications, or **Exporter** to render from Premiere Pro and Media Encoder. Install both plug-ins to export and reimport a movie. No SDK installation is required.

| Product | Windows x64 | Apple silicon · macOS 27+ |
|---|---|---|
| AZ10 Player | [1.6.1 · MSI](https://github.com/deadsound/Azimuth-AZ10/releases/download/apps-preview-3/AZ10-Player-1.6.1-Windows-x64.msi) | [0.8.1 · DMG](https://github.com/deadsound/Azimuth-AZ10/releases/download/apps-preview-1/AZ10-Player-0.8.1-macOS-arm64.dmg) (18.0 MB) |
| Adobe Importer | [0.2.1 · MSI](https://github.com/deadsound/Azimuth-AZ10/releases/download/apps-preview-1/AZ10-Importer-0.2.1-Windows-x64.msi) (59.8 MB) | [0.2.0 · DMG](https://github.com/deadsound/Azimuth-AZ10/releases/download/apps-preview-1/AZ10-Importer-0.2.0-macOS-arm64.dmg) (11.7 MB) |
| Adobe Exporter | [1.8.0 · MSI](https://github.com/deadsound/Azimuth-AZ10/releases/download/apps-preview-1/AZ10-Exporter-1.8.0-Windows-x64.msi) (52.3 MB) | [1.1.0 · DMG](https://github.com/deadsound/Azimuth-AZ10/releases/download/apps-preview-1/AZ10-Exporter-1.1.0-macOS-arm64.dmg) (11.7 MB) |

[Windows Player checksums](https://github.com/deadsound/Azimuth-AZ10/releases/download/apps-preview-3/SHA256SUMS) · [Preview 1 Windows setup](https://github.com/deadsound/Azimuth-AZ10/releases/download/apps-preview-1/AZ10-Windows-Setup.txt) · [Preview 1 Mac setup](https://github.com/deadsound/Azimuth-AZ10/releases/download/apps-preview-1/AZ10-Mac-Setup.txt) · [Preview 1 checksums](https://github.com/deadsound/Azimuth-AZ10/releases/download/apps-preview-1/SHA256SUMS)

Windows Player requires a Vulkan-capable GPU. Both Encoders and Windows Player check for updates daily by default. [Manage update checks](docs/Applications.md#update-checks)

The plug-ins target Adobe 2027. After Effects on Mac is unverified. Use the installation guide for tested hosts and known limitations.

The applications use [FFmpeg](https://ffmpeg.org/) shared libraries under the GNU Lesser General Public License, [version 3 or later on Windows](https://www.gnu.org/licenses/lgpl-3.0.html) and [version 2.1 or later on macOS](https://www.gnu.org/licenses/old-licenses/lgpl-2.1.html). Player and the Windows importer also use libplacebo. The archives include third-party source, license notices and build instructions.

- [Preview 3 Windows Player library sources](https://github.com/deadsound/Azimuth-AZ10/releases/download/apps-preview-3/AZ10-Windows-Third-Party-Sources.zip)
- [Preview 1 Windows library sources · 961 MB](https://github.com/deadsound/Azimuth-AZ10/releases/download/apps-preview-1/AZ10-Windows-Third-Party-Sources.zip)
- [Preview 1 Mac library sources · 89 MB](https://github.com/deadsound/Azimuth-AZ10/releases/download/apps-preview-1/AZ10-Mac-Third-Party.zip)

The [AZ10 codec SDK](https://github.com/deadsound/Azimuth-AZ10--Codec) is open source under the MIT license. The Player and plug-ins are free, closed-source applications. The third-party licenses apply independently to their components.

### Developer SDK

**SDK 1.1.0 is available now.** These are developer libraries. Choose the source package for examples, conformance tests or a different compiler.

| Platform | Download | Included |
|---|---|---|
| All platforms | [Source and examples](https://github.com/deadsound/Azimuth-AZ10--Codec/releases/download/v1.1.0/AZ10-1.1.0-source.zip) | C API, CMake project, tests and specification |
| Windows x64 | [Vulkan SDK build](https://github.com/deadsound/Azimuth-AZ10--Codec/releases/download/v1.1.0/AZ10-1.1.0-Windows-x64-MinGW-Vulkan.zip) | CPU codec, Vulkan forward transform and Vulkan texture decoder |
| Windows x64 | [CPU SDK build](https://github.com/deadsound/Azimuth-AZ10--Codec/releases/download/v1.1.0/AZ10-1.1.0-Windows-x64-MinGW-CPU.zip) | CPU codec without a graphics dependency |
| macOS 27 · Apple silicon | [Metal SDK build](https://github.com/deadsound/Azimuth-AZ10--Codec/releases/download/v1.1.0/AZ10-1.1.0-macOS-arm64-Metal.zip) | CPU codec and native Metal texture decoder |

[Release notes](docs/Releases.md) · [SHA-256 checksums](https://github.com/deadsound/Azimuth-AZ10--Codec/releases/download/v1.1.0/SHA256SUMS.txt) · [All SDK releases](https://github.com/deadsound/Azimuth-AZ10--Codec/releases)

Windows builds use MinGW-w64 UCRT64. Build from source for MSVC. All packages require compatible FFmpeg and Zstandard development libraries. The Vulkan decoder also uses libplacebo. See [setup and dependencies](docs/Getting-Started.md).

## Choose a format

| If you need… | Start with… |
|---|---|
| Opaque footage for a show | **v4 GPU2** using the source sampling grid |
| Titles and logos with fine colored edges | **v5 4:4:4** with straight alpha |
| Transparency alongside 4:2:2 footage | **v5 4:2:2** with full-resolution alpha |
| Exact reconstruction of all supplied 10-bit color samples | **v3** without alpha |

V4 and v5 compress color with a lossy transform. V5 preserves all 1,024 alpha codes. The [compatibility guide](docs/Compatibility.md) covers CPU, Vulkan and Metal fallback, including GPU1 pictures in GPU2 tracks.

## Documentation

- [Encode a batch on Windows or Mac](docs/Encoder.md)
- [Build the SDK and make a sample MOV](docs/Getting-Started.md)
- [Compare playback and decoder results](docs/Performance.md)
- [Integrate the C API](https://github.com/deadsound/Azimuth-AZ10--Codec/blob/v1.1.0/docs/Integration.md) · [Vulkan](https://github.com/deadsound/Azimuth-AZ10--Codec/blob/v1.1.0/docs/GPU.md) · [Metal](https://github.com/deadsound/Azimuth-AZ10--Codec/blob/v1.1.0/docs/Metal.md)
- [Read the bitstream specification](https://github.com/deadsound/Azimuth-AZ10--Codec/blob/v1.1.0/docs/Bitstream.md) · [MOV and PCM profile](https://github.com/deadsound/Azimuth-AZ10--Codec/blob/v1.1.0/docs/Container.md)

## Support and licensing

[Report a problem or suggest a feature](https://github.com/deadsound/Azimuth-AZ10/issues/new/choose). Issues are public. Use a synthetic reproduction and remove private file paths, client media and credentials from logs.

The [codec SDK](https://github.com/deadsound/Azimuth-AZ10--Codec/tree/v1.1.0) is available under the [MIT license](https://github.com/deadsound/Azimuth-AZ10--Codec/blob/v1.1.0/LICENSE). [Third-party notices](https://github.com/deadsound/Azimuth-AZ10--Codec/blob/v1.1.0/THIRD_PARTY.md) cover its dependencies. The SDK license applies to the SDK code only. The Encoder, Player, Adobe plug-ins and Azimuth branding are separate.
