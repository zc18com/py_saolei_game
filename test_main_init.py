import pygame
import sys

pygame.init()

print("开始测试main.py的初始化...")

from game.core import GameCore
from ui.renderer import Renderer
from ui.menu import Menu, MenuState
from audio.sfx import SoundManager, SoundType, MusicType
from features.energy_system import EnergySystem, AbilityType
from features.special_cells import SpecialCellSystem

print("步骤1: 导入所有模块... 完成")

print("步骤2: 创建GameCore...")
core = GameCore()
print("GameCore创建成功")

print("步骤3: 创建Renderer...")
renderer = Renderer()
print("Renderer创建成功")

print("步骤4: 创建Menu...")
menu = Menu()
print("Menu创建成功")

print("步骤5: 创建SoundManager...")
try:
    sound_manager = SoundManager()
    print("SoundManager创建成功")
except Exception as e:
    print(f"SoundManager创建失败: {e}")
    sound_manager = None

print("步骤6: 显示主菜单...")
menu.show(MenuState.MAIN)
print("主菜单显示成功")

print("步骤7: 设置菜单动作...")
menu.menu_items[MenuState.DIFFICULTY][0].action = lambda: print("简单模式")
menu.menu_items[MenuState.DIFFICULTY][1].action = lambda: print("中等模式")
menu.menu_items[MenuState.DIFFICULTY][2].action = lambda: print("困难模式")
menu.menu_items[MenuState.DIFFICULTY][3].action = lambda: print("自定义模式")

menu.menu_items[MenuState.MODE][0].action = lambda: print("经典模式")
menu.menu_items[MenuState.MODE][1].action = lambda: print("时间旅行模式")
menu.menu_items[MenuState.MODE][2].action = lambda: print("解谜模式")
menu.menu_items[MenuState.MODE][3].action = lambda: print("生存模式")

menu.menu_items[MenuState.PAUSE][0].action = lambda: print("继续游戏")
menu.menu_items[MenuState.PAUSE][1].action = lambda: print("重新开始")
menu.menu_items[MenuState.PAUSE][2].action = lambda: print("返回菜单")

menu.menu_items[MenuState.GAME_OVER][0].action = lambda: print("重新开始")
menu.menu_items[MenuState.GAME_OVER][1].action = lambda: print("返回菜单")
print("菜单动作设置成功")

print("步骤8: 播放菜单音乐...")
if sound_manager:
    sound_manager.play_music(MusicType.MENU)
    print("菜单音乐播放成功")
else:
    print("声音管理器未初始化，跳过音乐播放")

print("步骤9: 测试渲染循环...")
for i in range(30):
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            print("收到退出事件")
            pygame.quit()
            sys.exit()
    
    renderer.clear_screen()
    menu.draw(renderer.screen, renderer)
    renderer.flip()
    renderer.clock.tick(60)
    
    if i % 10 == 0:
        print(f"已渲染 {i} 帧")

print("步骤10: 停止音乐...")
if sound_manager:
    sound_manager.stop_music()
    print("音乐停止成功")

print("所有测试完成！")
pygame.quit()
sys.exit()