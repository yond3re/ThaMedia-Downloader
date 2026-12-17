<div align="center">

<img src="banner.png" alt="Pirate Every Video" width="220">

# ♱ Pirate Every Video ♱

### Your media. Your way.

A dark-themed Windows desktop downloader for supported online media.

[![Windows](https://img.shields.io/badge/Windows-10%20%2F%2011-1f6feb?style=for-the-badge&logo=windows&logoColor=white)](https://www.microsoft.com/windows)
[![Python](https://img.shields.io/badge/Python-3.x-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![yt--dlp](https://img.shields.io/badge/Powered%20by-yt--dlp-222222?style=for-the-badge)](https://github.com/yt-dlp/yt-dlp)

**Made by fedevkq0**

[⬇️ Download latest version](../../releases/latest) · [🐛 Report a bug](../../issues) · [📦 View releases](../../releases)

</div>

---

## ✨ Features

| Feature | Details |
|:--|:--|
| 🎬 **YouTube** | Downloads up to 4K/60 FPS when the source provides it. |
| 🎵 **TikTok** | Watermark options, with a third-party fallback when needed. |
| 𝕏 **Twitter / X** | Supports video, GIF and photo links. |
| ℹ️ **Media details** | Shows available quality and estimated file size when available. |
| 📊 **Download progress** | Displays downloaded size and transfer speed. |
| 🌙 **Appearance** | Dark interface, ambient sound and selectable cursors. |

## 🚀 Download and install

1. Open the **[latest release](../../releases/latest)**.
2. Download the Windows executable attached to that release.
3. Install the external tools listed below if they are not already installed.
4. Launch the executable.

> **Important:** FFmpeg and Deno are external dependencies. They are not bundled into the application and must be installed separately and available on your Windows `PATH`.

### Install dependencies

On Windows, you can install them with [Windows Package Manager (`winget`)](https://learn.microsoft.com/windows/package-manager/winget/):

```powershell
winget install -e --id Gyan.FFmpeg
winget install -e --id DenoLand.Deno
```

After installation, close and reopen the application (or restart Windows) so the updated `PATH` is detected.

## 🛠️ Build from source

1. Install Python 3 and make sure the Python launcher (`py`) is available.
2. Install FFmpeg and Deno using the instructions above.
3. Clone or download this repository.
4. Run `Build By Yourself.bat`.
5. The script builds the executable in `dist\PirateEveryVideo.exe` and copies a renamed version to a folder on your Desktop.

The build script installs the packages listed in `requirements.txt` and PyInstaller.

## 🌐 Supported platforms

The application currently recognizes links from **YouTube, TikTok and Twitter/X**. Availability, quality and access restrictions depend on the source platform. Private, restricted or otherwise inaccessible content may not be downloadable.

## 🔒 Privacy and third-party services

- No account is required by the application for ordinary supported downloads.
- If the TikTok fallback is used, the video URL is sent to the third-party service **tikwm.com** to retrieve download information.
- yt-dlp and gallery-dl communicate with the relevant platforms to retrieve media. Review their documentation and the applicable platform terms.

## ⚠️ Disclaimer

Use this application only for content you own or are authorized to download. Respect copyright, privacy and each platform's terms of service. This project is not affiliated with YouTube, TikTok, X, Twitter, FFmpeg, Deno, yt-dlp or gallery-dl.

---

<div align="center">

**Stay safe my G ♱**

<sub>Made with ♱ by fedevkq0</sub>

</div>
