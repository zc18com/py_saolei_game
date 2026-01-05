import pygame
import sys

pygame.init()

from game.core import GameCore
from ui.renderer import Renderer
from ui.menu import Menu, MenuState
from audio.sfx import SoundManager, SoundType, MusicType
from features.energy_system import EnergySystem, AbilityType
from features.special_cells import SpecialCellSystem

print("正在初始化游戏...")
core = GameCore()
renderer = Renderer()
menu = Menu()

try:
    sound_manager = SoundManager()
except Exception as e:
    print(f"声音管理器初始化失败: {e}")
    sound_manager = None

menu.show(MenuState.MAIN)
print("游戏初始化完成！")

print("开始主循环...")
frame_count = 0
running = True

while running:
    dt = renderer.clock.tick(60) / 1000.0
    frame_count += 1
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            print("收到退出事件")
            running = False
    
    renderer.clear_screen()
    menu.draw(renderer.screen, renderer)
    renderer.flip()
    
    if frame_count % 60 == 0:
        print(f"游戏运行中... 帧数: {frame_count}")
    
    if frame_count >= 300:
        print("测试完成，退出游戏")
        running = False

print("游戏退出")
pygame.quit()
sys.exit()