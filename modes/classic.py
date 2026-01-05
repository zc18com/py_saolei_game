from game.board import GameBoard
from typing import Optional, Tuple


class ClassicMode:
    def __init__(self, width: int, height: int, mine_count: int):
        self.board = GameBoard(width, height, mine_count, "classic")
        self.first_click = True
        self.game_over = False
        self.game_won = False
        self.click_count = 0
        self.flag_count = 0
        self.correct_flags = 0
        self.wrong_flags = 0
        self.consecutive_correct_flags = 0
        self.max_consecutive_correct_flags = 0
        self.start_time = 0.0
        self.end_time = 0.0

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
                return "victory"
            
            return "revealed"
        
        if effect == "game_over":
            self.game_over = True
            self.end_time = self.board.time_elapsed
            return "game_over"
        
        if effect == "shield_broken":
            return "shield_broken"
        
        return None

    def _handle_right_click(self, x: int, y: int) -> Optional[str]:
        if not self.board.toggle_flag(x, y):
            return None
        
        cell = self.board.get_cell(x, y)
        if cell:
            if cell.is_flagged:
                self.flag_count += 1
                if cell.is_mine:
                    self.correct_flags += 1
                    self.consecutive_correct_flags += 1
                    self.max_consecutive_correct_flags = max(
                        self.max_consecutive_correct_flags,
                        self.consecutive_correct_flags
                    )
                else:
                    self.wrong_flags += 1
                    self.consecutive_correct_flags = 0
            else:
                self.flag_count -= 1
                if cell.is_mine:
                    self.correct_flags -= 1
                else:
                    self.wrong_flags -= 1
        
        return "flagged"

    def _handle_middle_click(self, x: int, y: int) -> Optional[str]:
        if self.board.chord(x, y):
            self.click_count += 1
            
            if self.board.game_won:
                self.game_won = True
                self.game_over = True
                self.end_time = self.board.time_elapsed
                return "victory"
            
            if self.board.game_over:
                self.game_over = True
                self.end_time = self.board.time_elapsed
                return "game_over"
            
            return "chord"
        
        return None

    def update(self, dt: float) -> None:
        self.board.update(dt)

    def get_time_elapsed(self) -> float:
        if self.game_over:
            return self.end_time - self.start_time
        return self.board.time_elapsed - self.start_time

    def get_remaining_mines(self) -> int:
        return self.board.get_remaining_mines()

    def is_game_over(self) -> bool:
        return self.game_over

    def is_game_won(self) -> bool:
        return self.game_won

    def get_statistics(self) -> dict:
        return {
            "click_count": self.click_count,
            "flag_count": self.flag_count,
            "correct_flags": self.correct_flags,
            "wrong_flags": self.wrong_flags,
            "max_consecutive_correct_flags": self.max_consecutive_correct_flags,
            "time_elapsed": self.get_time_elapsed(),
            "cells_revealed": self.board.cells_revealed,
            "total_cells": self.board.width * self.board.height,
            "mine_count": self.board.mine_count
        }

    def get_board(self) -> GameBoard:
        return self.board

    def reset(self) -> None:
        self.board.reset()
        self.first_click = True
        self.game_over = False
        self.game_won = False
        self.click_count = 0
        self.flag_count = 0
        self.correct_flags = 0
        self.wrong_flags = 0
        self.consecutive_correct_flags = 0
        self.max_consecutive_correct_flags = 0
        self.start_time = 0.0
        self.end_time = 0.0

    def check_achievements(self) -> list:
        achievements = []
        stats = self.get_statistics()
        
        if stats["time_elapsed"] < 10.0 and self.game_won:
            achievements.append("speed_demon")
        
        if self.max_consecutive_correct_flags >= 10:
            achievements.append("intuition_master")
        
        if self.click_count <= stats["mine_count"] + 5 and self.game_won:
            achievements.append("efficient_miner")
        
        if self.wrong_flags == 0 and self.game_won:
            achievements.append("perfect_game")
        
        if stats["time_elapsed"] < 60.0 and self.game_won:
            achievements.append("minute_master")
        
        return achievements
