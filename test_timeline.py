import streamlit as st
import time

# 导入需要测试的函数
from dj_tool import render_timeline_html, get_distinct_colors

# 设置页面配置
st.set_page_config(
    page_title="Timeline Test",
    page_icon="🎧",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 创建模拟数据
def create_mock_data():
    return [
        {
            'time': '00:00',
            'seconds': 0.0,
            'name': 'Artist 1 - Song 1',
            'title': 'Song 1',
            'artist': 'Artist 1',
            'cover': 'https://placehold.co/60x60/111/333/png?text=No+Img',
            'preview_url': None
        },
        {
            'time': '01:30',
            'seconds': 90.0,
            'name': 'Artist 2 - Song 2',
            'title': 'Song 2',
            'artist': 'Artist 2',
            'cover': 'https://placehold.co/60x60/111/333/png?text=No+Img',
            'preview_url': None
        },
        {
            'time': '03:15',
            'seconds': 195.0,
            'name': 'Artist 3 - Song 3',
            'title': 'Song 3',
            'artist': 'Artist 3',
            'cover': 'https://placehold.co/60x60/111/333/png?text=No+Img',
            'preview_url': None
        },
        {
            'time': '05:45',
            'seconds': 345.0,
            'name': 'Artist 4 - Song 4',
            'title': 'Song 4',
            'artist': 'Artist 4',
            'cover': 'https://placehold.co/60x60/111/333/png?text=No+Img',
            'preview_url': None
        },
        {
            'time': '08:20',
            'seconds': 500.0,
            'name': 'Artist 5 - Song 5',
            'title': 'Song 5',
            'artist': 'Artist 5',
            'cover': 'https://placehold.co/60x60/111/333/png?text=No+Img',
            'preview_url': None
        }
    ]

# 主页面
st.title("🎧 Timeline Test Page")

# 创建模拟数据
mock_tracks = create_mock_data()
total_duration = 600.0  # 10分钟

# 显示模拟数据
st.markdown("## Mock Data")
st.write(f"Number of tracks: {len(mock_tracks)}")
st.write(f"Total duration: {total_duration} seconds")
st.write("Tracks:")
for track in mock_tracks:
    st.write(f"- {track['time']}: {track['artist']} - {track['title']}")

# 手动触发时间轴渲染
if st.button("Render Timeline"):
    st.markdown("## Rendering Timeline...")
    render_timeline_html(mock_tracks, total_duration)

# 显示颜色测试
st.markdown("## Color Test")
colors = get_distinct_colors(10)
for i, color in enumerate(colors):
    st.write(f"Color {i+1}: {color}")
    st.markdown(f"<div style='background-color: {color}; width: 100px; height: 30px;'></div>", unsafe_allow_html=True)