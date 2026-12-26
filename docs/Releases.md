# AZ10 release notes

[Downloads](../README.md#downloads) · [Get started](Getting-Started.md) · [Compatibility](Compatibility.md)

## AZ10 Public Preview 2

[Download Encoder](https://github.com/deadsound/Azimuth-AZ10/releases/tag/apps-preview-2) · [Setup and presets](Encoder.md) · [Measurements](Performance.md#standalone-encoder)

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
