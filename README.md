# SetSeek

SetSeek 是一款面向 DJ、音乐爱好者和歌单挖掘者的 Streamlit 工具。你可以粘贴 Bilibili、YouTube、SoundCloud 或其他 `yt-dlp` 支持的 Set/视频链接，应用会下载音频、使用 Shazam 识别曲目、生成带时间戳的 Tracklist，并可选地批量搜索下载识别出的曲目，供个人学习和研究使用。

SetSeek is a Streamlit tool for DJs, music lovers, and tracklist diggers. Paste a Bilibili, YouTube, SoundCloud, or other `yt-dlp` supported set/video URL, and the app can download the audio, identify tracks with Shazam, generate a timestamped tracklist, and optionally batch-search/download identified tracks for personal learning and research.

> 本项目仅供个人学习和研究使用。下载、识别或使用音频时，请尊重版权以及各平台服务条款。
>
> This project is intended for personal learning and research only. Please respect copyright and platform terms when downloading, identifying, or using audio.

## 功能 / Features

- 通过 `yt-dlp` 下载支持平台的 Set/视频音频
- Download audio from supported set/video URLs through `yt-dlp`
- 按可配置的扫描间隔使用 Shazam 识别曲目
- Identify tracks through Shazam at configurable scan intervals
- 生成带时间戳的 Tracklist 和简易时间轴
- Generate a timestamped tracklist and simple timeline
- 导出 `.txt` 曲目清单
- Export the tracklist as a `.txt` file
- 从 SoundCloud 或 YouTube 批量搜索下载识别出的曲目
- Batch-search/download identified tracks from SoundCloud or YouTube
- 默认保存结果到 `~/Downloads/Truman_Set_Seek`
- Save output to `~/Downloads/Truman_Set_Seek` by default

## 环境要求 / Requirements

- macOS、Linux 或 Windows
- macOS, Linux, or Windows
- Python 3.10 或更高版本
- Python 3.10 or later
- `ffmpeg` 和 `ffprobe`
- `ffmpeg` and `ffprobe`
- `requirements.txt` 中列出的 Python 依赖
- Python packages listed in `requirements.txt`

macOS 用户可以通过 Homebrew 安装 `ffmpeg`：

macOS users can install `ffmpeg` with Homebrew:

```bash
brew install ffmpeg
```

Ubuntu/Debian 用户可以运行：

Ubuntu/Debian users can run:

```bash
sudo apt update
sudo apt install ffmpeg
```

## 快速开始 / Quick Start

创建并激活虚拟环境：

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

安装依赖：

Install dependencies:

```bash
pip install -r requirements.txt
```

启动应用：

Run the app:

```bash
streamlit run dj_tool.py --server.port 8502
```

打开 Streamlit 输出的本地地址，通常是：

Open the local URL printed by Streamlit, usually:

```text
http://localhost:8502
```

## 使用方法 / How to Use

1. 将 Set/视频链接粘贴到输入框。
2. Paste a set/video URL into the input box.
3. 在侧边栏选择扫描间隔。间隔越短，可能识别出更多曲目，但耗时也更长。
4. Choose a scan interval in the sidebar. Smaller intervals may identify more tracks but take longer.
5. 点击 `INITIATE SCAN`。
6. Click `INITIATE SCAN`.
7. 等待音频下载和曲目识别完成。
8. Wait for download and recognition to finish.
9. 下载生成的 Tracklist，或使用批量下载功能搜索识别出的曲目。
10. Download the generated tracklist, or use batch download to search for identified tracks.

生成文件默认保存在：

Generated files are saved by default in:

```text
~/Downloads/Truman_Set_Seek
```

## macOS 启动脚本 / macOS Helper Script

你也可以直接运行：

You can also run:

```bash
./startapp.command
```

如果 macOS 阻止脚本运行，可先允许执行权限：

If macOS blocks the script, allow execution first:

```bash
chmod +x startapp.command
```

## 打包 macOS 应用 / Build a macOS App

仓库中包含 PyInstaller 打包相关文件：

The repository includes PyInstaller packaging files:

- `run_app.py`
- `SetSeek.spec`
- `Build_DMG.py`
- `logo.png`
- `SetSeek.icns`

先安装打包工具：

Install build tools first:

```bash
pip install pyinstaller
brew install create-dmg
```

然后运行：

Then run:

```bash
python3 Build_DMG.py
```

`build/`、`dist/`、`.dmg`、`.zip` 等构建产物已被 Git 忽略。通常建议将安装包上传到 GitHub Releases，而不是直接提交到源码仓库。

Build outputs such as `build/`, `dist/`, `.dmg`, and `.zip` are ignored by Git. In most cases, publish installers through GitHub Releases instead of committing them to the source repository.

## 注意事项 / Notes

- 识别准确率取决于音频质量、混音过渡、采样间隔以及 Shazam 可用性。
- Recognition accuracy depends on audio quality, set transitions, scan interval, and Shazam availability.
- 下载可用性取决于平台限制和 `yt-dlp` 支持情况。
- Download availability depends on platform restrictions and `yt-dlp` support.
- 批量下载可能因曲目不可用、时长过长、地区限制或在线名称不一致而失败。
- Batch downloads may fail when tracks are unavailable, too long, region-restricted, or named differently online.
- 本应用不存储个人信息，处理过程和生成文件均在本地完成。
- The app does not store personal information; processing and generated files are local.
