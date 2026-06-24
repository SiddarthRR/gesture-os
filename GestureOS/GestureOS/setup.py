#!/usr/bin/env python3
"""
GestureOS Setup Script — run this once before main.py
"""
import os
import platform
import subprocess
import sys


def run(cmd):
    print(f"  → {' '.join(cmd)}")
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"  ⚠  {result.stderr.strip()[:300]}")
    return result.returncode


def install_requirements(req_file):
    if not os.path.exists(req_file):
        print(f"Requirements file not found: {req_file}")
        return 1
    print("Installing core dependencies from requirements.txt...")
    return run([sys.executable, "-m", "pip", "install", "-r", req_file, "-q"])


def main():
    print("╔══════════════════════════════════════╗")
    print("║     GestureOS  Setup  🔧              ║")
    print("╚══════════════════════════════════════╝\n")
    os_name = platform.system()
    py = sys.executable
    print(f"Python : {sys.version.split()[0]}")
    print(f"OS     : {os_name}\n")

    script_dir = os.path.dirname(os.path.abspath(__file__))
    req_path = os.path.join(script_dir, "requirements.txt")

    if install_requirements(req_path) != 0:
        print("\n⚠ Setup failed while installing packages. Please check your network and Python environment.")
        sys.exit(1)

    if os_name == "Windows":
        print("\nWindows — pycaw/comtypes are required for volume control.")
        run([py, "-m", "pip", "install", "pycaw", "comtypes", "-q"])
    elif os_name == "Darwin":
        print("\nmacOS — volume control uses osascript (built-in).")
    elif os_name == "Linux":
        print("\nLinux — volume control uses amixer.")
        print("  If amixer is missing: sudo apt install alsa-utils")
        print("  For pyautogui on Linux: sudo apt install python3-xlib scrot")

    print("\n✅ Setup complete!")
    print(f"\nRun:  {py} main.py\n")


if __name__ == "__main__":
    main()
