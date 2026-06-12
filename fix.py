#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
import subprocess
from pathlib import Path
import sys

def run(cmd):
    subprocess.run(cmd, shell=True, check=False)

print("正在卸载冲突输入法...")
run("sudo apt remove -y ibus ibus-gtk ibus-gtk3 fcitx fcitx-bin fcitx-data -y")
run("sudo apt autoremove -y")

print("正在安装 fcitx5 输入法框架...")
run("sudo apt update")
run("sudo apt install -y fcitx5 fcitx5-modules fcitx5-frontend-gtk3 fcitx5-frontend-gtk4 fcitx5-frontend-qt5 fcitx5-frontend-qt6 fcitx5-chinese-addons fcitx5-pinyin")
run("sudo im-config -n fcitx5 -y")

print("正在配置系统全局输入法变量...")
env_str = '''GTK_IM_MODULE=fcitx5
QT_IM_MODULE=fcitx5
XMODIFIERS=@im=fcitx5
INPUT_METHOD=fcitx5
SDL_IM_MODULE=fcitx5
GLFW_IM_MODULE=ibus
FCITX5_UIMODE=classic
'''

with open("/tmp/env.txt", "w", encoding="utf-8") as f:
    f.write(env_str)

run("sudo cat /etc/environment >> /tmp/env.txt")
run("sudo mv /tmp/env.txt /etc/environment")

print("正在配置拼音为默认输入法...")
home = str(Path.home())
profile_dir = os.path.join(home, ".config", "fcitx5", "profile")
os.makedirs(profile_dir, exist_ok=True)

default_profile = os.path.join(profile_dir, "default")
with open(default_profile, "w", encoding="utf-8") as f:
    f.write('''[Groups/0]
Name=Default
DefaultIM=pinyin
[Groups/0/Items/0]
Name=keyboard-us
Layout=us
[Groups/0/Items/1]
Name=pinyin
[GroupOrder]
0=Default
''')

config_path = os.path.join(home, ".config", "fcitx5", "config")
with open(config_path, "w", encoding="utf-8") as f:
    f.write('''[UI]
DisplayStyle=Classic
[ClassicUI]
ShowInputWindow=1
ShowPreedit=1
ShowCandidate=1
FontSize=14
''')

xprofile = os.path.join(home, ".xprofile")
with open(xprofile, "w", encoding="utf-8") as f:
    f.write('''# Fcitx5 自动启动
export GTK_IM_MODULE=fcitx5
export QT_IM_MODULE=fcitx5
export XMODIFIERS=@im=fcitx5
fcitx5 -d
''')
run(f"chmod +x {xprofile}")

run("sudo mkdir -p /etc/xdg/autostart")
autostart = "/etc/xdg/autostart/fcitx5.desktop"
run(f'''sudo tee {autostart} > /dev/null <<'EOF'
[Desktop Entry]
Type=Application
Name=Fcitx5
Exec=fcitx5 -d
NoDisplay=true
X-GNOME-Autostart-Phase=Initialization
X-GNOME-AutoRestart=true
EOF''')

run("killall fcitx5 || true")
run("fcitx5 -d &")

# ===================== 重启选择弹窗（已修改：现在重启 / 稍后重启） =====================
print("\n==================================================")
print("✅ 输入法配置已全部完成！")
print("🔴 重要：请 **重启电脑** 后所有功能才能完全生效！")
print("🔑 中文切换快捷键：Ctrl + Space")
print("==================================================\n")

try:
    # 弹出选择对话框：两个按钮
    result = subprocess.run(
        [
            "zenity", "--question",
            "--title=中文输入法修复完成",
            "--text=✅ 配置已全部完成！\n\n重启后才能完全生效\n\n🔑 切换快捷键：Ctrl + Space",
            "--ok-label=现在重启",
            "--cancel-label=稍后重启"
        ],
        check=False
    )

    # 如果点了【现在重启】
    if result.returncode == 0:
        print("正在重启系统...")
        run("gnome-session-quit --reboot --force 2>/dev/null || systemctl reboot")

except Exception as e:
    print("提示：请手动重启电脑使配置生效")

input("\n按回车退出")
