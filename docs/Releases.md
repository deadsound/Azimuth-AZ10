# AZ10 release notes

[Current downloads](https://github.com/deadsound/Azimuth-AZ10/releases/tag/downloads) · [Get started](Getting-Started.md) · [Compatibility](Compatibility.md)

## AZ10 Public Preview 4

[Preview 4 downloads](https://github.com/deadsound/Azimuth-AZ10/releases/tag/apps-preview-4) · [Checksums](https://github.com/deadsound/Azimuth-AZ10/releases/download/apps-preview-4/SHA256SUMS) · [Encoder guide](Encoder.md) · [Player and Adobe guide](Applications.md)

- **Windows Encoder 0.2.1 and Mac Encoder 0.4.1 Build 8** convert NotchLC files. Earlier versions stopped with "Color metadata changed mid-stream".
- **Full-range sources** that keep their sampling (4:2:2 to 4:2:2 or 4:4:4 to 4:4:4) now convert with the right contrast. Earlier Encoders wrote full-range values marked as video range. Convert affected clips again.
- **Mac Player 0.8.2 Build 11** and the **Adobe Exporter** (Windows 1.8.1, Mac 1.1.1 Build 4) tell you when a newer version is out. [You control downloads and installation](Applications.md#update-checks).
- **These installers replace an earlier version.** There is no need to remove it first.

Windows Player 1.6.1 and the Adobe Importers (Windows 0.2.1, Mac 0.2.0) are unchanged. The codec SDK remains at 1.1.0.

## AZ10 Public Preview 3

[Preview 3 downloads](https://github.com/deadsound/Azimuth-AZ10/releases/tag/apps-preview-3) · [Checksums](https://github.com/deadsound/Azimuth-AZ10/releases/download/apps-preview-3/SHA256SUMS) · [Encoder guide](Encoder.md) · [Player guide](Applications.md)

- **Windows Encoder 0.2.0 and Mac Encoder 0.4.0 Build 7** group numbered 8-bit and 16-bit PNGs into a single movie. Select a [frame rate](Encoder.md#png-sequences) from 23.976 to 60 fps. Choose 4:2:2 or 4:4:4 with full-resolution 10-bit straight alpha.
- **Windows Encoder** offers an optional desktop shortcut for all users during MSI installation.
- **Mac Encoder** shows progress while saving to exFAT drives such as the Samsung T5. Leave room for two copies until the save finishes.
- **Windows Player 1.6.1** fixes opening files directly from network shares using UNC paths.
- All three apps [check for updates](Applications.md#update-checks) daily by default. You control downloads and installation.

Mac Player and the Adobe plug-ins remain at their Preview 1 versions. The codec SDK remains at 1.1.0.

## AZ10 Public Preview 2

[Preview 2 archive](https://github.com/deadsound/Azimuth-AZ10/releases/tag/apps-preview-2) · [Setup and presets](Encoder.md) · [Measurements](Performance.md#standalone-encoder)

- **Windows 0.1.0** ships as an MSI or a portable ZIP. Both include the same signed executables, Vulkan acceleration and CPU fallback.
- **Mac 0.3.0** ships as a signed, notarized disk image for Apple silicon. Metal accelerates AZ10 encoding. Choose Hardware · VideoToolbox to accelerate supported ProRes 422 and 4444 sources.
- Both free, closed-source apps support folder queues, Rec. 709 and Rec. 2020 SDR, PCM audio, 4:2:2 and 4:4:4 color, and full-resolution 10-bit straight alpha.

The Player and Adobe plug-ins remain available in Preview 1. The SDK stays at 1.1.0.

## AZ10 Public Preview 1

[Public Preview 1](https://github.com/deadsound/Azimuth-AZ10/releases/tag/apps-preview-1) includes separate signed installers for the Player, Adobe importer and exporter. See the [application guide](Applications.md) for tested versions, third-party sources and installation instructions.

## SDK 1.1.0

[Release assets and checksums](https://github.com/deadsound/Azimuth-AZ10--Codec/releases/tag/v1.1.0) · [Source at this version](https://github.com/deadsound/Azimuth-AZ10--Codec/tree/v1.1.0)

- **AZ10 v5** adds adaptive, lossless 10-bit straight alpha with 4:2:2 or 4:4:4 color. Each v5 packet wraps the original v4 color packet and an independent matte.
- **Native Metal decoding** returns Y and UV textures for opaque v4 GPU2 and adds a full-resolution alpha texture for v5 GPU2. Both paths support 4:2:2 and 4:4:4.
- **Vulkan decoding** supports transparent frames through the alpha-aware API. The Vulkan encoder option accelerates the forward transform.
- **Examples and tests** cover MOV with 24-bit PCM, both alpha profiles, legacy vectors and native GPU output comparisons.

### Upgrading from 1.0

The normal encoder still produces v4 by default. To add transparency, call `az10_encode_alpha` with a GPU2 configuration. Use `az10_decode_alpha` or `az10_gpu_decode_alpha` to read both older and v5 material. Legacy decode calls reject v5. Keep CPU fallback available for GPU1 pictures on Metal.

Applications that require the new calls can use `find_package(AZ10 1.1 CONFIG REQUIRED COMPONENTS codec)`. Keep the runtime libraries compatible with your build.
