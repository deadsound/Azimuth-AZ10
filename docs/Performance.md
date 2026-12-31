# AZ10 performance and validation

[Downloads](../README.md#downloads) · [Test instructions](https://github.com/deadsound/Azimuth-AZ10--Codec/blob/v1.1.0/docs/Validation.md) · [Compatibility](Compatibility.md)

## Standalone Encoder

[Encoder guide](Encoder.md) · [Public Preview 2](https://github.com/deadsound/Azimuth-AZ10/releases/tag/apps-preview-2)

The Encoder measurements below cover **Preview 2**. They predate the [PNG sequence support in Preview 3](Encoder.md#png-sequences). Their export rates apply to the ProRes clips and settings shown.

### Signed build checks

The signed Windows 0.1.0 and Mac 0.3.0 workers converted progressive 3840 × 2160, 60 fps ProRes clips to AZ10 MOV in Rec. 709 SDR. The test timed whole files, including worker startup and finalization. Each output matched the previously verified movie for that platform and setting by SHA-256. The two systems use different hardware and decoders.

| Machine and processing path | Source | AZ10 output | Frames | Export fps |
|---|---|---|---:|---:|
| RTX 3070 Laptop · CPU decode, Vulkan encode | ProRes 422 | 4:2:2 Q10 | 480 | 126.4 |
| RTX 3070 Laptop · CPU decode, Vulkan encode | ProRes 4444 | 4:2:2 Q10 + alpha | 240 | 67.2 |
| RTX 3070 Laptop · CPU decode, Vulkan encode | ProRes 4444 | 4:4:4 Q10 + alpha | 240 | 65.4 |
| M6 Mac mini · VideoToolbox, Metal | ProRes 422 | 4:2:2 Q10 | 480 | 340.0 |
| M6 Mac mini · VideoToolbox, Metal | ProRes 4444 | 4:4:4 Q10 + alpha | 240 | 149.3 |
| M6 Mac mini · VideoToolbox, Metal | ProRes 4444 | 4:4:4 Q9 + alpha | 240 | 149.3 |

These are short tests. An additional cold Windows 4:4:4 run took longer and measured 58.6 fps. The Mac mini had 16 GB of unified memory. Results depend on the content, storage, GPU and background activity. These measurements describe file conversion. Test playback separately.

### ProRes quality on Apple silicon

The same Mac worker also exported seven 4K60 profiles with both software and hardware source decoding. The test compared each finished movie with the same software-decoded ProRes reference on the target color grid. Color PSNR uses a peak of 1,023 and weights the three planes by sample count.

- At Q10, hardware decoding measured 0.005–0.021 dB below CPU decoding. The app defaults to CPU decoding for ProRes to preserve previous output.
- With hardware decoding at Q9, PSNR was 0.71–0.87 dB above the CPU Q10 baseline, and files were 1.0–2.9% larger. This changes both the decoder and the quality setting.
- Four transparent profiles covered 4:2:2 and 4:4:4 in Rec. 709 and Rec. 2020 SDR. All 7,962,624,000 decoded 10-bit alpha values and 768,000 stereo PCM sample frames matched the reference at each setting.

A separate repeated queue on the Mac mini processed 112,320 frames in 607.4 active seconds at Q10. All 208 files matched their expected digests. Batch throughput averaged 184.9 fps. Four individual exports ran below 60 fps, with the slowest at 29.3 fps.

### Installation checks

Fresh GitHub-hosted runners tested the signed packages separately from the GPU measurements. Windows Server 2025 exercised both portable and installed copies, including launch, CPU conversion, repair and uninstall. macOS 26.7.3 verified signatures, notarization tickets and Gatekeeper, opened the disk image, copied the app, launched it, converted a synthetic clip and removed the test copy. The minimum supported OS versions were not all tested.

## SDK 1.1.0 release checks

| Configuration | Test results |
|---|---|
| Windows x64 · CPU | 7 of 7 tests passed. An external C application linked the extracted SDK and verified v5 alpha on both grids. |
| Windows x64 · NVIDIA GeForce RTX 3070 Laptop GPU | 10 of 10 tests passed with hardware encoding required. Native CPU and Vulkan reconstruction matched across 26 layouts. The separate Vulkan alpha test verified 10-bit coverage in 4:2:2 and 4:4:4. |
| Apple silicon · Apple M6 | 7 of 7 core tests passed. Additional Metal readbacks matched the CPU decoder on 12 UHD frames each of v4 4:2:2, v5 4:2:2 and v5 4:4:4. The v5 checks compared 199,065,600 alpha samples in total. |

These tests check decoded samples against the CPU implementation. They measure decoder agreement. The v4 color transform used by both v4 and v5 is lossy.

## Single-layer Premiere playback on Apple silicon

Mac mini with Apple M6 and 16 GB memory, macOS 27.2, Premiere Pro 27.0.1 and the AZ10 importer 0.2.0 preview, build 3. Each 3840 × 2160 timeline played twice. The 30 fps timelines used the same 60 fps sources at normal speed. The Premiere player statistics reported the following total dropped frames across each pair of plays.

| Source | Length per play | 4K30 drops | 4K60 drops |
|---|---:|---:|---:|
| ProRes 422 control | 8 s | 0 | 0 |
| AZ10 v4 4:2:2 · Rec. 709 | 8 s | 0 | 0 |
| AZ10 v5 4:2:2 with alpha · Rec. 709 | 4 s | 0 | 0 |
| AZ10 v5 4:4:4 with alpha · Rec. 2020 | 4 s | 0 | 0 |

These short, muted tests used the host’s normal preview pipeline. Monitor scaling was not recorded. The results do not establish long-duration stability, multistream capacity or audio synchronization.

## Four-layer Windows comparison

This earlier **SDK 1.0** test used an Intel Core i7-12650H and an RTX 3070 Laptop GPU. A media server composited four looping layers into a 3840 × 2160 offscreen output at 60 Hz for 30 seconds after a two-second cue. The opaque clips were played in A, B, A, B order. ProRes 422 used FFmpeg Vulkan decoding. Audio was disabled.

| Format | Mean GPU | Process CPU | Peak RAM | Dropped pictures | Missed refreshes |
|---|---:|---:|---:|---:|---:|
| AZ10 v4 GPU2 | 40.00% | 2.17% | 353.1 MiB | 0 | 0 |
| AZ10 v4 GPU1 | 41.09% | 2.89% | 378.0 MiB | 0 | 0 |
| ProRes 422 | 47.79% | 3.34% | 311.1 MiB | 2 | 0 |

AZ10 used less GPU and CPU time in this run. ProRes had the lower peak memory use. GPU utilization covers the entire board and may include other work. CPU is a percentage of total machine capacity. See [full measurements and test conditions](https://github.com/deadsound/Azimuth-AZ10--Codec/blob/v1.1.0/docs/Validation.md#paced-playback-with-compositing). The Mac and Windows workloads differ, so their results cannot be used to rank the two machines.

## Reproduce on your system

1. [Build with tests](Getting-Started.md#enable-gpu-support). Select the backend and run CTest. Check for skipped GPU tests.
2. For Vulkan, run `build-vulkan/tests/az10_gpu_alpha --bench-motion` for four synthetic moving-texture streams. The benchmark includes GPU completion and excludes demuxing, compositing and display.
3. For Metal, run `build-metal/tests/az10_metal_compare clip.mov 12` on GPU2 media. The utility reads every output sample back to the CPU. Use it for correctness checks, outside timed playback.
4. For real-time testing, measure dropped pictures in the host application. Record the clip duration, sampling grid, alpha, preview resolution, layer count, CPU, GPU, memory and driver versions.
