import pygame
import sys

pygame.init()

try:
    print("正在导入模块...")
    from game.core import GameCore
    print("GameCore 导入成功")
    
    from ui.renderer import Renderer
    print("Renderer 导入成功")
    
    from ui.menu import Menu, MenuState
    print("Menu 导入成功")
    
    from audio.sfx import SoundManager, SoundType, MusicType
    print("SoundManager 导入成功")
    
    from features.energy_system import EnergySystem, AbilityType
    print("EnergySystem 导入成功")
    
    from features.special_cells import SpecialCellSystem
    print("SpecialCellSystem 导入成功")
    
    print("\n正在初始化游戏核心...")
    core = GameCore()
    print("游戏核心初始化成功")
    
    print("正在初始化渲染器...")
    renderer = Renderer()
    print("渲染器初始化成功")
    
    print("正在初始化菜单...")
    menu = Menu()
    print("菜单初始化成功")
    
    print("正在初始化声音管理器...")
    sound_manager = SoundManager()
    print("声音管理器初始化成功")
    
    print("正在显示主菜单...")
    menu.show(MenuState.MAIN)
    print("主菜单显示成功")
    
    print("\n正在测试渲染...")
    renderer.clear_screen()
    menu.draw(renderer.screen, renderer)
    renderer.flip()
    print("渲染测试成功")
    
    print("\n等待3秒后退出...")
    pygame.time.wait(3000)
    
    print("所有测试完成！")
    
except Exception as e:
    print(f"错误: {e}")
    import traceback
    traceback.print_exc()

pygame.quit()
sys.exit()