
import streamlit.web.cli as stcli
import os, sys

def resolve_path(path):
    if getattr(sys, 'frozen', False):
        basedir = sys._MEIPASS
    else:
        basedir = os.path.dirname(__file__)
    return os.path.join(basedir, path)

if __name__ == '__main__':
    # 使用系统路径的 ffmpeg 和 ffprobe
    system_ffmpeg = '/opt/homebrew/bin/ffmpeg'
    system_ffprobe = '/opt/homebrew/bin/ffprobe'
    
    # 优先使用系统安装的工具
    if os.path.exists(system_ffmpeg) and os.path.exists(system_ffprobe):
        os.environ['PATH'] += os.pathsep + '/opt/homebrew/bin'
    else:
        # 备选方案：尝试使用应用内的工具
        try:
            ffmpeg = resolve_path('ffmpeg')
            ffprobe = resolve_path('ffprobe')
            if os.path.exists(ffmpeg) and os.path.exists(ffprobe):
                os.environ['PATH'] += os.pathsep + os.path.dirname(ffmpeg)
                os.chmod(ffmpeg, 0o755)
                os.chmod(ffprobe, 0o755)
        except:
            pass

    # 启动 Streamlit
    sys.argv = ["streamlit", "run", resolve_path("dj_tool.py"), "--global.developmentMode=false"]
    sys.exit(stcli.main())
