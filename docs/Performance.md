# AZ10 performance and validation

[Downloads](../README.md#downloads) · [Test instructions](https://github.com/deadsound/Azimuth-AZ10--Codec/blob/v1.1.0/docs/Validation.md) · [Compatibility](Compatibility.md)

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
