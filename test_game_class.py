import pygame
import sys

pygame.init()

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

print("步骤7: 测试渲染循环...")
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

print("步骤8: 测试声音播放...")
if sound_manager:
    sound_manager.play_sound(SoundType.CLICK)
    pygame.time.wait(100)
    print("声音播放测试成功")
else:
    print("声音管理器未初始化，跳过声音测试")

print("步骤9: 测试音乐播放...")
if sound_manager:
    sound_manager.play_music(MusicType.MENU)
    pygame.time.wait(1000)
    sound_manager.stop_music()
    print("音乐播放测试成功")
else:
    print("声音管理器未初始化，跳过音乐测试")

print("所有测试完成！")
pygame.quit()
sys.exit()