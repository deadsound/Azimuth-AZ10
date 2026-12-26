# AZ10 Encoder

Turn a folder of footage, titles or overlays into 10-bit AZ10 MOV files. Encoder is a free, closed-source desktop app for Windows and Apple silicon. It works independently of Adobe software. To play the results, use [AZ10 Player](Applications.md) or another AZ10-compatible application.

| Platform | Download | Requirements |
|---|---|---|
| Windows x64 | [0.1.0 · Installer](https://github.com/deadsound/Azimuth-AZ10/releases/download/apps-preview-2/AZ10-Encoder-0.1.0-Windows-x64.msi) (57.0 MB) · [Portable ZIP](https://github.com/deadsound/Azimuth-AZ10/releases/download/apps-preview-2/AZ10-Encoder-0.1.0-Windows-x64.zip) (58.5 MB) | Windows 10 or 11 · .NET Framework 4.8 |
| Apple silicon | [0.3.0 · Disk image](https://github.com/deadsound/Azimuth-AZ10/releases/download/apps-preview-2/AZ10-Encoder-0.3.0-macOS-arm64.dmg) (12.8 MB) | macOS 15 or later |

## Install and remove

- **Windows x64** · Use Windows 10 or 11 with .NET Framework 4.8. For a shared installation, run the MSI and open AZ10 Encoder from the Start menu. Uninstall through Windows Settings → Apps. For portable use, extract the **entire ZIP** to a local folder and launch `AZ10 Encoder.exe`. Keep the engine folder alongside it. Quit the app before removing the extracted folder.
- **Apple silicon** · The app targets macOS 15 and later. Open the DMG, drag AZ10 Encoder to Applications, eject the image and launch the copy in Applications. To remove it, quit the app and move that copy to the Trash. The Mac Player and Adobe plug-ins have separate system requirements.

Use the [checksums](https://github.com/deadsound/Azimuth-AZ10/releases/download/apps-preview-2/SHA256SUMS) to verify your download. Run `Get-FileHash -Algorithm SHA256 .\AZ10-Encoder-0.1.0-Windows-x64.msi` in PowerShell or `shasum -a 256 AZ10-Encoder-0.3.0-macOS-arm64.dmg` in Terminal, substituting the file you chose.

## First batch

1. Drop clips into the queue or choose **Add folder** to include subfolders. All queued clips share the current output settings.
2. Select **Standard** for most footage. Choose **High quality** for 4:4:4 or **Graphics with alpha** when every item must have transparency.
3. Choose **Browse** to set an output folder. Otherwise each export goes beside its original.
4. Choose **Start queue**. Check a finished item with **Show file**. The app adds `_AZ10.mov` and numbers new files if a name is already taken.
5. Open a short export on the target system. Check motion, highlights, audio sync and transparent edges against light and dark backgrounds before converting an entire show.

**Finish this file** pauses at the next file boundary. **Stop** interrupts the current job. Resume restarts that file. A failed clip can be retried independently. **Report** saves a CSV with timings, sizes and device details. Remove paths and private filenames before sharing a report.

| Windows x64 | Apple silicon |
|---|---|
| [![AZ10 Encoder on Windows x64](../assets/encoder-windows.png)](../assets/encoder-windows.png) | [![AZ10 Encoder on Apple silicon](../assets/encoder-mac.png)](../assets/encoder-mac.png) |

## Choose an output

| Material | Suggested settings | What is preserved |
|---|---|---|
| Camera footage | Standard · 4:2:2 · Q10 | Source dimensions and constant frame rate |
| Graphics and fine colored edges | High quality · 4:4:4 · Q10 | Full horizontal and vertical color resolution |
| Transparent titles | Graphics with alpha · 4:4:4 | Full-resolution 10-bit straight alpha |
| Opaque, supported 10-bit planar sources | Lossless · Native 10-bit | Decoded samples on their original grid, using the CPU |

Smaller Q numbers keep more detail and generally increase file size. AZ10 v4 and v5 compress color with a lossy transform. With straight transparency, v5 stores coverage losslessly **at 10-bit precision** even in 4:2:2. Higher-precision input alpha is converted to 10 bits. Discarding alpha removes the matte without compositing it onto a background.

Use **Match source** for supported SDR sources or choose an explicit Rec. 709 or Rec. 2020 SDR conversion. Prepare HDR, ACES, premultiplied alpha, rotated, interlaced and variable-frame-rate material before encoding. Auto PCM copies supported PCM or converts other supported audio to 24-bit PCM. Check ancillary and subtitle tracks separately.

## Acceleration

| Platform | Source decoding | AZ10 encoding |
|---|---|---|
| Windows | Compatible NVIDIA hardware can decode supported 4:2:0 H.264, HEVC and AV1. ProRes and HAP use CPU decoding. | Automatic prefers Vulkan with a CPU fallback. Select GPU to require Vulkan. |
| Apple silicon | Auto uses the CPU for ProRes and can accelerate supported H.264, HEVC and AV1. Choose **Hardware · VideoToolbox** for compatible ProRes 422 and 4444. | Auto prefers Metal. Select **GPU · Metal** to require it. |

On Mac, Hardware requires a supported source decoder for every frame. For a mixed queue, Auto is usually safer. VideoToolbox can round ProRes color samples differently from software decoding. For repeatable results with earlier ProRes jobs, select CPU and keep the other settings unchanged. For additional detail, try Q9 and check the file size. See the [encoder measurements](Performance.md#standalone-encoder).

Use the desktop version in About or the package name when reporting a problem. The bundled command-line worker has its own 0.1.0 interface version.

## Third-party software

AZ10 Encoder is free to use and closed source. It uses shared [FFmpeg](https://ffmpeg.org/) libraries under the GNU Lesser General Public License, [version 3 or later on Windows](https://www.gnu.org/licenses/lgpl-3.0.html) and [version 2.1 or later on macOS](https://www.gnu.org/licenses/old-licenses/lgpl-2.1.html). The platform archives include third-party source, notices and build instructions. The bundled dependencies retain their own licenses.

- [Windows library sources](https://github.com/deadsound/Azimuth-AZ10/releases/download/apps-preview-2/AZ10-Windows-Third-Party-Sources.zip) (961.3 MB)
- [Mac library sources](https://github.com/deadsound/Azimuth-AZ10/releases/download/apps-preview-2/AZ10-Mac-Third-Party.zip) (89.0 MB)

The open-source [AZ10 codec SDK](https://github.com/deadsound/Azimuth-AZ10--Codec) has a separate MIT license.
