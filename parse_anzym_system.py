#!/usr/bin/env python3
import os

# Define your master directory and the explicitly isolated target sub-folders
MASTER_DIR = "/Workspaces/AnZym_Robot_System"
SUB_FOLDERS = ["anzym_gcs_ws", "anzym_green", "anzym_rosorin", "anzym_zumo"]

# Targeted extensions for configs, launch architectures, and firmware configurations
TARGET_EXTENSIONS = ('.py', '.yaml', '.yml', '.msg', '.srv', '.ino', '.cpp', '.h')
# Ignore standard heavy build/dependency artifacts to keep the block clean
IGNORE_DIRS = {'build', 'install', 'log', '.git', '__pycache__', 'node_modules'}

def is_valid_file(filename):
    return filename.endswith(TARGET_EXTENSIONS)

def generate_tree():
    print("### 📂 Codebase Directory Tree\n```text")
    print("AnZym_Robot_System/")
    for folder in SUB_FOLDERS:
        folder_path = os.path.join(MASTER_DIR, folder)
        if not os.path.exists(folder_path):
            print(f"    ├── {folder}/ [NOT FOUND]")
            continue
        print(f"    ├── {folder}/")
        
        for root, dirs, files in os.walk(folder_path):
            # Prune unwanted build and metadata directories in place
            dirs[:] = [d for d in dirs if d not in IGNORE_DIRS and not d.startswith('.')]
            
            # Calculate indent based on path depth relative to the sub-folder
            rel_path = os.path.relpath(root, folder_path)
            level = 0 if rel_path == '.' else rel_path.count(os.sep) + 1
            indent = "    │   " + "    " * level
            
            # Print directories
            if rel_path != '.':
                print(f"{indent}├── {os.path.basename(root)}/")
                
            # Print valid files inside directories
            file_indent = indent + "    " if rel_path != '.' else "    │   ├── "
            for f in files:
                if is_valid_file(f):
                    prefix = "├── " if rel_path != '.' else ""
                    print(f"{file_indent}{prefix}{f}")
    print("```\n---\n")

def aggregate_contents():
    print("### 📄 Codebase File Contents Summary\n")
    for folder in SUB_FOLDERS:
        folder_path = os.path.join(MASTER_DIR, folder)
        if not os.path.exists(folder_path):
            continue
            
        for root, _, files in os.walk(folder_path):
            for f in files:
                if is_valid_file(f):
                    full_path = os.path.join(root, f)
                    # Compute a clean path string relative to the master project directory
                    rel_path_master = os.path.relpath(full_path, MASTER_DIR)
                    
                    print(f"#### File: `{rel_path_master}`")
                    
                    # Set accurate code-block markdown highlighting rules
                    if f.endswith('.py'): lang = "python"
                    elif f.endswith(('.yaml', '.yml')): lang = "yaml"
                    elif f.endswith(('.ino', '.cpp', '.h')): lang = "cpp"
                    else: lang = "text"
                    
                    print(f"```{lang}")
                    try:
                        with open(full_path, 'r', encoding='utf-8', errors='ignore') as file_in:
                            print(file_in.read().strip())
                    except Exception as e:
                        print(f"# [ERROR] Failed to safely parse this file content: {str(e)}")
                    print("```\n")

if __name__ == "__main__":
    if not os.path.exists(MASTER_DIR):
        print(f"[CRITICAL ERROR] The path '{MASTER_DIR}' does not exist. Check your mount point or directory spelling.")
    else:
        generate_tree()
        aggregate_contents()
