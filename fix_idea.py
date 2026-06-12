#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修复 JetBrains IDEA (解压版) 无法输入中文的问题
原理：创建带输入法环境变量的 .desktop 启动文件
"""
import subprocess
import os


def run(cmd):
    subprocess.run(cmd, shell=True, check=False)


def detect_im_module():
    """检测当前运行的输入法框架"""
    r = subprocess.run(["pgrep", "-x", "fcitx5"], capture_output=True)
    if r.returncode == 0:
        return "fcitx5"
    r = subprocess.run(["pgrep", "-x", "fcitx"], capture_output=True)
    if r.returncode == 0:
        return "fcitx"
    return "fcitx5"


print("🔧 正在修复 IDEA 无法输入中文...")

im = detect_im_module()
print(f"   检测到输入法框架: {im}")

# ==================== IDEA 路径 ====================
IDEA_HOME = os.path.expanduser("~/developments/tools/idea-IU")
IDEA_SH = os.path.join(IDEA_HOME, "bin", "idea.sh")

if not os.path.isfile(IDEA_SH):
    print(f"❌ 未找到 IDEA 启动脚本: {IDEA_SH}")
    print("   请修改脚本中的 IDEA_HOME 路径")
    input("\n按回车退出")
    exit(1)

# ==================== 1. 创建 .desktop 文件 ====================
desktop_dir = os.path.expanduser("~/.local/share/applications")
os.makedirs(desktop_dir, exist_ok=True)
desktop_file = os.path.join(desktop_dir, "jetbrains-idea.desktop")

desktop_content = f"""[Desktop Entry]
Type=Application
Name=IntelliJ IDEA Ultimate
Comment=JetBrains IntelliJ IDEA Ultimate Edition
Icon={IDEA_HOME}/bin/idea.svg
Exec=env GTK_IM_MODULE={im} QT_IM_MODULE={im} XMODIFIERS=@im={im} {IDEA_SH} %F
Terminal=false
Categories=Development;IDE;
StartupNotify=true
StartupWMClass=jetbrains-idea
"""

with open(desktop_file, "w", encoding="utf-8") as f:
    f.write(desktop_content)

run(f"chmod +x {desktop_file}")
print(f"   ✅ 已创建 .desktop: {desktop_file}")

# ==================== 2. 确保 .xprofile 有环境变量（去重） ====================
xprofile = os.path.expanduser("~/.xprofile")
im_env_lines = [
    f"export GTK_IM_MODULE={im}",
    f"export QT_IM_MODULE={im}",
    f"export XMODIFIERS=@im={im}",
]

existing = ""
if os.path.exists(xprofile):
    with open(xprofile, "r", encoding="utf-8") as f:
        existing = f.read()

need_write = [line for line in im_env_lines if line not in existing]

if need_write:
    with open(xprofile, "a", encoding="utf-8") as f:
        f.write("\n# Fcitx5 输入法环境变量（fix_idea 自动添加）\n")
        for line in need_write:
            f.write(line + "\n")
    print("   ✅ .xprofile 环境变量已补充")
else:
    print("   ℹ️  .xprofile 环境变量已存在")

# ==================== 3. 更新桌面数据库 ====================
run(f"update-desktop-database {desktop_dir} 2>/dev/null")

# ==================== 完成 ====================
print()
print("=" * 50)
print("✅ IDEA 中文输入修复完成！")
print()
print("📌 请执行以下操作：")
print("   1. 完全关闭 IDEA（File → Exit）")
print("   2. 从应用菜单搜索 'IntelliJ IDEA' 启动")
print("      或双击桌面图标启动")
print("   3. 如果仍不行，注销并重新登录")
print()
print(f"   输入法模块: {im}")
print(f"   启动方式: {IDEA_SH}")
print("=" * 50)

input("\n按回车退出")
