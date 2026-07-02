# ⚡ StreamGrab

A sleek, dark-themed desktop app for downloading videos and HLS streams (`.m3u8`) in just a couple of clicks — built with [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter) and powered by [yt-dlp](https://github.com/yt-dlp/yt-dlp).

![StreamGrab screenshot](./for%20readme.png)

## Features

- 🎨 **Modern dark UI** with a clean, card-based layout
- 🌍 **Multi-language interface** — English, Русский, Українська, Polski, Français, 日本語 (defaults to English)
- 📺 **HLS / m3u8 support** out of the box, alongside regular direct video links
- 🔧 **Custom request headers** (Referer, User-Agent) for streams that require them
- 📁 **Configurable output folder and file name**
- 📊 **Live progress bar** with percentage, download speed, and ETA
- ⏹️ **Cancel anytime** without freezing the UI (downloads run in a background thread)

## Requirements

- Python 3.9+
- [ffmpeg](https://ffmpeg.org/download.html) installed and available on your system `PATH` (required for muxing HLS segments)

## Installation

```bash
git clone https://github.com/yourusername/streamgrab.git
cd streamgrab
pip install -r requirements.txt
```

Or install the dependencies directly:

```bash
pip install customtkinter yt-dlp
```

## Usage

```bash
python video_downloader.py
```

1. Paste a video or `.m3u8` link into the **Video URL** field
2. *(Optional)* Add a `Referer` or custom `User-Agent` if the source requires specific headers
3. Choose a save folder and file name
4. Hit **Download** and watch the progress bar do its thing

## Project Structure

```
streamgrab/
├── video_downloader.py   # Main application
└── README.md
```

## Disclaimer

Only download content you have the rights to. This tool is intended for legally accessible videos, self-hosted streams, and content you own or have permission to download.

## License

[MIT](LICENSE)
