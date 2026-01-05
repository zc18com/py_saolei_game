import os
import subprocess
import shutil

def build_game():
    print("开始打包游戏...")
    
    build_dir = "build"
    dist_dir = "dist"
    
    if os.path.exists(build_dir):
        shutil.rmtree(build_dir)
    if os.path.exists(dist_dir):
        shutil.rmtree(dist_dir)
    
    pyinstaller_cmd = [
        "pyinstaller",
        "--name=扫雷游戏",
        "--windowed",
        "--onefile",
        "--clean",
        "--noconfirm",
        "--add-data", "audio;audio",
        "--add-data", "achievements;achievements",
        "--add-data", "skill_trees;skill_trees",
        "--hidden-import=pygame",
        "--hidden-import=pygame.mixer",
        "--hidden-import=pygame.font",
        "main.py"
    ]
    
    print("执行 PyInstaller 命令...")
    print(" ".join(pyinstaller_cmd))
    
    try:
        subprocess.run(pyinstaller_cmd, check=True)
        print("\n打包成功！")
        print(f"可执行文件位于: {os.path.join(dist_dir, '扫雷游戏.exe')}")
    except subprocess.CalledProcessError as e:
        print(f"\n打包失败: {e}")
        return False
    
    return True

if __name__ == "__main__":
    build_game()
