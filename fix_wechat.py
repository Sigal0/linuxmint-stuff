#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import subprocess
import os

def run(cmd):
	subprocess.run(cmd, shell=True, check=False)

print("🔧 正在修复微信无法输入中文...")

# 1. 修复微信启动文件环境变量
run("sudo sed -i 's|^Exec=.*|Exec=env GTK_IM_MODULE=fcitx QT_IM_MODULE=fcitx XMODIFIERS=@im=fcitx /usr/bin/wechat %U|' /usr/share/applications/wechat.desktop")

# 2. 写入全局环境变量
path = os.path.expanduser("~/.xprofile")
with open(path, "a", encoding="utf-8") as f:
	f.write("""
		export GTK_IM_MODULE=fcitx
		export QT_IM_MODULE=fcitx
		export XMODIFIERS=@im=fcitx
		""")

run("chmod +x ~/.xprofile")
run("source ~/.xprofile")

# 3. 重启微信
run("pkill wechat 2>/dev/null")
run("nohup wechat >/dev/null 2>&1 &")

print("✅ 修复完成！微信已重启，现在可以输入中文了。")
print("💡 如仍不行，请注销/重启一次系统。")

# 防止自动关闭
input("\n按回车退出")
