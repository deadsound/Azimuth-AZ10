# AZ10 compatibility

[Get started](Getting-Started.md) · [SDK 1.1.0](https://github.com/deadsound/Azimuth-AZ10--Codec/releases/tag/v1.1.0) · [Bitstream specification](https://github.com/deadsound/Azimuth-AZ10--Codec/blob/v1.1.0/docs/Bitstream.md)

**SDK 1.1.0** identifies the software release. **v1 through v5** identify the encoded video formats. Upgrade any v4-only reader before sending it a v5 file, even when all frames appear opaque.

## Choose a video format

| Format | Color | Transparency | Best use |
|---|---|---|---|
| v5 | 10-bit YCbCr 4:2:2 or 4:4:4, lossy | Lossless 10-bit straight alpha | Overlays, titles and motion graphics |
| v4 GPU2 | 10-bit RGB or YCbCr 4:4:4, 4:2:2 or 4:2:0, lossy | Opaque | Default output for playback |
| v4 GPU1 or Zstandard | Same sampling and quantization as v4 GPU2 | Opaque | Alternative coefficient storage |
| v3 | Lossless 10-bit RGB or YCbCr 4:4:4, 4:2:2 or 4:2:0 | Opaque | Exact preservation of the supplied sample grid |
| v1, v2 | Lossless 10-bit RGB | Opaque | Earlier AZ10 workflows |

GPU1 and GPU2 describe packet layouts. Both can be read on the CPU. A GPU2 encoder may store individual pictures in the GPU1 layout when that is more compact. Inspect each picture when selecting a decoder.

## Decoder support

| Public SDK path | Supported input | Output |
|---|---|---|
| [CPU](https://github.com/deadsound/Azimuth-AZ10--Codec/blob/v1.1.0/docs/Integration.md) · `AZ10::codec` | v1–v5 via `az10_decode_alpha` | Native 10-bit planar samples and optional straight alpha |
| [Vulkan](https://github.com/deadsound/Azimuth-AZ10--Codec/blob/v1.1.0/docs/GPU.md) · `AZ10::gpu` | v1–v5 via `az10_gpu_decode_alpha` on compatible devices | Borrowed libplacebo textures and optional alpha texture |
| [Metal](https://github.com/deadsound/Azimuth-AZ10--Codec/blob/v1.1.0/docs/Metal.md) · `AZ10::metal` | v4 and v5 GPU2 YCbCr 4:2:2 or 4:4:4 via `az10_metal_decode` | Borrowed Metal luma and chroma textures. Alpha is `nil` for v4 and full resolution for v5 |

On Windows x64, use the CPU or Vulkan configuration. On Apple silicon, use the CPU or native Metal configuration. Choose a build with the required components. GPU support depends on the device, memory and driver.

Keep a CPU path available for valid packets a selected GPU backend cannot handle. In particular, a GPU1 picture within a GPU2 track needs a fallback on Metal. Reject corrupt samples. Use the alpha-aware CPU and Vulkan entry points for both opaque and transparent tracks. The older `az10_decode` and `az10_gpu_decode` calls reject v5.

The Vulkan encoding option accelerates the forward color transform. Packing, entropy coding, indexing and lossless alpha encoding run on the CPU. The Metal component provides decoding only.

## Preserve color and transparency

1. Supply 10-bit values in the low ten bits of little-endian 16-bit words. Unpack formats such as v210 and high-aligned P010 first.
2. Set the range, matrix, chroma location, primaries and transfer characteristics to match the actual media. The SDK initializes color metadata for BT.709. Changing tags alone cannot convert BT.709 pixels to BT.2020.
3. To write v5, configure a v4 GPU2 encoder for 4:2:2 or 4:4:4 and call `az10_encode_alpha` on **every frame**. Supply straight color and a full-size matte with 0 for transparent and 1023 for opaque. Never apply a color transfer curve or video-range scaling to alpha.
4. Keep high-depth surfaces through compositing when all 1,024 alpha values matter. An 8-bit preview can show only 256 coverage levels.

## Exchange MOV files

The [AZ10 MOV profile](https://github.com/deadsound/Azimuth-AZ10--Codec/blob/v1.1.0/docs/Container.md) uses the `AZ10` video sample entry, progressive constant-rate video, fixed visible dimensions and one independently decodable picture per sample. Each v5 picture includes both color and alpha. Separate PCM tracks can carry signed 16-, 24- or 32-bit integer audio or 32-bit float audio.

An application handles MOV demuxing, audio, playback timing, color conversion and presentation. A generic MOV reader may report an unknown video codec even when it can read the track metadata. Installing the developer SDK does not register a system-wide decoder.

## Application availability

Use [AZ10 Encoder](Encoder.md) for standalone conversion on Windows x64 or Apple silicon. The Mac Encoder targets macOS 15 or later. See [AZ10 Player and Adobe plug-ins](Applications.md) for application downloads, tested Adobe hosts, system requirements and known limits. The developer libraries and the closed-source applications ship separately.
