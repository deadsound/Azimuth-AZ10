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

Choose your platform below. All downloads are free. [Current versions and checksums](https://github.com/deadsound/Azimuth-AZ10/releases/tag/downloads) · [Release history](docs/Releases.md)

| Application | Windows x64 | Mac · Apple silicon |
|---|---|---|
| **AZ10 Encoder** | [Installer](https://github.com/deadsound/Azimuth-AZ10/releases/download/downloads/AZ10-Encoder-Windows-x64.msi) · [Portable ZIP](https://github.com/deadsound/Azimuth-AZ10/releases/download/downloads/AZ10-Encoder-Windows-x64.zip) | [Disk image](https://github.com/deadsound/Azimuth-AZ10/releases/download/downloads/AZ10-Encoder-macOS-arm64.dmg) |
| **AZ10 Player** | [Installer](https://github.com/deadsound/Azimuth-AZ10/releases/download/downloads/AZ10-Player-Windows-x64.msi) | [Disk image](https://github.com/deadsound/Azimuth-AZ10/releases/download/downloads/AZ10-Player-macOS-arm64.dmg) |
| **Adobe Importer** | [Installer](https://github.com/deadsound/Azimuth-AZ10/releases/download/downloads/AZ10-Importer-Windows-x64.msi) | [Disk image](https://github.com/deadsound/Azimuth-AZ10/releases/download/downloads/AZ10-Importer-macOS-arm64.dmg) |
| **Adobe Exporter** | [Installer](https://github.com/deadsound/Azimuth-AZ10/releases/download/downloads/AZ10-Exporter-Windows-x64.msi) | [Disk image](https://github.com/deadsound/Azimuth-AZ10/releases/download/downloads/AZ10-Exporter-macOS-arm64.dmg) |

Use **Encoder** to convert video or numbered PNGs and **Player** to play them. In Adobe apps, **Importer** opens AZ10 files and **Exporter** renders them.

- **Windows** · Encoder requires Windows 10 or 11 and .NET Framework 4.8. Player requires a Vulkan-capable GPU.
- **Mac** · Encoder requires macOS 15 or later. Player and the Adobe plug-ins require macOS 27 or later.
- **Adobe** · The plug-ins target Adobe 2027. After Effects on Mac is unverified.

[Encoder setup](docs/Encoder.md) · [Player and Adobe setup](docs/Applications.md) · [Update settings](docs/Applications.md#update-checks) · [SHA-256 checksums](https://github.com/deadsound/Azimuth-AZ10/releases/download/downloads/SHA256SUMS)

The apps are closed source and use [FFmpeg](https://ffmpeg.org/) shared libraries. Find the matching [third-party sources and notices](https://github.com/deadsound/Azimuth-AZ10/releases/tag/downloads) by platform and app.

## Developer SDK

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
- [Use the command-line encoder on Windows or Mac](docs/Encoder-CLI.md) · [PNG sequences](docs/Encoder-CLI.md#png-sequences) · [ProRes 4444 with transparency](docs/Encoder-CLI.md#prores-4444-with-transparency)
- [Build the SDK and make a sample MOV](docs/Getting-Started.md)
- [Compare playback and decoder results](docs/Performance.md)
- [Integrate the C API](https://github.com/deadsound/Azimuth-AZ10--Codec/blob/v1.1.0/docs/Integration.md) · [Vulkan](https://github.com/deadsound/Azimuth-AZ10--Codec/blob/v1.1.0/docs/GPU.md) · [Metal](https://github.com/deadsound/Azimuth-AZ10--Codec/blob/v1.1.0/docs/Metal.md)
- [Read the bitstream specification](https://github.com/deadsound/Azimuth-AZ10--Codec/blob/v1.1.0/docs/Bitstream.md) · [MOV and PCM profile](https://github.com/deadsound/Azimuth-AZ10--Codec/blob/v1.1.0/docs/Container.md)

## Support and licensing

[Report a problem or suggest a feature](https://github.com/deadsound/Azimuth-AZ10/issues/new/choose). Issues are public. Use a synthetic reproduction and remove private file paths, client media and credentials from logs.

The [codec SDK](https://github.com/deadsound/Azimuth-AZ10--Codec/tree/v1.1.0) is available under the [MIT license](https://github.com/deadsound/Azimuth-AZ10--Codec/blob/v1.1.0/LICENSE). [Third-party notices](https://github.com/deadsound/Azimuth-AZ10--Codec/blob/v1.1.0/THIRD_PARTY.md) cover its dependencies. The SDK license applies to the SDK code only. The Encoder, Player, Adobe plug-ins and Azimuth branding are separate.
