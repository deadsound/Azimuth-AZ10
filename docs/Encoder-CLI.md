# AZ10 Encoder command line

Use `az10-encode` to convert a movie or a numbered PNG sequence to an AZ10 MOV. The [Windows and Mac downloads](../README.md#downloads) include the command-line encoder and its libraries. Keep the installed folder or app bundle intact.

[Setup](#setup) · [PNG sequences](#png-sequences) · [ProRes 4444](#prores-4444-with-transparency) · [All options](#command-reference) · [Automation](#automation)

## Setup

Choose one setup below. Run the examples in the same PowerShell or Terminal window, from the folder containing your media. Replace the sample filenames with your own. Quote paths with spaces and choose a **new output filename** for each encode. The command refuses to overwrite an existing file.

### Windows installer

Open 64-bit PowerShell. For the default installation, run

```powershell
$az10 = Join-Path $env:ProgramFiles 'Azimuth\AZ10 Encoder\engine\az10-encode.exe'
& $az10 --help
```

### Windows portable ZIP

Extract the entire ZIP. Open PowerShell in the folder containing `AZ10 Encoder.exe` and run

```powershell
$az10 = (Resolve-Path '.\engine\az10-encode.exe').Path
& $az10 --help
```

You can now use `Set-Location` to move to your media folder. The variable holds the full path to the encoder.

### Mac with Apple silicon

Drag AZ10 Encoder to Applications and open it once. In Terminal, run

```sh
az10="/Applications/AZ10 Encoder.app/Contents/Resources/engine/bin/az10-encode"
"$az10" --help
```

If you installed the app elsewhere, change the part of the path before `/Contents`.

## Convert a movie with the defaults

For 4:2:2 at Q10 with automatic alpha and PCM audio handling, run the command for your platform.

| Shell | Command |
|---|---|
| Windows PowerShell | `& $az10 encode "Input.mov" "Output.mov"` |
| Mac Terminal | `"$az10" encode "Input.mov" "Output.mov"` |

## PNG sequences

These examples encode an 8-bit RGBA logo at **60 fps in 4:4:4** and a 16-bit RGBA title at **59.94 fps in 4:2:2**. Both require straight alpha. Encoder reads the bit depth from each PNG. Run the lines for the sequence you have.

**Windows · PowerShell**

```powershell
& $az10 probe --png-fps 60 "Logo_0001.png"
& $az10 encode --png-fps 60 --sampling 444 --alpha keep "Logo_0001.png" "Logo_60.mov"
& $az10 encode --png-fps 60000/1001 --sampling 422 --alpha keep "Title_0001.png" "Title_5994.mov"
```

**Mac · Terminal**

```sh
"$az10" probe --png-fps 60 "Logo_0001.png"
"$az10" encode --png-fps 60 --sampling 444 --alpha keep "Logo_0001.png" "Logo_60.mov"
"$az10" encode --png-fps 60000/1001 --sampling 422 --alpha keep "Title_0001.png" "Title_5994.mov"
```

- Pass an **actual filename**. Any numbered frame selects all matching siblings in that folder, starting at the lowest number. For example, `Logo_0042.png` also includes `Logo_0001.png` if present. Check `first_file`, `frames` and `duration` in the probe before encoding.
- Keep the same filename prefix, dimensions and color metadata. Number frames consecutively. Gaps and duplicate numbers fail the job. Export animated PNGs as individual files. A PNG without a trailing number makes a one-frame MOV.
- Each PNG becomes one video frame. The result is silent. At 60 fps, 120 images play for two seconds. Without `--png-fps` the same images play for four seconds.
- PNG decoding runs on the CPU. Leave `--encoder auto` enabled for GPU acceleration where supported. Untagged PNGs default to sRGB with Rec. 709 primaries.

## ProRes 4444 with transparency

For titles, logos and fine colored edges, start with **4:4:4 and `--alpha keep`**. The first command checks the input for an alpha channel. The second preserves the movie's frame rate, encodes color at Q10 and converts any audio tracks to 24-bit PCM. The last checks the finished MOV.

**Windows · PowerShell**

```powershell
& $az10 probe "Lower Third.mov"
& $az10 encode --sampling 444 --quality 10 --alpha keep --pcm 24 "Lower Third.mov" "Lower Third_AZ10.mov"
& $az10 probe "Lower Third_AZ10.mov"
```

**Mac · Terminal**

```sh
"$az10" probe "Lower Third.mov"
"$az10" encode --sampling 444 --quality 10 --alpha keep --pcm 24 "Lower Third.mov" "Lower Third_AZ10.mov"
"$az10" probe "Lower Third_AZ10.mov"
```

Look for `"codec":"az10"` and `"alpha":true` in the output probe. Compare `frames`, `rate_num`, `rate_den` and `audio_tracks` with the source. An alpha channel can be entirely opaque. Check the edges over a checkerboard in [AZ10 Player](Applications.md) to confirm the artwork looks right.

### Choosing alpha and color settings

- **Keep transparency.** Supply straight (unpremultiplied) color. Convert premultiplied artwork to straight alpha first. `--alpha keep` fails if the input has no alpha channel. A ProRes 4444 filename or profile alone does not guarantee a matte.
- **Choose the color grid.** `--sampling 422` halves horizontal chroma resolution. Both `422` and `444` keep a full-resolution matte. AZ10 v5 stores all 1,024 alpha levels losslessly after conversion to 10 bits. Higher-precision alpha is rounded to 10 bits. Q controls color compression only.
- **Match a show.** `--color auto` follows supported SDR source primaries. Use `--color 709` or `--color 2020` for an explicit SDR conversion. Prepare HDR, interlaced, rotated or variable-frame-rate material as progressive, constant-frame-rate SDR before encoding.

### GPU examples

Source decoding and AZ10 encoding are separate choices. The following commands produce a **4:2:2 Rec. 2020 SDR** movie with alpha. They require compatible hardware. For automatic fallback, omit `--source-decoder` and `--encoder`.

**Windows · CPU ProRes decoding and Vulkan encoding**

```powershell
& $az10 encode --source-decoder cpu --encoder vulkan --sampling 422 --color 2020 --alpha keep --json "Lower Third.mov" "Lower Third_422.mov"
```

**Mac · VideoToolbox ProRes decoding and Metal encoding**

```sh
"$az10" encode --source-decoder videotoolbox --encoder metal --sampling 422 --color 2020 --alpha keep --json "Lower Third.mov" "Lower Third_422.mov"
```

Both platforms default to CPU decoding for ProRes. VideoToolbox can round some color samples differently. Use `--source-decoder cpu` on Mac when matching the software decode. You can still use Metal for encoding.

## Command reference

In this reference, substitute `& $az10` in PowerShell or `"$az10"` in Terminal for `az10-encode`. Brackets mark optional arguments. Put options before the input and output paths. Supply each option once, with a space before its value.

```text
az10-encode --help
az10-encode --version
az10-encode probe [--png-fps RATE] INPUT
az10-encode encode [OPTIONS] INPUT OUTPUT.mov
```

`-h` and `--help` print usage. `--version` reports the command-line encoder and SDK versions. The desktop app has its own version number. `probe` prints one JSON object without encoding. Its only option is `--png-fps`.

### Video and audio

| Encode option | Default | Values and behavior |
|---|---|---|
| `--png-fps RATE` | `30` for PNGs | PNG only. Use `24`, `25`, `30`, `50`, `60` or the fractional rates below. Movies retain their source rate. |
| `--sampling GRID` | `422` | `422` for 4:2:2 or `444` for 4:4:4. |
| `--quality Q` | `10` | Integer from `2` through `24`. Lower values retain more color detail and generally increase file size. |
| `--alpha MODE` | `auto` | `auto` preserves detected alpha. `keep` requires it. `off` drops it without compositing onto a background. Opaque output normally uses v4 and transparent output uses v5. |
| `--color SPACE` | `auto` | `auto` follows the source. `709` and `2020` convert to the requested SDR color space. |
| `--pcm MODE` | `auto` | `auto` copies supported PCM and converts other supported audio to 24-bit PCM. `16` or `24` converts all audio tracks to that bit depth. `off` omits audio. |
| `--lossless` | Off | CPU-only AZ10 v3. Preserves the native grid and exact decoded 10-bit samples. Overrides sampling and quality. See restrictions below. |

| Fractional PNG rate | Exact value | Also accepted |
|---|---|---|
| 23.976 fps | `24000/1001` | `23.976` |
| 29.97 fps | `30000/1001` | `29.97` |
| 59.94 fps | `60000/1001` | `59.94` |

**Lossless v3** requires an opaque, little-endian planar 10-bit source in YUV 4:2:0, 4:2:2, 4:4:4 or full-range GBR. Keep the source color space. PNGs, sources with an alpha channel, forced hardware modes and GPU selection are unsupported. For lossless 10-bit alpha, use `--alpha keep` with normal v5 encoding.

### Processing and reporting

| Encode option | Default | Values and behavior |
|---|---|---|
| `--encoder MODE` | `auto` | `auto` tries GPU encoding for eligible 1080p and larger frames with CPU fallback. `cpu` forces software. `vulkan` requires a compatible Windows GPU and `metal` requires a compatible Mac GPU. |
| `--source-decoder MODE` | `auto` | `auto` can accelerate eligible video. `cpu` forces software. `cuda` requires NVIDIA hardware decoding on Windows. `videotoolbox` requires Apple hardware decoding on Mac. |
| `--device NAME_OR_INDEX` | Automatic | Select the encoding GPU by a case-insensitive name fragment or zero-based index. On Mac use `0` or a name matching the default Metal device. This does not select the source decoder. Omit with `--encoder cpu`. |
| `--threads N` | `0` | `0` selects an automatic worker count. `1` through `64` set the worker limit. Decoder and driver threads are separate. |
| `--memory-mib N` | `1536` | `64` through `65536` MiB. Guides how many frames to process concurrently. Total process memory can exceed this budget. |
| `--json` | Off | Write one UTF-8 JSON object per line to standard output. Human-readable diagnostics go to standard error. |
| `--cancel-file PATH` | Unset | Request cancellation when the named file exists. Use a unique, initially absent path for each job. |

Hardware source decoding can handle supported 4:2:0 H.264 (8-bit), HEVC and AV1 (8-bit or 10-bit). Availability depends on the device. On Mac, explicitly selecting `videotoolbox` also enables compatible ProRes 422 and 4444 inputs. For PNGs use `auto` or `cpu` for the source decoder.

## Automation

A single `encode` call processes one movie or one image sequence. For a folder of jobs, call it once per movie or **once per sequence**. Passing every PNG separately would encode the same sequence repeatedly.

With `--json`, read `progress` events until `done` or `error`. Keep standard error separate. On success, require `done`, exit code `0` and the completed file. Use `backend`, `gpu_frames`, `source_decoder` and `source_hw_frames` to see which stages used hardware. The `fallback` field explains automatic retries. The reported encode `fps` measures throughput. Use `probe` to check the movie's playback rate.

An `error` event includes a `message`. The encoder returns `1` on failure or cancellation through `--cancel-file`, `2` when run without arguments and `130` when it handles an interrupt. To stop an encode, press Ctrl+C or create the file specified by `--cancel-file`. Remove that marker after the process exits. An orderly cancellation cleans up the partial movie.

### Windows batch worker

For applications that keep an encoder process open, launch `az10-encode.exe --batch` or `az10-encode.exe --batch-warm`. The latter also prepares Vulkan before the first job. These modes read a binary stream on standard input.

1. Send one request at a time. Start with `encode`, followed by the usual options, input and output. Encode up to 64 nonempty arguments as UTF-8, separated by single NUL bytes with no trailing NUL.
2. Prefix the payload with its byte length as a four-byte unsigned little-endian integer. The maximum payload is 256 KiB.
3. Read the JSON response through `done` or `error` before sending another job. JSON is automatic. Check every result because the worker can continue after a job fails.
4. Close standard input after the last result and wait for the worker to exit. On Mac use a separate `encode` invocation per job.
