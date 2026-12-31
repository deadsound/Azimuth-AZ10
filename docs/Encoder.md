# AZ10 Encoder

Turn footage, numbered PNG sequences or folders of overlays into 10-bit AZ10 MOV files. Encoder is a free, closed-source desktop app for Windows and Apple silicon. It works independently of Adobe software. To play the results, use [AZ10 Player](Applications.md) or another AZ10-compatible application.

| Platform | Download | Requirements |
|---|---|---|
| Windows x64 | [0.2.0 · Installer](https://github.com/deadsound/Azimuth-AZ10/releases/download/apps-preview-3/AZ10-Encoder-0.2.0-Windows-x64.msi) · [Portable ZIP](https://github.com/deadsound/Azimuth-AZ10/releases/download/apps-preview-3/AZ10-Encoder-0.2.0-Windows-x64.zip) | Windows 10 or 11 · .NET Framework 4.8 |
| Apple silicon | [0.4.0 · Build 7 · Disk image](https://github.com/deadsound/Azimuth-AZ10/releases/download/apps-preview-3/AZ10-Encoder-0.4.0-macOS-arm64.dmg) | macOS 15 or later |

## Install and remove

- **Windows installer** · Quit Encoder. Remove an earlier MSI installation under **Settings → Apps → Installed apps**, then run the new MSI. The Start menu entry is automatic. Select **Create a desktop shortcut for all users** for a shared desktop icon. The box is clear by default. Uninstalling removes both managed shortcuts.
- **Windows portable** · Extract the entire ZIP to a local folder. Open `AZ10 Encoder.exe` and keep the engine folder beside it. Quit the app before removing the extracted folder. The ZIP creates no shortcuts.

- **Apple silicon** · The app targets macOS 15 and later. Open the DMG, drag AZ10 Encoder to Applications, eject the image and launch the copy in Applications. To remove it, quit the app and move that copy to the Trash. The Mac Player and Adobe plug-ins have separate system requirements.

Use the [checksums](https://github.com/deadsound/Azimuth-AZ10/releases/download/apps-preview-3/SHA256SUMS) to verify your download. Run `Get-FileHash -Algorithm SHA256 .\AZ10-Encoder-0.2.0-Windows-x64.msi` in PowerShell or `shasum -a 256 AZ10-Encoder-0.4.0-macOS-arm64.dmg` in Terminal, substituting the file you chose.

Both Encoders check for updates daily by default. You choose whether to download and install a newer version. [Manage update checks](Applications.md#update-checks)

## First batch

1. Drop clips or PNGs into the queue, or choose **Add folder** to include subfolders. All queued clips share the current output settings.
2. Select **Standard** for most footage. Choose **High quality** for 4:4:4 or **Graphics with alpha** when every item must have transparency.
3. Choose **Browse** to set an output folder. The app remembers this destination. Use **Reset** to save beside each source.
4. Choose **Start queue**. Check a finished item with **Show file**. The app adds `_AZ10.mov` and numbers new files if a name is already taken.
5. Open a short export on the target system. Check motion, highlights, audio sync and transparent edges against light and dark backgrounds before converting an entire show.

**Finish this file** pauses at the next file boundary. **Stop** interrupts the current job. Resume restarts that file. A failed clip can be retried independently. **Report** saves a CSV with timings, sizes and device details. Remove paths and private filenames before sharing a report.

### Saving to an external drive on Mac

For an exFAT drive such as a Samsung T5, allow space for **two copies of the movie** during the final save. Encoder copies the finished movie to its destination and shows progress. Wait for **Queue complete** before opening the file or ejecting the drive. If you stop during the copy, **Resume queue** restarts that item and keeps completed movies.

### Encoder windows in Preview 2

| Windows x64 | Apple silicon |
|---|---|
| [![AZ10 Encoder on Windows x64](../assets/encoder-windows.png)](../assets/encoder-windows.png) | [![AZ10 Encoder on Apple silicon](../assets/encoder-mac.png)](../assets/encoder-mac.png) |

## PNG sequences

1. Finish rendering the sequence into one folder. Use 8-bit or 16-bit PNGs with matching dimensions and color metadata. Use straight alpha for transparency.
2. Drop one numbered frame or the folder into Encoder. Selecting `Title_0103.png` loads the whole `Title_` sequence in that folder, starting with its lowest number. Encoder groups matching names by the final digits before `.png`. The output is `Title_AZ10.mov`.
3. In **Output settings**, select **PNG frame rate**. Choose 23.976, 24, 25, 29.97, **30** (default), 50, 59.94 or 60 fps. The three fractional choices use 24000/1001, 30000/1001 and 60000/1001 fps respectively. The setting applies to all waiting PNG sequences. Video clips keep their original rate.
4. Use **Standard** for 4:2:2 or **High quality** for 4:4:4. Choose **Preserve if present** to keep optional transparency. **Graphics with alpha** starts at 4:4:4 and requires an alpha channel. Both sampling modes retain a full-resolution, 10-bit matte. The **Lossless** preset requires a supported video source.

Every PNG becomes one frame of a silent movie. For example, 120 frames play for 4 seconds at 30 fps or 2 seconds at 60 fps. A still with no number produces a one-frame movie. Export animated PNGs as separate files first.

Use consecutive frame numbers with no duplicates. If a frame is missing or changes after scanning, fix the sequence and choose **Retry**. Give each sequence its own filename prefix or folder.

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

For PNG sequences, the CPU decodes the images. Vulkan on Windows and Metal on Apple silicon can accelerate color conversion and AZ10 encoding for compatible inputs.

On Mac, Hardware requires a supported source decoder for every frame. For a mixed queue, Auto is usually safer. VideoToolbox can round ProRes color samples differently from software decoding. For repeatable results with earlier ProRes jobs, select CPU and keep the other settings unchanged. For additional detail, try Q9 and check the file size. See the [encoder measurements](Performance.md#standalone-encoder).

Use the desktop version in About or the package name when reporting a problem. The bundled command-line worker has its own version number.

## Third-party software

AZ10 Encoder is free to use and closed source. It uses shared [FFmpeg](https://ffmpeg.org/) libraries under the GNU Lesser General Public License, [version 3 or later on Windows](https://www.gnu.org/licenses/lgpl-3.0.html) and [version 2.1 or later on macOS](https://www.gnu.org/licenses/old-licenses/lgpl-2.1.html). The platform archives include third-party source, notices and build instructions. Windows Encoder also uses [libdeflate](https://github.com/ebiggers/libdeflate) for PNG decompression. The bundled dependencies retain their own licenses.

- [Windows library sources](https://github.com/deadsound/Azimuth-AZ10/releases/download/apps-preview-3/AZ10-Windows-Third-Party-Sources.zip)
- [Mac library sources](https://github.com/deadsound/Azimuth-AZ10/releases/download/apps-preview-3/AZ10-Mac-Third-Party.zip)

The open-source [AZ10 codec SDK](https://github.com/deadsound/Azimuth-AZ10--Codec) has a separate MIT license.
