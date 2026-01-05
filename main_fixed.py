import pygame
import sys

pygame.init()

from game.core import GameCore
from ui.renderer import Renderer
from ui.menu import Menu, MenuState
from audio.sfx import SoundManager, SoundType, MusicType
from features.energy_system import EnergySystem, AbilityType
from features.special_cells import SpecialCellSystem


class Game:
    def __init__(self):
        self.core = GameCore()
        self.renderer = Renderer()
        self.menu = Menu()
        # self.sound_manager = SoundManager()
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
        # self.sound_manager.play_music(MusicType.MENU)

    def _setup_menu_actions(self) -> None:
        self.menu.menu_items[MenuState.DIFFICULTY][0].action = lambda: self._start_game("easy")
        self.menu.menu_items[MenuState.DIFFICULTY][1].action = lambda: self._start_game("medium")
        self.menu.menu_items[MenuState.DIFFICULTY][2].action = lambda: self._start_game("hard")
        self.menu.menu_items[MenuState.DIFFICULTY][3].action = lambda: self._start_game("custom")
        
        self.menu.menu_items[MenuState.MODE][0].action = lambda: self._set_mode("classic")
        self.menu.menu_items[MenuState.MODE][1].action = lambda: self._set_mode("time_travel")
        self.menu.menu_items[MenuState.MODE][2].action = lambda: self._set_mode("puzzle")
        self.menu.menu_items[MenuState.MODE][3].action = lambda: self._set_mode("survival")
        
        self.menu.menu_items[MenuState.PAUSE][0].action = self._resume_game
        self.menu.menu_items[MenuState.PAUSE][1].action = self._restart_game
        self.menu.menu_items[MenuState.PAUSE][2].action = self._return_to_menu
        
        self.menu.menu_items[MenuState.GAME_OVER][0].action = self._restart_game
        self.menu.menu_items[MenuState.GAME_OVER][1].action = self._return_to_menu

    def _start_game(self, difficulty: str) -> None:
        self.core.start_game(difficulty, self.core.get_mode())
        board = self.core.get_board()
        
        if board:
            self.energy_system = EnergySystem()
            self.special_cell_system = SpecialCellSystem(board)
            self.renderer.adjust_board_size(board.width, board.height)
        
        self.in_menu = False
        self.menu.hide()
        # self.sound_manager.play_music(MusicType.GAME)

    def _set_mode(self, mode: str) -> None:
        self.core.set_mode(mode)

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
        # self.sound_manager.play_music(MusicType.MENU)

    def handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            elif event.type == pygame.MOUSEMOTION:
                self.mouse_pos = event.pos
                if self.menu.is_visible():
                    self.menu.handle_mouse(self.mouse_pos)
            
            elif event.type == pygame.MOUSEBUTTONDOWN:
                self._handle_mouse_click(event)
            
            elif event.type == pygame.KEYDOWN:
                self._handle_key_press(event)

    def _handle_mouse_click(self, event) -> None:
        if self.menu.is_visible():
            self.menu.handle_mouse(self.mouse_pos, clicked=True)
            return
        
        if not self.in_menu:
            board = self.core.get_board()
            if board:
                cell_pos = self.renderer.get_cell_at_position(self.mouse_pos, board)
                
                if cell_pos:
                    x, y = cell_pos
                    
                    if event.button == 1:
                        current_time = pygame.time.get_ticks()
                        if current_time - self.last_click_time < self.double_click_threshold:
                            self.core.handle_click(x, y, 2)
                            # self.sound_manager.play_sound(SoundType.CHORD)
                        else:
                            result = self.core.handle_click(x, y, 1)
                            if result == "game_over":
                                pass
                            elif result == "shield_broken":
                                pass
                            elif result:
                                pass
                        
                        self.last_click_time = current_time
                    
                    elif event.button == 3:
                        self.core.handle_click(x, y, 3)
                        # self.sound_manager.play_sound(SoundType.FLAG)
                    
                    elif event.button == 2:
                        self.core.handle_click(x, y, 2)
                        # self.sound_manager.play_sound(SoundType.CHORD)
                    
                    if self.special_cell_system:
                        effect = self.special_cell_system.activate_special_cell(x, y)
                        if effect:
                            pass

    def _handle_key_press(self, event) -> None:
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
        
        elif event.key == pygame.K_r:
            if not self.in_menu:
                self._restart_game()
        
        elif event.key == pygame.K_1:
            if self.energy_system and not self.in_menu:
                self.energy_system.use_ability(AbilityType.RADAR)
                # self.sound_manager.play_sound(SoundType.ABILITY_USE)
        
        elif event.key == pygame.K_2:
            if self.energy_system and not self.in_menu:
                self.energy_system.use_ability(AbilityType.SAFE_STEP)
                # self.sound_manager.play_sound(SoundType.ABILITY_USE)
        
        elif event.key == pygame.K_3:
            if self.energy_system and not self.in_menu:
                self.energy_system.use_ability(AbilityType.EXTRA_LIFE)
                # self.sound_manager.play_sound(SoundType.ABILITY_USE)

    def update(self, dt: float) -> None:
        self.core.update(dt)
        self.renderer.update(dt)
        
        if self.energy_system:
            self.energy_system.update(dt)
        
        if self.special_cell_system:
            self.special_cell_system.update(dt)
        
        if self.core.is_game_over():
            if not self.menu.is_visible():
                won = self.core.is_game_won()
                if won:
                    pass
                self.menu.show(MenuState.GAME_OVER)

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
        while self.running:
            dt = self.renderer.clock.tick(60) / 1000.0
            
            self.handle_events()
            self.update(dt)
            self.render()
        
        pygame.quit()
        sys.exit()


def main():
    game = Game()
    game.run()


if __name__ == "__main__":
    main()
