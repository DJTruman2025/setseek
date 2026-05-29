# SetSeek

SetSeek is a Streamlit tool for DJs and music diggers. Paste a Bilibili, YouTube, SoundCloud, or other `yt-dlp` supported set URL, then let the app download the audio, scan it with Shazam, generate a timestamped tracklist, and optionally batch-download identified tracks for personal research.

> This project is intended for personal learning and research. Respect copyright and platform terms when downloading or using audio.

## Features

- Download audio from supported set/video URLs through `yt-dlp`
- Identify tracks at configurable scan intervals through Shazam
- Render a timestamped tracklist and simple timeline
- Export the tracklist as `.txt`
- Batch-search/download identified tracks from SoundCloud or YouTube
- Save output under `~/Downloads/Truman_Set_Seek`

## Requirements

- macOS, Linux, or Windows with Python 3.10+
- `ffmpeg` and `ffprobe`
- Python packages listed in `requirements.txt`

On macOS, install `ffmpeg` with Homebrew:

```bash
brew install ffmpeg
```

On Ubuntu/Debian:

```bash
sudo apt update
sudo apt install ffmpeg
```

## Quick Start

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the app:

```bash
streamlit run dj_tool.py --server.port 8502
```

Open the local URL printed by Streamlit, usually:

```text
http://localhost:8502
```

## How to Use

1. Paste a set/video URL into the input box.
2. Choose a scan interval in the sidebar. Smaller intervals may identify more tracks but take longer.
3. Click `INITIATE SCAN`.
4. Wait for download and recognition to finish.
5. Download the generated tracklist or use batch download for identified tracks.

Generated files are saved locally in:

```text
~/Downloads/Truman_Set_Seek
```

## macOS Helper Script

You can also run:

```bash
./startapp.command
```

If macOS blocks the script, allow execution once:

```bash
chmod +x startapp.command
```

## Build a macOS App

The repository includes PyInstaller packaging files:

- `run_app.py`
- `SetSeek.spec`
- `Build_DMG.py`
- `logo.png`
- `SetSeek.icns`

Install build tools first:

```bash
pip install pyinstaller
brew install create-dmg
```

Then run:

```bash
python3 Build_DMG.py
```

Build outputs such as `build/`, `dist/`, `.dmg`, and `.zip` are ignored by Git and should normally be published through GitHub Releases instead of committed to the source repository.

## Notes

- Recognition accuracy depends on audio quality, set transitions, and Shazam availability.
- Download availability depends on each platform and `yt-dlp` support.
- Batch downloads may fail for tracks that are unavailable, too long, region-restricted, or named differently online.
- The app does not store personal information; processing and generated files are local.
