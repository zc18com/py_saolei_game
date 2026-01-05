from game.board import GameBoard
from typing import Optional, List, Tuple


class SurvivalMode:
    def __init__(self, width: int, height: int, initial_mine_count: int, 
                 add_interval: float = 15.0):
        self.board = GameBoard(width, height, initial_mine_count, "survival")
        self.initial_mine_count = initial_mine_count
        self.add_interval = add_interval
        self.first_click = True
        self.game_over = False
        self.game_won = False
        self.mines_added_count = 0
        self.click_count = 0
        self.flag_count = 0
        self.start_time = 0.0
        self.end_time = 0.0
        self.survival_time = 0.0
        self.max_survival_time = 0.0
        self.mines_added_history: List[Tuple[float, int]] = []
        self.board.survival_mode_interval = add_interval
        self.board.survival_mode_mines_added = 0

    def handle_click(self, x: int, y: int, button: int) -> Optional[str]:
        if self.game_over:
            return None
        
        if button == 1:
            return self._handle_left_click(x, y)
        elif button == 3:
            return self._handle_right_click(x, y)
        elif button == 2:
            return self._handle_middle_click(x, y)
        
        return None

    def _handle_left_click(self, x: int, y: int) -> Optional[str]:
        if self.first_click:
            self.start_time = self.board.time_elapsed
            self.first_click = False
        
        success, effect = self.board.reveal_cell(x, y)
        
        if success:
            self.click_count += 1
            
            if effect == "safe_zone":
                return "safe_zone_activated"
            elif effect == "shield":
                return "shield_activated"
            elif effect == "color_change":
                return "color_change_activated"
            elif effect == "scan":
                return "scan_activated"
            elif effect == "teleport":
                return "teleport_activated"
            
            if self.board.game_won:
                self.game_won = True
                self.game_over = True
                self.end_time = self.board.time_elapsed
                self.survival_time = self.end_time - self.start_time
                self.max_survival_time = max(self.max_survival_time, self.survival_time)
                return "victory"
            
            return "revealed"
        
        if effect == "game_over":
            self.game_over = True
            self.end_time = self.board.time_elapsed
            self.survival_time = self.end_time - self.start_time
            self.max_survival_time = max(self.max_survival_time, self.survival_time)
            return "game_over"
        
        if effect == "shield_broken":
            return "shield_broken"
        
        return None

    def _handle_right_click(self, x: int, y: int) -> Optional[str]:
        if self.board.toggle_flag(x, y):
            self.flag_count += 1
            return "flagged"
        return None

    def _handle_middle_click(self, x: int, y: int) -> Optional[str]:
        if self.board.chord(x, y):
            self.click_count += 1
            
            if self.board.game_won:
                self.game_won = True
                self.game_over = True
                self.end_time = self.board.time_elapsed
                self.survival_time = self.end_time - self.start_time
                self.max_survival_time = max(self.max_survival_time, self.survival_time)
                return "victory"
            
            if self.board.game_over:
                self.game_over = True
                self.end_time = self.board.time_elapsed
                self.survival_time = self.end_time - self.start_time
                self.max_survival_time = max(self.max_survival_time, self.survival_time)
                return "game_over"
            
            return "chord"
        
        return None

    def update(self, dt: float) -> None:
        self.board.update(dt)
        
        if not self.first_click and not self.game_over:
            elapsed = self.board.time_elapsed - self.start_time
            if elapsed - self.board.last_survival_add >= self.add_interval:
                self._add_survival_mine()
                self.board.last_survival_add = self.board.time_elapsed

    def _add_survival_mine(self) -> None:
        old_count = self.board.mine_count
        self.board._add_survival_mine()
        new_count = self.board.mine_count
        
        self.mines_added_count += 1
        elapsed = self.board.time_elapsed - self.start_time
        self.mines_added_history.append((elapsed, new_count))

    def get_time_elapsed(self) -> float:
        if self.game_over:
            return self.end_time - self.start_time
        return self.board.time_elapsed - self.start_time

    def get_survival_time(self) -> float:
        if self.game_over:
            return self.survival_time
        return self.board.time_elapsed - self.start_time

    def get_remaining_mines(self) -> int:
        return self.board.get_remaining_mines()

    def get_total_mines(self) -> int:
        return self.board.mine_count

    def get_mines_added(self) -> int:
        return self.mines_added_count

    def is_game_over(self) -> bool:
        return self.game_over

    def is_game_won(self) -> bool:
        return self.game_won

    def get_mines_added_history(self) -> List[Tuple[float, int]]:
        return self.mines_added_history

    def get_statistics(self) -> dict:
        return {
            "click_count": self.click_count,
            "flag_count": self.flag_count,
            "time_elapsed": self.get_time_elapsed(),
            "survival_time": self.get_survival_time(),
            "max_survival_time": self.max_survival_time,
            "cells_revealed": self.board.cells_revealed,
            "total_cells": self.board.width * self.board.height,
            "initial_mine_count": self.initial_mine_count,
            "current_mine_count": self.board.mine_count,
            "mines_added": self.mines_added_count,
            "add_interval": self.add_interval
        }

    def get_board(self) -> GameBoard:
        return self.board

    def set_add_interval(self, interval: float) -> None:
        self.add_interval = interval
        self.board.survival_mode_interval = interval

    def reset(self) -> None:
        self.board = GameBoard(self.board.width, self.board.height, 
                              self.initial_mine_count, "survival")
        self.board.survival_mode_interval = self.add_interval
        
        self.first_click = True
        self.game_over = False
        self.game_won = False
        self.mines_added_count = 0
        self.click_count = 0
        self.flag_count = 0
        self.start_time = 0.0
        self.end_time = 0.0
        self.survival_time = 0.0
        self.mines_added_history = []

    def check_achievements(self) -> list:
        achievements = []
        stats = self.get_statistics()
        
        if stats["survival_time"] >= 300.0:
            achievements.append("survivor_5min")
        
        if stats["survival_time"] >= 600.0:
            achievements.append("survivor_10min")
        
        if stats["mines_added"] >= 20 and self.game_won:
            achievements.append("mine_magnet")
        
        if stats["survival_time"] >= 120.0 and self.game_won:
            achievements.append("survival_master")
        
        return achievements
