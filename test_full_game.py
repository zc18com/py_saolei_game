import pygame
import sys

pygame.init()

print("开始测试main.py的完整执行流程...")

from game.core import GameCore
from ui.renderer import Renderer
from ui.menu import Menu, MenuState
from audio.sfx import SoundManager, SoundType, MusicType
from features.energy_system import EnergySystem, AbilityType
from features.special_cells import SpecialCellSystem

print("所有模块导入成功")

print("正在创建Game类实例...")
class Game:
    def __init__(self):
        self.core = GameCore()
        self.renderer = Renderer()
        self.menu = Menu()
        try:
            self.sound_manager = SoundManager()
        except Exception as e:
            print(f"声音管理器初始化失败: {e}")
            self.sound_manager = None
        self.energy_system = None
        self.special_cell_system = None
        self.running = True
        self.in_menu = True
        self.mouse_pos = (0, 0)
        self.last_click_time = 0
        self.double_click_threshold = 300
        
        self.menu.show(MenuState.MAIN)
        self._setup_menu_actions()
        if self.sound_manager:
            self.sound_manager.play_music(MusicType.MENU)

    def _setup_menu_actions(self) -> None:
        self.menu.menu_items[MenuState.DIFFICULTY][0].action = lambda: print("简单模式")
        self.menu.menu_items[MenuState.DIFFICULTY][1].action = lambda: print("中等模式")
        self.menu.menu_items[MenuState.DIFFICULTY][2].action = lambda: print("困难模式")
        self.menu.menu_items[MenuState.DIFFICULTY][3].action = lambda: print("自定义模式")
        
        self.menu.menu_items[MenuState.MODE][0].action = lambda: print("经典模式")
        self.menu.menu_items[MenuState.MODE][1].action = lambda: print("时间旅行模式")
        self.menu.menu_items[MenuState.MODE][2].action = lambda: print("解谜模式")
        self.menu.menu_items[MenuState.MODE][3].action = lambda: print("生存模式")
        
        self.menu.menu_items[MenuState.PAUSE][0].action = self._resume_game
        self.menu.menu_items[MenuState.PAUSE][1].action = self._restart_game
        self.menu.menu_items[MenuState.PAUSE][2].action = self._return_to_menu
        
        self.menu.menu_items[MenuState.GAME_OVER][0].action = self._restart_game
        self.menu.menu_items[MenuState.GAME_OVER][1].action = self._return_to_menu

    def _resume_game(self) -> None:
        self.core.resume_game()
        self.menu.hide()

    def _restart_game(self) -> None:
        self.core.restart_game()
        board = self.core.get_board()
        
        if board:
            self.energy_system = EnergySystem()
            self.special_cell_system = SpecialCellSystem(board)
        
        self.in_menu = False
        self.menu.hide()

    def _return_to_menu(self) -> None:
        self.in_menu = True
        self.menu.show(MenuState.MAIN)
        if self.sound_manager:
            self.sound_manager.play_music(MusicType.MENU)

    def handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            elif event.type == pygame.MOUSEMOTION:
                self.mouse_pos = event.pos
                if self.menu.is_visible():
                    self.menu.handle_mouse(self.mouse_pos)
            
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if self.menu.is_visible():
                    self.menu.handle_mouse(self.mouse_pos, clicked=True)
            
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if self.in_menu:
                        if self.menu.is_visible():
                            self.menu.hide()
                        else:
                            self.running = False
                    else:
                        if not self.core.is_game_over():
                            self.core.pause_game()
                            self.menu.show(MenuState.PAUSE)
                elif self.menu.is_visible():
                    self.menu.handle_key(event.key)

    def update(self, dt: float) -> None:
        self.core.update(dt)
        self.renderer.update(dt)
        
        if self.energy_system:
            self.energy_system.update(dt)
        
        if self.special_cell_system:
            self.special_cell_system.update(dt)

    def render(self) -> None:
        self.renderer.clear_screen()
        
        if self.in_menu or self.menu.is_visible():
            if not self.in_menu:
                board = self.core.get_board()
                if board:
                    self.renderer.draw_board(board, self.mouse_pos)
                    self.renderer.draw_hud(
                        self.core.get_time_elapsed(),
                        self.core.get_remaining_mines(),
                        self.core.get_mode()
                    )
                    
                    if self.energy_system:
                        self.renderer.draw_powerup_bar(
                            self.energy_system.current_energy,
                            self.energy_system.max_energy
                        )
            
            self.menu.draw(self.renderer.screen, self.renderer)
        else:
            board = self.core.get_board()
            if board:
                self.renderer.draw_board(board, self.mouse_pos)
                self.renderer.draw_hud(
                    self.core.get_time_elapsed(),
                    self.core.get_remaining_mines(),
                    self.core.get_mode()
                )
                
                if self.energy_system:
                    self.renderer.draw_powerup_bar(
                        self.energy_system.current_energy,
                        self.energy_system.max_energy
                    )
        
        self.renderer.flip()

    def run(self) -> None:
        print("开始主循环...")
        frame_count = 0
        while self.running:
            dt = self.renderer.clock.tick(60) / 1000.0
            frame_count += 1
            
            if frame_count % 60 == 0:
                print(f"游戏运行中... 帧数: {frame_count}")
            
            self.handle_events()
            self.update(dt)
            self.render()
            
            if frame_count >= 300:
                print("测试完成，退出游戏")
                self.running = False
        
        print("游戏退出")
        pygame.quit()
        sys.exit()

print("Game类定义完成")

print("正在创建游戏实例...")
game = Game()
print("游戏实例创建成功")

print("正在运行游戏...")
game.run()