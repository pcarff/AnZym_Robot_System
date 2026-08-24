#!/usr/bin/env python3
import os

MASTER_DIR = "/Workspaces/AnZym_Robot_System"
SUB_FOLDERS = ["anzym_gcs_ws", "anzym_green", "anzym_rosorin", "anzym_zumo"]

# Narrow focus to core ROS2 configuration and deployment files only
TARGET_EXTENSIONS = ('.msg', '.srv', '.ino')
TARGET_KEYWORDS = ('launch', 'config', 'param', 'driver', 'lifecycle')
IGNORE_DIRS = {'build', 'install', 'log', '.git', '__pycache__', 'node_modules', '.venv', 'site-packages', 'Tutorial video', 'docs'}

def is_valid_file(filename):
    lower_name = filename.lower()
    if filename.endswith(TARGET_EXTENSIONS):
        return True
    if filename.endswith(('.py', '.yaml', '.yml')) and any(kw in lower_name for kw in TARGET_KEYWORDS):
        return True
    return False

def aggregate_contents():
    print("### 📂 Filtered Project Configurations for `/Workspaces/AnZym_Robot_System`")
    for folder in SUB_FOLDERS:
        folder_path = os.path.join(MASTER_DIR, folder)
        if not os.path.exists(folder_path):
            continue
        for root, dirs, files in os.walk(folder_path):
            dirs[:] = [d for d in dirs if d not in IGNORE_DIRS and not d.startswith('.')]
            for f in files:
                if is_valid_file(f):
                    full_path = os.path.join(root, f)
                    rel_path = os.path.relpath(full_path, MASTER_DIR)
                    print(f"\n#### File: `{rel_path}`")
                    lang = "python" if f.endswith('.py') else ("yaml" if f.endswith(('.yaml', '.yml')) else "cpp")
                    print(f"```{lang}")
                    try:
                        with open(full_path, 'r', encoding='utf-8', errors='ignore') as file_in:
                            print(file_in.read().strip())
                    except Exception as e:
                        print(f"# [ERROR] Failed to read file: {str(e)}")
                    print("```")

if __name__ == "__main__":
    if os.path.exists(MASTER_DIR):
        aggregate_contents()
