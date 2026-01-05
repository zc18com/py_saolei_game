import pygame
import sys

print("正在初始化pygame...")
pygame.init()
print("pygame初始化成功")

from game.core import GameCore
from ui.renderer import Renderer
from ui.menu import Menu, MenuState
from audio.sfx import SoundManager, SoundType, MusicType
from features.energy_system import EnergySystem, AbilityType
from features.special_cells import SpecialCellSystem

print("所有模块导入成功")

print("正在创建游戏对象...")
game = GameCore()
print("游戏核心创建成功")

renderer = Renderer()
print("渲染器创建成功")

menu = Menu()
print("菜单创建成功")

print("正在显示主菜单...")
menu.show(MenuState.MAIN)
print("主菜单显示成功")

print("正在测试事件循环...")
for i in range(60):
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
        print(f"已运行 {i} 帧")

print("事件循环测试完成")
pygame.quit()
sys.exit()