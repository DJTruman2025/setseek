import os
import shutil
import sys
import time

# ================= ⚙️ 配置区 =================
APP_NAME = "SetSeek"
MAIN_SCRIPT = "dj_tool.py"
ICON_SOURCE = "logo.png"      # 源图片
ICON_FILE = "SetSeek.icns"  # 生成的图标
MACOS_MIN_VERSION = '15.0'    # macOS 最低版本要求
# ============================================

def run(cmd):
    print(f"👉 执行: {cmd}")
    if os.system(cmd) != 0:
        print("❌ 失败！请检查报错。")
        sys.exit(1)

def make_icon():
    """自动把 logo.png 转为 .icns"""
    if not os.path.exists(ICON_SOURCE):
        print(f"⚠️ 未找到 {ICON_SOURCE}，将跳过图标生成。")
        return

    print("🎨 正在生成高清图标 (.icns)...")
    iconset = "SetSeek.iconset"
    if not os.path.exists(iconset): os.makedirs(iconset)
    
    # 使用 sips 生成各尺寸图标
    os.system(f"sips -z 16 16     {ICON_SOURCE} --out {iconset}/icon_16x16.png > /dev/null")
    os.system(f"sips -z 32 32     {ICON_SOURCE} --out {iconset}/icon_16x16@2x.png > /dev/null")
    os.system(f"sips -z 32 32     {ICON_SOURCE} --out {iconset}/icon_32x32.png > /dev/null")
    os.system(f"sips -z 64 64     {ICON_SOURCE} --out {iconset}/icon_32x32@2x.png > /dev/null")
    os.system(f"sips -z 128 128   {ICON_SOURCE} --out {iconset}/icon_128x128.png > /dev/null")
    os.system(f"sips -z 256 256   {ICON_SOURCE} --out {iconset}/icon_128x128@2x.png > /dev/null")
    os.system(f"sips -z 256 256   {ICON_SOURCE} --out {iconset}/icon_256x256.png > /dev/null")
    os.system(f"sips -z 512 512   {ICON_SOURCE} --out {iconset}/icon_256x256@2x.png > /dev/null")
    os.system(f"sips -z 512 512   {ICON_SOURCE} --out {iconset}/icon_512x512.png > /dev/null")
    os.system(f"sips -z 1024 1024 {ICON_SOURCE} --out {iconset}/icon_512x512@2x.png > /dev/null")
    
    os.system(f"iconutil -c icns {iconset}")
    shutil.rmtree(iconset)
    print("✅ 图标生成完毕！")

def create_files():
    print("📝 生成启动引导 (run_app.py)...")
    with open("run_app.py", "w") as f:
        f.write("""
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
""")

    print("📄 生成说明书...")
    with open("ReadMe.txt", "w") as f:
        f.write(f"""
================================================================
          SET SEEK PRO - DJ TRUMAN EDITION (v1.0)
================================================================

感谢使用 Set Seek。
这是专为独立 DJ 打造的自动化选曲与音频挖掘终端。

[ 快速安装 ]
----------------------------------------------------------------
1. 将【SetSeek】图标拖入右侧的【Applications】文件夹中安装。
2. 在“启动台”中找到并打开 SetSeek。

⚠️ 首次打开若提示“无法验证开发者”：
请右键点击图标 -> 选择“打开” -> 点击“仍要打开”。

[ 激活 ]
----------------------------------------------------------------
内部激活码: 小红书 @DJ_Truman

[ 功能 ]
----------------------------------------------------------------
● 智能识别 B站/YouTube/SoundCloud 歌单
● 对任意视频网站链接进行音频提取
● 左侧滑块支持设置监听间隔时间
● 自动按顺序下载并编号，并提示下载与未下载的曲目
● 对于可能出现的长视频或者歌曲片段，做跳过处理，默认十分钟
● 智能双引擎 (SoundCloud/YouTube) 切换

Designed by DJ Truman.
""")

def build():
    print("🔨 开始编译 (PyInstaller)...")
    if os.path.exists("dist"): shutil.rmtree("dist")
    if os.path.exists("build"): shutil.rmtree("build")

    icon_cmd = f'--icon "{ICON_FILE}"' if os.path.exists(ICON_FILE) else ""

    # 🔥 核心命令：包含所需模块
    cmd = (
        f'pyinstaller --noconfirm --onefile --windowed --name "{APP_NAME}" '  
        f'{icon_cmd} '
        f'--add-data "{MAIN_SCRIPT}:." '  
        f'--collect-all streamlit '  
        f'--collect-all shazamio '  
        f'--collect-all yt_dlp '  
        f'--collect-all certifi '     # 🔥 关键：修复 SSL
        f'--clean '  
        f'run_app.py'
    )
    run(cmd)

def package_dmg():
    print("📦 封装 DMG...")
    if os.system("command -v create-dmg") != 0:
        run("brew install create-dmg")

    dmg_name = f"{APP_NAME}_Installer.dmg"
    if os.path.exists(dmg_name): os.remove(dmg_name)

    stage = "dmg_stage"
    if os.path.exists(stage): shutil.rmtree(stage)
    os.makedirs(stage)
    
    shutil.move(f"dist/{APP_NAME}.app", f"{stage}/{APP_NAME}.app")
    shutil.move("ReadMe.txt", f"{stage}/ReadMe.txt")

    vol_icon_arg = f'--volicon "{ICON_FILE}"' if os.path.exists(ICON_FILE) else ""

    cmd = (
        f'create-dmg '
        f'--volname "{APP_NAME} Installer" '
        f'{vol_icon_arg} '
        f'--window-pos 200 120 '
        f'--window-size 600 400 '
        f'--icon-size 100 '
        f'--icon "{APP_NAME}.app" 150 190 '
        f'--hide-extension "{APP_NAME}.app" '
        f'--app-drop-link 450 190 '
        f'"{dmg_name}" '
        f'"{stage}"'
    )
    run(cmd)
    shutil.rmtree(stage)
    print(f"\n✅✅✅ 完美！{dmg_name} 已生成！")

if __name__ == "__main__":
    print("🚀 启动打包流程...")
    
    # 检查系统中的 ffmpeg 和 ffprobe
    system_ffmpeg = '/opt/homebrew/bin/ffmpeg'
    system_ffprobe = '/opt/homebrew/bin/ffprobe'
    
    if not os.path.exists(system_ffmpeg) or not os.path.exists(system_ffprobe):
        print("⚠️ 警告：系统中未找到 ffmpeg 或 ffprobe！")
        print("⚠️ 应用将使用内置的工具路径查找逻辑")
    else:
        print(f"✅ 检测到系统 ffmpeg: {system_ffmpeg}")
        print(f"✅ 检测到系统 ffprobe: {system_ffprobe}")
    
    # 1. 生成图标 (如果有 logo.png)
    make_icon()
    # 2. 生成引导和说明书
    create_files()
    # 3. 编译
    build()
    # 4. 封装
    package_dmg()