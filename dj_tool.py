import streamlit as st
import asyncio
from shazamio import Shazam
from pydub import AudioSegment
import os
import sys
import yt_dlp
import time
import random
import re
import glob
import datetime
import shutil
import certifi

# ================= 0. 环境自检与修复 =================
def fix_environment():
    os.environ['SSL_CERT_FILE'] = certifi.where()
    if getattr(sys, 'frozen', False):
        base_path = sys._MEIPASS
        ffmpeg_path = os.path.join(base_path, 'ffmpeg')
        ffprobe_path = os.path.join(base_path, 'ffprobe')
        if os.path.exists(ffmpeg_path):
            os.chmod(ffmpeg_path, 0o755)
            AudioSegment.converter = ffmpeg_path
            AudioSegment.ffmpeg = ffmpeg_path
            os.environ["PATH"] += os.pathsep + base_path
        if os.path.exists(ffprobe_path):
            os.chmod(ffprobe_path, 0o755)
            AudioSegment.ffprobe = ffprobe_path 
    else:
        AudioSegment.converter = "ffmpeg"
        AudioSegment.ffprobe = "ffprobe"

fix_environment()

# ================= 1. Streamlit 配置 =================
st.set_page_config(
    page_title="Set Seek",
    page_icon="🎧",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ================= 📂 2. 路径配置 =================
HOME = os.path.expanduser("~")
DOWNLOADS_DIR = os.path.join(HOME, "Downloads", "Truman_Set_Seek")
TEMP_DIR = os.path.join(DOWNLOADS_DIR, "_temp_cache")
for d in [DOWNLOADS_DIR, TEMP_DIR]:
    if not os.path.exists(d):
        try: os.makedirs(d)
        except: pass

# ================= 🎨 3. 界面 CSS (Serato Dark Theme) =================
# 配色定义：
# Serato Orange: #FF4D00
# Serato Purple: #9D00FF
# Background: #050505
# Panel: #111111

st.markdown("""
<style>
    /* 全局暗黑背景 */
    .stApp {
        background-color: #050505;
        color: #eeeeee;
    }
    
    /* 隐藏默认元素 */
    #MainMenu {visibility: hidden;} 
    footer {visibility: hidden;} 
    header {visibility: hidden;}
    [data-testid="stSidebarCollapseButton"] { display: none !important; }
    
    /* 侧边栏样式 */
    section[data-testid="stSidebar"] { 
        background-color: #111111 !important; 
        border-right: 1px solid #222;
    }
    
    /* 输入框样式 - 科技感 */
    .stTextArea textarea { 
        background-color: #0a0a0a !important; 
        color: #ddd !important;
        border: 1px solid #333 !important;
        border-radius: 4px;
    }
    .stTextArea textarea:focus {
        border-color: #FF4D00 !important;
        box-shadow: 0 0 10px rgba(255, 77, 0, 0.2) !important;
    }

    /* 按钮样式 - 复刻 HTML */
    div[data-testid="stButton"] button, div[data-testid="stDownloadButton"] button { 
        background-color: #151515 !important; 
        color: #888 !important; 
        border: 1px solid rgba(255,255,255,0.1) !important; 
        border-radius: 4px !important; 
        font-weight: 600 !important;
        transition: all 0.3s ease !important;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    div[data-testid="stButton"] button:hover, div[data-testid="stDownloadButton"] button:hover { 
        border-color: #FF4D00 !important; 
        color: #FF4D00 !important; 
        box-shadow: 0 0 15px rgba(255, 77, 0, 0.2) !important; 
    }
    
    /* 主要按钮 (Start) */
    div[data-testid="stButton"] button[kind="primary"] { 
        background-color: rgba(255, 77, 0, 0.1) !important; 
        color: #FF4D00 !important; 
        border: 1px solid #FF4D00 !important; 
    }
    div[data-testid="stButton"] button[kind="primary"]:hover {
        background-color: #FF4D00 !important;
        color: black !important;
        box-shadow: 0 0 20px rgba(255, 77, 0, 0.5) !important;
    }

    /* 进度条 - 橙紫渐变 */
    .stProgress > div > div > div > div {
        background-image: linear-gradient(to right, #9D00FF, #FF4D00) !important;
        box-shadow: 0 0 10px rgba(157, 0, 255, 0.4);
    }

    /* 歌曲卡片样式 */
    @keyframes slideIn { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: translateY(0); } }
    .serato-card {
        animation: slideIn 0.3s ease-out forwards;
        background-color: #111111;
        border: 1px solid #222;
        border-radius: 4px;
        padding: 10px;
        margin-bottom: 8px;
        display: flex;
        align-items: center;
        transition: background-color 0.2s;
    }
    .serato-card:hover {
        background-color: #1a1a1a;
    }
    .song-title { font-size: 15px; font-weight: 700; color: #eee; margin-bottom: 2px; }
    .song-artist { font-size: 13px; color: #888; }
    .bpm-tag { font-size: 10px; color: #555; border: 1px solid #333; padding: 2px 4px; border-radius: 3px; margin-left: 8px;}
    
    /* 标题辉光 */
    h1 {
        text-shadow: 0 0 20px rgba(255, 255, 255, 0.1);
    }
    
    /* 提示框 */
    .guide-box { 
        background-color: rgba(255, 255, 255, 0.05); 
        padding: 15px; 
        border-radius: 4px; 
        border-left: 3px solid #9D00FF; 
        color: #bbb;
        font-size: 14px;
    }
    
    .disclaimer { margin-top: 50px; padding-top: 20px; border-top: 1px solid #222; color: #444; font-size: 12px; text-align: center; }
</style>
""", unsafe_allow_html=True)

# ================= 🛠️ 4. 核心逻辑 =================

def sanitize_filename(name):
    return re.sub(r'[\\/*?:"<>|]', "_", name).strip() or "Unknown_Track"

def extract_first_url(text):
    if not text: return None
    url_match = re.search(r'(https?://[^\s]+)', text)
    if url_match: return url_match.group(0)
    return None

def download_mix(url, progress_bar, status_text):
    temp_filename = os.path.join(TEMP_DIR, "temp_mix")
    try:
        if os.path.exists(TEMP_DIR): shutil.rmtree(TEMP_DIR)
        os.makedirs(TEMP_DIR)
    except: pass

    def my_hook(d):
        if d['status'] == 'downloading':
            try:
                total = d.get('total_bytes') or d.get('total_bytes_estimate')
                downloaded = d.get('downloaded_bytes', 0)
                if total:
                    p = downloaded / total
                    progress_bar.progress(min(p, 1.0))
                    status_text.text(f"📥 DOWNLOAD STREAM: {p:.1%} ...")
            except: pass
        elif d['status'] == 'finished':
            status_text.text("⚙️ PROCESSING AUDIO STREAM...")
            progress_bar.progress(1.0)

    ydl_opts = {
        'format': 'bestaudio/worstvideo/best', 
        'outtmpl': temp_filename,
        'overwrites': True,
        'http_chunk_size': 10485760,
        'progress_hooks': [my_hook],
        'postprocessors': [{'key': 'FFmpegExtractAudio','preferredcodec': 'mp3','preferredquality': '192'}],
        'quiet': True, 'no_warnings': True,
        'socket_timeout': 15, 'retries': 5,
        'nocheckcertificate': True,
    }
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            title = info.get('title', 'Unknown Set')
            thumbnails = info.get('thumbnails', [])
            thumb = thumbnails[-1]['url'] if thumbnails else None
            return f"{temp_filename}.mp3", title, thumb
    except Exception as e: return None, str(e), None

def smart_download_engine(song_name, sub_folder_name, strategy, index=None, max_minutes=10):
    clean_sub_folder = sanitize_filename(sub_folder_name)
    target_folder = os.path.join(DOWNLOADS_DIR, clean_sub_folder, "Tracks")
    if not os.path.exists(target_folder): os.makedirs(target_folder, exist_ok=True)
    clean_song_name = sanitize_filename(song_name)
    
    def try_download(source_key):
        prefix = f"{index:02d}. " if index is not None else ""
        tag = "[SC]" if source_key == 'soundcloud' else "[YT]"
        filename = f"{prefix}{clean_song_name} {tag}.%(ext)s"
        search_prefix = 'scsearch1' if source_key == 'soundcloud' else 'ytsearch1'
        
        def duration_filter(info, *, incomplete=False):
            duration = info.get('duration')
            if duration and duration > (max_minutes * 60): return 'Too Long'
            return None

        opts = {
            'format': 'bestaudio/best',
            'paths': {'home': target_folder},
            'outtmpl': filename,
            'overwrites': True,
            'match_filter': duration_filter,
            'postprocessors': [{'key': 'FFmpegExtractAudio','preferredcodec': 'mp3','preferredquality': '192'}],
            'quiet': True, 'default_search': search_prefix,
            'nocheckcertificate': True,
        }
        try:
            with yt_dlp.YoutubeDL(opts) as ydl:
                ydl.download([f"{song_name} original mix audio"])
                expected = f"{prefix}{clean_song_name} {tag}.mp3"
                if os.path.exists(os.path.join(target_folder, expected)): return True, "OK"
                files = glob.glob(os.path.join(target_folder, f"{prefix}*"))
                if files: return True, "OK"
                return False, "File Missing"
        except yt_dlp.utils.DownloadError as e:
            return False, "Too Long" if "Too Long" in str(e) else "Not Found"
        except Exception as e: return False, str(e)

    if strategy == "smart":
        success, msg = try_download("soundcloud")
        if success: return True, "SoundCloud"
        if msg != "Not Found": return False, msg 
        success, msg = try_download("youtube")
        if success: return True, "YouTube"
        return False, msg
    else:
        return try_download(strategy)

# ================= ✨ 改进后的时间轴 (玻璃质感) =================
def get_distinct_colors(n):
    # 更鲜艳的 Serato 风格色盘
    colors = [
        "#FF4D00", "#9D00FF", "#D500F9", "#FF0055", "#00E5FF", 
        "#76FF03", "#FFEA00", "#FF3D00", "#651FFF", "#2979FF"
    ]
    return [colors[i % len(colors)] for i in range(n)]

def render_timeline_html(tracks, total_duration_sec):
    # 使用纯 Streamlit 组件实现时间轴
    st.markdown("## MASTER TIMELINE")
    st.write(f"Total tracks: {len(tracks)}, Total duration: {total_duration_sec:.2f} seconds")
    
    if not tracks or total_duration_sec <= 0: 
        st.error("No tracks available to display in timeline")
        return
    
    # 创建一个简单的时间轴
    for i, track in enumerate(tracks):
        start_sec = track['seconds']
        end_sec = tracks[i+1]['seconds'] if i < len(tracks) - 1 else total_duration_sec
        duration = max(0, end_sec - start_sec)
        
        # 使用 Streamlit 的 expander 组件创建时间轴项
        with st.expander(f"Track {i+1}: {track['artist']} - {track['title']}", expanded=False):
            st.write(f"Start time: {track['time']} ({start_sec:.2f}s)")
            st.write(f"Duration: {duration:.2f} seconds")
            st.write(f"End time: {int(end_sec/60):02d}:{int(end_sec%60):02d} ({end_sec:.2f}s)")

def render_song_card(container, song_data, index, color):
    """渲染 Serato 风格的暗色卡片"""
    with container:
        # 使用 HTML 构造更精细的布局，而不依赖 Streamlit 的列，以获得更好的边框控制
        safe_title = song_data.get('title', 'Unknown Title')
        safe_artist = song_data.get('artist', 'Unknown Artist')
        cover_url = song_data.get('cover', 'https://placehold.co/60x60/111/333/png?text=No+Img')
        time_str = song_data.get('time', '--:--')
        
        # 定义卡片颜色
        card_color = color
        
        st.markdown(f"""
        <div class="serato-card" style="border-left: 3px solid {card_color};">
            <div style="width: 50px; height: 50px; background-color: #000; margin-right: 15px; flex-shrink: 0; overflow: hidden; border-radius: 2px;">
                <img src="{cover_url}" style="width: 100%; height: 100%; object-fit: cover; opacity: 0.9;">
            </div>
            <div style="flex-grow: 1; min-width: 0;">
                <div style="display: flex; justify-content: space-between; align-items: baseline;">
                    <div class="song-title" style="white-space: nowrap; overflow: hidden; text-overflow: ellipsis;">{safe_title}</div>
                    <div style="font-family: monospace; font-size: 11px; color: {card_color}; background: {card_color}20; padding: 2px 5px; border-radius: 2px;">{time_str}</div>
                </div>
                <div class="song-artist" style="white-space: nowrap; overflow: hidden; text-overflow: ellipsis;">{safe_artist}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # 预览音频保持使用 st.audio，因为它需要功能性
        if song_data.get('preview_url'):
            st.audio(song_data['preview_url'], format='audio/m4a')
        else:
            pass # 保持界面整洁，没有预览就不显示空白占位

async def identify_tracks(audio_path, interval_min, progress_bar, status_text, results_area):
    shazam = Shazam()
    try: 
        full_audio = AudioSegment.from_file(audio_path)
    except Exception as e:
        raise Exception(f"FFmpeg Error: {str(e)}")

    total_duration_ms = len(full_audio)
    total_duration_sec = total_duration_ms / 1000.0

    chunk_len = 20 * 1000 
    interval = interval_min * 60 * 1000 
    steps = range(0, int(total_duration_ms), int(interval))
    total_steps = len(steps)
    detected_songs = [] 
    
    # 预生成颜色
    colors = get_distinct_colors(50) # 预估最多50首
    
    temp_chunk_path = os.path.join(TEMP_DIR, "temp_chunk_stream.mp3")

    for i, start_time in enumerate(steps):
        progress = (i + 1) / total_steps
        progress_bar.progress(progress)
        timestamp = f"{int(start_time/1000/60):02d}:{int((start_time/1000)%60):02d}"
        status_text.text(f"🔍 SCANNING: {timestamp} ...")
        chunk = full_audio[start_time:start_time+chunk_len]
        chunk.export(temp_chunk_path, format="mp3")
        try:
            out = await shazam.recognize(temp_chunk_path)
            if 'track' in out:
                track = out['track']
                title = track.get('title', 'Unknown Title')
                artist = track.get('subtitle', 'Unknown Artist')
                song_id = f"{artist} - {title}"
                cover_url = track.get('images', {}).get('coverart', 'https://placehold.co/60x60/111/333/png?text=No+Img')
                preview_url = None
                try:
                    for action in track.get('hub', {}).get('actions', []):
                        if action.get('type') == 'uri': preview_url = action.get('uri'); break
                except: pass
                
                if not detected_songs or detected_songs[-1]['name'] != song_id:
                    song_data = {
                        'time': timestamp,
                        'seconds': start_time / 1000.0,
                        'name': song_id, 
                        'title': title, 
                        'artist': artist, 
                        'cover': cover_url, 
                        'preview_url': preview_url
                    }
                    detected_songs.append(song_data)
                    # 实时渲染卡片
                    idx = len(detected_songs) - 1
                    render_song_card(results_area, song_data, idx, colors[idx % len(colors)])
                    time.sleep(0.1)
        except: pass
    if os.path.exists(temp_chunk_path): os.remove(temp_chunk_path)
    return detected_songs, total_duration_sec

# ================= 🖥️ 5. 页面布局 =================

if 'is_running' not in st.session_state: st.session_state.is_running = False
if 'tracklist' not in st.session_state: st.session_state.tracklist = []
if 'video_title' not in st.session_state: st.session_state.video_title = ""
if 'video_thumb' not in st.session_state: st.session_state.video_thumb = ""
if 'total_duration' not in st.session_state: st.session_state.total_duration = 0

slogans = [
    "// DIGGING DEEPER FOR THE HIDDEN GEMS",
    "// CRATE DIGGING IN THE DIGITAL AGE",
    "// ANALYZING GROOVES... EXTRACTING SOUL",
    "// ALGORITHM INITIALIZED"
]

with st.sidebar:
    st.header("🎛️ CONFIG")
    scan_interval = st.slider("SCAN INTERVAL (MIN)", 0.5, 5.0, 1.0, 0.5)
    st.markdown("---")
    st.info(f"📂 PATH:\nDownloads/Truman_Set_Seek")
    st.caption("v2.4.1 CONNECTED")

# 标题区域 - 保持 Logo
st.title("🎧 Truman's Set Seek Pro")
st.markdown(f"<div style='color: #666; font-size: 12px; font-family: monospace; letter-spacing: 2px; margin-bottom: 20px;'>{random.choice(slogans)}</div>", unsafe_allow_html=True)

# 输入区域
st.markdown("<label style='font-size: 11px; font-weight: bold; color: #9D00FF; letter-spacing: 1px;'>// SOURCE URL</label>", unsafe_allow_html=True)
raw_input = st.text_area("Label", placeholder="PASTE LINK HERE...", height=80, disabled=st.session_state.is_running, label_visibility="collapsed")

button_placeholder = st.empty()
if not st.session_state.is_running:
    if button_placeholder.button("🚀 INITIATE SCAN", type="primary", use_container_width=True):
        st.session_state.is_running = True
        st.rerun()
else:
    if button_placeholder.button("🛑 ABORT OPERATION", type="secondary", use_container_width=True):
        st.session_state.is_running = False
        st.rerun()

if not st.session_state.is_running and not st.session_state.tracklist:
    st.markdown("""
    <div class="guide-box">
        <b>💡 SYSTEM READY</b><br><br>
        1. <b>INPUT</b>: Supports Bilibili / YouTube / Soundcloud links.<br>
        2. <b>PROCESS</b>: Auto-download & AI Identification.<br>
        3. <b>OUTPUT</b>: Interactive timeline & Tracklist.<br>
    </div>
    """, unsafe_allow_html=True)

if st.session_state.is_running:
    url = extract_first_url(raw_input)
    if not url:
        st.error("❌ INVALID URL")
        st.session_state.is_running = False
    else:
        if not st.session_state.tracklist: st.session_state.tracklist = []
        dl_status = st.empty()
        dl_bar = st.progress(0)
        
        audio_file, video_title, thumb = download_mix(url, dl_bar, dl_status)
        dl_bar.empty(); dl_status.empty()
        st.session_state.video_title = video_title
        st.session_state.video_thumb = thumb
        
        if audio_file:
            st.success(f"FILE LOADED: {video_title}")
            st.markdown("### // ANALYSIS RESULTS")
            ana_bar = st.progress(0)
            ana_status = st.empty()
            
            try:
                results_area = st.container()  # 重新定义results_area容器
                tracks, total_duration = asyncio.run(identify_tracks(audio_file, scan_interval, ana_bar, ana_status, results_area))
                st.session_state.tracklist = tracks
                st.session_state.total_duration = total_duration
                
                # 直接调用时间轴渲染函数，不使用placeholder
                render_timeline_html(tracks, total_duration)

                if tracks:
                    folder_name = sanitize_filename(video_title)
                    save_path = os.path.join(DOWNLOADS_DIR, folder_name)
                    if not os.path.exists(save_path): os.makedirs(save_path)
                    txt_path = os.path.join(save_path, "Tracklist.txt")
                    content = f"Source: {video_title}\n" + "="*30 + "\n" + "\n".join([f"[{t['time']}] {t['name']}" for t in tracks])
                    with open(txt_path, "w", encoding="utf-8") as f: f.write(content)
                    st.toast("PLAYLIST SAVED", icon="💾")
            except Exception as e:
                st.error(f"❌ CRITICAL ERROR: {e}")
            
            if os.path.exists(audio_file): os.remove(audio_file)
            st.session_state.is_running = False
            st.rerun()
        else:
            st.error(f"❌ DOWNLOAD FAILED\n{video_title}")
            st.session_state.is_running = False

if not st.session_state.is_running and st.session_state.tracklist:
    if st.session_state.video_thumb: st.image(st.session_state.video_thumb, width=300)
    
    # 结果页重新渲染
    if st.session_state.total_duration > 0:
        render_timeline_html(st.session_state.tracklist, st.session_state.total_duration)

    st.markdown("### // TRACK IDENTIFICATION")
    results_area = st.container()
    colors = get_distinct_colors(len(st.session_state.tracklist))
    for i, t in enumerate(st.session_state.tracklist): 
        render_song_card(results_area, t, i, colors[i % len(colors)])

    st.divider()
    st.subheader("💾 EXPORT OPTIONS")
    
    c_opt1, c_opt2 = st.columns(2)
    with c_opt1:
        dl_strategy = st.selectbox("STRATEGY:", ["smart", "youtube", "soundcloud"], 
                                   format_func=lambda x: "⚡️ SMART (SC -> YT)" if x == "smart" else x.upper(), index=0)
    with c_opt2: max_duration = st.number_input("SKIP LENGTH (> MIN):", 1, 60, 10)
    st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    with c1:
        txt_content = f"Source: {st.session_state.video_title}\n" + "="*30 + "\n" + "\n".join([f"[{t['time']}] {t['name']}" for t in st.session_state.tracklist])
        st.download_button(label="📄 DOWNLOAD .TXT", data=txt_content, file_name=f"Tracklist_{int(time.time())}.txt", mime="text/plain", use_container_width=True)
    with c2:
        if st.button(f"⬇️ BATCH DOWNLOAD", use_container_width=True):
            progress_display = st.empty()
            bar = st.progress(0)
            total = len(st.session_state.tracklist)
            sub_folder = sanitize_filename(st.session_state.video_title)
            abs_save_path = os.path.join(DOWNLOADS_DIR, sub_folder, "Tracks")
            st.info(f"📂 SAVING TO: {abs_save_path}")
            success_list = []
            failed_list = []
            for i, song in enumerate(st.session_state.tracklist):
                progress_display.text(f"SEARCHING: {song['name']} ...")
                success, msg = smart_download_engine(song['name'], sub_folder, dl_strategy, i+1, max_duration)
                if success: success_list.append(f"{song['name']} [{msg}]")
                else: failed_list.append(f"{song['name']} -> {msg}")
                bar.progress((i + 1) / total)
            progress_display.empty()
            if success_list: st.success(f"✅ COMPLETED: {len(success_list)}")
            if failed_list:
                st.error(f"⚠️ FAILED: {len(failed_list)}")
                st.text_area("MISSING TRACKS:", value="\n".join(failed_list), height=150)
            st.balloons()

st.markdown("""
<div class="disclaimer">
   <b>免责声明 / Disclaimer</b><br>
    1. 本软件仅供个人学习和研究使用，不涉及任何商业用途。<br>
    2. 本软件下载的音频文件仅用于个人学习和研究，不得用于任何商业用途。<br>
    3. 本软件不存储任何用户个人信息，所有数据均在本地处理。<br>
    Copyright © 2025 DJ Truman. All Rights Reserved.
</div>
""", unsafe_allow_html=True)