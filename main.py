import pygame
import sys

pygame.init()

from game.core import GameCore
from ui.renderer import Renderer
from ui.menu import Menu, MenuState
from audio.sfx import SoundManager, SoundType, MusicType
from features.energy_system import EnergySystem, AbilityType
from features.special_cells import SpecialCellSystem
from features.save_manager import SaveManager
from features.daily_challenge import DailyChallengeManager
from features.skill_tree import SkillTreeManager, SkillType
from features.achievement import AchievementManager, AchievementCategory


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
        self.save_manager = SaveManager()
        self.daily_challenge_manager = DailyChallengeManager()
        self.skill_tree_manager = SkillTreeManager()
        self.skill_tree_manager.load_skill_tree()
        self.achievement_manager = AchievementManager()
        self.running = True
        self.in_menu = True
        self.mouse_pos = (0, 0)
        self.last_click_time = 0
        self.double_click_threshold = 300
        self.current_save_slot = 1
        self.is_daily_challenge = False
        
        self.menu.show(MenuState.MAIN)
        self._setup_menu_actions()
        if self.sound_manager:
            self.sound_manager.play_music(MusicType.MENU)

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
        if self.sound_manager:
            self.sound_manager.play_music(MusicType.GAME)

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
        if self.sound_manager:
            self.sound_manager.play_music(MusicType.MENU)

    def _save_game(self) -> None:
        board = self.core.get_board()
        if board:
            success = self.save_manager.save_game(
                board,
                self.core.get_difficulty(),
                self.core.get_mode(),
                self.core.get_time_elapsed(),
                self.current_save_slot
            )
            if success and self.sound_manager:
                self.sound_manager.play_sound(SoundType.SPECIAL_ACTIVATE)

    def _load_game(self) -> None:
        save_data = self.save_manager.load_game(self.current_save_slot)
        if save_data:
            board = self.save_manager.restore_board(save_data)
            if board:
                self.core.board = board
                self.core.difficulty = save_data["difficulty"]
                self.core.current_mode = save_data["mode"]
                self.core.game_started = True
                self.core.game_paused = False
                
                self.energy_system = EnergySystem()
                self.special_cell_system = SpecialCellSystem(board)
                
                self.in_menu = False
                self.menu.hide()
                if self.sound_manager:
                    self.sound_manager.play_music(MusicType.GAME)

    def _start_daily_challenge(self) -> None:
        challenge = self.daily_challenge_manager.generate_daily_challenge()
        board = self.daily_challenge_manager.create_board_from_challenge(challenge)
        
        self.core.board = board
        self.core.difficulty = "daily"
        self.core.current_mode = "classic"
        self.core.game_started = True
        self.core.game_paused = False
        
        self.energy_system = EnergySystem()
        self.special_cell_system = SpecialCellSystem(board)
        
        self.is_daily_challenge = True
        self.in_menu = False
        self.menu.hide()
        if self.sound_manager:
            self.sound_manager.play_music(MusicType.GAME)

    def _submit_daily_challenge_record(self, won: bool) -> None:
        if self.is_daily_challenge:
            self.daily_challenge_manager.submit_record(
                self.core.get_time_elapsed(),
                won
            )
            
            if won:
                streak = self.daily_challenge_manager.get_current_streak()
                unlocked_achievements = self.achievement_manager.check_daily_challenge_streak(streak)
                
                if unlocked_achievements:
                    for achievement in unlocked_achievements:
                        if achievement.reward.skill_points > 0:
                            self.skill_tree_manager.award_skill_points(achievement.reward.skill_points)
            
            self.is_daily_challenge = False

    def handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            elif event.type == pygame.MOUSEMOTION:
                self.mouse_pos = event.pos
                if self.menu.is_visible():
                    screen_size = self.renderer.screen.get_size()
                    self.menu.handle_mouse(self.mouse_pos, screen_size=screen_size)
            
            elif event.type == pygame.MOUSEBUTTONDOWN:
                self._handle_mouse_click(event)
            
            elif event.type == pygame.KEYDOWN:
                self._handle_key_press(event)

    def _handle_mouse_click(self, event) -> None:
        if self.menu.is_visible():
            screen_size = self.renderer.screen.get_size()
            self.menu.handle_mouse(self.mouse_pos, clicked=True, screen_size=screen_size)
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
                            if self.sound_manager:
                                self.sound_manager.play_sound(SoundType.CHORD)
                        else:
                            result = self.core.handle_click(x, y, 1)
                            if result == "game_over":
                                if self.sound_manager:
                                    self.sound_manager.play_sound(SoundType.EXPLOSION)
                            elif result == "shield_broken":
                                if self.sound_manager:
                                    self.sound_manager.play_sound(SoundType.SHIELD_BREAK)
                            elif result:
                                if self.sound_manager:
                                    self.sound_manager.play_sound(SoundType.REVEAL)
                        
                        self.last_click_time = current_time
                    
                    elif event.button == 3:
                        self.core.handle_click(x, y, 3)
                        if self.sound_manager:
                            self.sound_manager.play_sound(SoundType.FLAG)
                    
                    elif event.button == 2:
                        self.core.handle_click(x, y, 2)
                        if self.sound_manager:
                            self.sound_manager.play_sound(SoundType.CHORD)
                    
                    if self.special_cell_system:
                        effect = self.special_cell_system.activate_special_cell(x, y)
                        if effect:
                            if self.sound_manager:
                                self.sound_manager.play_sound(SoundType.SPECIAL_ACTIVATE)
                            
                            cell_type = effect
                            achievement = self.achievement_manager.check_special_cell_usage(cell_type)
                            if achievement and achievement.reward.skill_points > 0:
                                self.skill_tree_manager.award_skill_points(achievement.reward.skill_points)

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
                if self.sound_manager:
                    self.sound_manager.play_sound(SoundType.ABILITY_USE)
        
        elif event.key == pygame.K_2:
            if self.energy_system and not self.in_menu:
                self.energy_system.use_ability(AbilityType.SAFE_STEP)
                if self.sound_manager:
                    self.sound_manager.play_sound(SoundType.ABILITY_USE)
        
        elif event.key == pygame.K_3:
            if self.energy_system and not self.in_menu:
                self.energy_system.use_ability(AbilityType.EXTRA_LIFE)
                if self.sound_manager:
                    self.sound_manager.play_sound(SoundType.ABILITY_USE)
        
        elif event.key == pygame.K_s:
            if not self.in_menu and not self.core.is_game_over():
                self._save_game()
        
        elif event.key == pygame.K_l:
            if not self.in_menu:
                self._load_game()

    def update(self, dt: float) -> None:
        try:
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
                        if self.sound_manager:
                            self.sound_manager.play_sound(SoundType.VICTORY)
                        skill_points = 10 if self.is_daily_challenge else 5
                        self.skill_tree_manager.award_skill_points(skill_points)
                        
                        board = self.core.get_board()
                        if board:
                            flags_used = sum(1 for row in board.cells for cell in row if cell.is_flagged)
                            unlocked_achievements = self.achievement_manager.check_game_completion(
                                won=won,
                                difficulty=self.core.get_difficulty(),
                                mode=self.core.get_mode(),
                                time_elapsed=self.core.get_time_elapsed(),
                                flags_used=flags_used
                            )
                            
                            if self.core.get_mode() == "survival":
                                survival_achievements = self.achievement_manager.check_survival_mines(
                                    board.survival_mode_mines_added
                                )
                                unlocked_achievements.extend(survival_achievements)
                            
                            if unlocked_achievements:
                                for achievement in unlocked_achievements:
                                    if achievement.reward.skill_points > 0:
                                        self.skill_tree_manager.award_skill_points(achievement.reward.skill_points)
                    self._submit_daily_challenge_record(won)
                    self.menu.show(MenuState.GAME_OVER)
        except Exception as e:
            print(f"更新游戏状态时发生错误: {e}")
            import traceback
            traceback.print_exc()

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
        try:
            while self.running:
                dt = self.renderer.clock.tick(60) / 1000.0
                
                self.handle_events()
                self.update(dt)
                self.render()
        except Exception as e:
            print(f"游戏运行时发生错误: {e}")
            import traceback
            traceback.print_exc()
        finally:
            pygame.quit()
            sys.exit()


def main():
    game = Game()
    game.run()


if __name__ == "__main__":
    main()