# Get started with AZ10

[Downloads](../README.md#downloads) · [Compatibility](Compatibility.md) · [SDK reference](https://github.com/deadsound/Azimuth-AZ10--Codec/tree/v1.1.0)

## If you make video or graphics

Use [AZ10 Encoder](Encoder.md) to convert a file or folder without Adobe. Choose **Standard** for a first test, start the queue and open the resulting MOV in [AZ10 Player](Applications.md). For batch conversion, see the [output settings](Encoder.md#choose-an-output).

Check that the destination application can read AZ10 before delivering a show file. A QuickTime MOV can contain many codecs. An application may recognize the file and play its PCM audio without being able to decode AZ10 video.

- **Footage without transparency** — Start with v4 GPU2. Keep 4:2:2 material in 4:2:2 unless your workflow calls for a different grid.
- **Logos, titles and overlays** — Use v5 with straight alpha. Choose 4:4:4 for fine colored edges. With 4:2:2, color resolution is reduced horizontally, while the alpha plane stays full resolution.
- **Before a show** — Confirm frame rate, color tags and audio timing on the target machine. Scrub, loop and composite transparent edges over both light and dark backgrounds.

For playback, import or export, [download the free Player and Adobe plug-ins](Applications.md). The SDK is for developers integrating AZ10 into software. Installing it alone does not add AZ10 support to Premiere Pro, After Effects, Media Encoder or your system player.

## If you build software

Choose the [1.1.0 release](https://github.com/deadsound/Azimuth-AZ10--Codec/releases/tag/v1.1.0) for a matching SDK package, or build from source for the examples and tests. Use a toolchain compatible with the selected library. For example, a Windows MinGW-w64 archive expects a matching MinGW-w64 toolchain.

### Build the CPU SDK and run its tests

Install CMake 3.24 or newer, Ninja, C and C++20 compilers, pkg-config, and the development libraries for FFmpeg (`libavformat`, `libavcodec`, `libavutil`) and Zstandard 1.4 or newer. LZ4 source is included. Ensure pkg-config can find the libraries and that the runtime loader can find their shared binaries.

From a shell configured for your compiler, download and extract the [source ZIP](https://github.com/deadsound/Azimuth-AZ10--Codec/archive/refs/tags/v1.1.0.zip) and run these commands from the directory containing `CMakeLists.txt`.

```sh
cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release
cmake --build build --parallel
ctest --test-dir build --output-on-failure
cmake --install build --prefix ./install
```

### Make a sample MOV

Run the example from the same source directory. Each command writes a new file, reopens it and verifies the video packets, timing and PCM data. The two alpha tests also verify every decoded matte value. Choose fresh filenames on each run.

```sh
./build/az10_mov footage.mov
./build/az10_mov overlay.mov --alpha422
./build/az10_mov title.mov --alpha444
```

On Windows, use `.\build\az10_mov.exe` in PowerShell. Each file contains one second of 640 × 360 synthetic video at 60 fps and 48 kHz stereo 24-bit PCM. Look for **60 verified frames and 48,000 stereo PCM sample frames**. The [MOV example](https://github.com/deadsound/Azimuth-AZ10--Codec/blob/v1.1.0/examples/mov.cpp) generates its own test patterns. To convert existing footage, your application needs to decode the source and supply its planes to AZ10.

### Link an application

Set `CMAKE_PREFIX_PATH` to the absolute path of the install prefix or the unpacked SDK prefix containing the AZ10 CMake package. Keep the development dependencies visible to pkg-config. For an existing CMake project with C and C++ enabled and a target named `my_player`, add the following lines.

```cmake
find_package(AZ10 1.1 CONFIG REQUIRED COMPONENTS codec)
target_link_libraries(my_player PRIVATE AZ10::codec)
```

Include `<az10/az10.h>`. If the application only compiles C sources, use the C++ linker for the static library. The [integration guide](https://github.com/deadsound/Azimuth-AZ10--Codec/blob/v1.1.0/docs/Integration.md) covers plane layout, packet ownership and alpha-aware calls.

### Enable GPU support

Use a fresh build directory for each configuration. Replace `build` with that directory in the build, test and install commands above.

**Vulkan** requires a Vulkan SDK. The encoder uses `glslangValidator` and the decoder requires libplacebo 6.338 or newer. The two options can be selected independently.

```sh
cmake -S . -B build-vulkan -G Ninja -DCMAKE_BUILD_TYPE=Release -DAZ10_VULKAN_ENCODE=ON -DAZ10_VULKAN_DECODE=ON
```

Add `-DAZ10_TEST_VULKAN_ENCODE=ON` to require hardware encoding in the tests. Check CTest for skipped decoder tests if no usable Vulkan device is available.

**Metal** on Apple silicon requires the macOS SDK and an Objective-C++ compiler. Use the native decoder independently of Vulkan.

```sh
cmake -S . -B build-metal -G Ninja -DCMAKE_BUILD_TYPE=Release -DAZ10_METAL_DECODE=ON
```

See [backend coverage and fallback](Compatibility.md#decoder-support) before choosing a playback path. The MOV example uses the CPU even in GPU-enabled builds.
