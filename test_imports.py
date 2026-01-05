import sys

print("开始测试导入...")

try:
    print("1. 导入 pygame...")
    import pygame
    print("   ✓ pygame 导入成功")
except Exception as e:
    print(f"   ✗ pygame 导入失败: {e}")
    sys.exit(1)

try:
    print("2. 导入 game.core...")
    from game.core import GameCore
    print("   ✓ game.core 导入成功")
except Exception as e:
    print(f"   ✗ game.core 导入失败: {e}")
    sys.exit(1)

try:
    print("3. 导入 ui.renderer...")
    from ui.renderer import Renderer
    print("   ✓ ui.renderer 导入成功")
except Exception as e:
    print(f"   ✗ ui.renderer 导入失败: {e}")
    sys.exit(1)

try:
    print("4. 导入 ui.menu...")
    from ui.menu import Menu, MenuState
    print("   ✓ ui.menu 导入成功")
except Exception as e:
    print(f"   ✗ ui.menu 导入失败: {e}")
    sys.exit(1)

try:
    print("5. 导入 audio.sfx...")
    from audio.sfx import SoundManager, SoundType, MusicType
    print("   ✓ audio.sfx 导入成功")
except Exception as e:
    print(f"   ✗ audio.sfx 导入失败: {e}")
    sys.exit(1)

try:
    print("6. 导入 features.energy_system...")
    from features.energy_system import EnergySystem, AbilityType
    print("   ✓ features.energy_system 导入成功")
except Exception as e:
    print(f"   ✗ features.energy_system 导入失败: {e}")
    sys.exit(1)

try:
    print("7. 导入 features.special_cells...")
    from features.special_cells import SpecialCellSystem
    print("   ✓ features.special_cells 导入成功")
except Exception as e:
    print(f"   ✗ features.special_cells 导入失败: {e}")
    sys.exit(1)

print("\n所有模块导入成功！")

print("\n开始测试 Game 类初始化...")
try:
    print("1. 初始化 GameCore...")
    core = GameCore()
    print("   ✓ GameCore 初始化成功")
except Exception as e:
    print(f"   ✗ GameCore 初始化失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

try:
    print("2. 初始化 Renderer...")
    renderer = Renderer()
    print("   ✓ Renderer 初始化成功")
except Exception as e:
    print(f"   ✗ Renderer 初始化失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

try:
    print("3. 初始化 Menu...")
    menu = Menu()
    print("   ✓ Menu 初始化成功")
except Exception as e:
    print(f"   ✗ Menu 初始化失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

try:
    print("4. 初始化 SoundManager...")
    sound_manager = SoundManager()
    print("   ✓ SoundManager 初始化成功")
except Exception as e:
    print(f"   ✗ SoundManager 初始化失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n所有组件初始化成功！")
print("\n游戏应该可以正常运行了。")
