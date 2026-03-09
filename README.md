# 🎬 YouTube MP4 Downloader

A simple GUI tool to download YouTube videos as MP4, built with Streamlit and yt-dlp.  
**For copyright-free content only.**

## 📁 Project Structure

```
.
├── youtube_downloader_gui.py  # Streamlit GUI app
├── youtube_downloader.py      # CLI version
├── Dockerfile
├── docker-compose.yml
├── setup.sh                   # First-time setup script
└── README.md
```

## 🚀 Getting Started

### Requirements

- [Docker Desktop](https://www.docker.com/products/docker-desktop/)

### First-time Setup

```bash
chmod +x setup.sh && ./setup.sh
```

This registers the `ytdl` command and launches the app automatically.

### After the first time

```bash
ytdl
```

Open http://localhost:8501 in your browser.

## 📖 Usage

1. Paste a YouTube URL
2. Click **🔍 Fetch Video Info** to preview the video
3. Select quality and output folder
4. Click **⬇️ Start Download**

Downloaded files are saved to `~/Downloads`.

> **Note**  
> URLs with playlist parameters (e.g. `&list=...`) and shortened URLs (e.g. `youtu.be/...`) are automatically cleaned up to single-video URLs.

## ✨ Features

- Auto URL cleanup (playlist params & short URLs)
- Video preview (thumbnail, title, duration, license)
- Quality selection (Best / 1080p / 720p / 480p / 360p / Worst)
- Real-time progress (speed & ETA)
- Auto-resume on interrupted downloads

## 🛑 Stop the App

Press `Control + C` in the terminal.

## ⚠️ Legal Disclaimer

This tool is intended **strictly for downloading copyright-free content** such as Creative Commons licensed videos or content you own the rights to.

- Do **not** use this tool to download copyrighted videos without permission from the rights holder.
- Downloading copyrighted content without authorization may violate YouTube's [Terms of Service](https://www.youtube.com/t/terms) and applicable copyright laws in your country.
- The author assumes **no responsibility** for any misuse of this tool.

Always verify the license of the content before downloading.
