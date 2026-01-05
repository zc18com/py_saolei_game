from game.board import GameBoard
from typing import Optional, Tuple, List


class TimeTravelMode:
    def __init__(self, width: int, height: int, mine_count: int, 
                 move_interval: float = 10.0):
        self.board = GameBoard(width, height, mine_count, "time_travel")
        self.move_interval = move_interval
        self.first_click = True
        self.game_over = False
        self.game_won = False
        self.mines_moved_count = 0
        self.mines_moving = True
        self.board.mines_moving = True
        self.board.mine_move_interval = move_interval
        self.click_count = 0
        self.start_time = 0.0
        self.end_time = 0.0
        self.mine_positions_history: List[List[Tuple[int, int]]] = []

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
            self._record_mine_positions()
        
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
        if self.board.toggle_flag(x, y):
            return "flagged"
        return None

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
        
        if not self.first_click and not self.game_over:
            if self.board.time_elapsed - self.board.last_mine_move >= self.move_interval:
                self._move_mines()
                self.board.last_mine_move = self.board.time_elapsed

    def _move_mines(self) -> None:
        old_positions = self._get_current_mine_positions()
        self.board._move_mines()
        new_positions = self._get_current_mine_positions()
        
        self.mines_moved_count += 1
        self.mine_positions_history.append(old_positions)
        
        return {
            "old_positions": old_positions,
            "new_positions": new_positions,
            "move_count": self.mines_moved_count
        }

    def _get_current_mine_positions(self) -> List[Tuple[int, int]]:
        positions = []
        for x in range(self.board.width):
            for y in range(self.board.height):
                if self.board.cells[x][y].is_mine:
                    positions.append((x, y))
        return positions

    def _record_mine_positions(self) -> None:
        positions = self._get_current_mine_positions()
        self.mine_positions_history.append(positions)

    def toggle_mine_movement(self) -> bool:
        self.mines_moving = not self.mines_moving
        self.board.mines_moving = self.mines_moving
        return self.mines_moving

    def set_move_interval(self, interval: float) -> None:
        self.move_interval = interval
        self.board.mine_move_interval = interval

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

    def get_mines_moved_count(self) -> int:
        return self.mines_moved_count

    def get_mine_positions_history(self) -> List[List[Tuple[int, int]]]:
        return self.mine_positions_history

    def get_statistics(self) -> dict:
        return {
            "click_count": self.click_count,
            "time_elapsed": self.get_time_elapsed(),
            "cells_revealed": self.board.cells_revealed,
            "total_cells": self.board.width * self.board.height,
            "mine_count": self.board.mine_count,
            "mines_moved_count": self.mines_moved_count,
            "move_interval": self.move_interval
        }

    def get_board(self) -> GameBoard:
        return self.board

    def reset(self) -> None:
        self.board.reset()
        self.board.mines_moving = True
        self.board.mine_move_interval = self.move_interval
        self.first_click = True
        self.game_over = False
        self.game_won = False
        self.mines_moved_count = 0
        self.mines_moving = True
        self.click_count = 0
        self.start_time = 0.0
        self.end_time = 0.0
        self.mine_positions_history = []

    def check_achievements(self) -> list:
        achievements = []
        stats = self.get_statistics()
        
        if stats["mines_moved_count"] >= 10 and self.game_won:
            achievements.append("time_traveler")
        
        if stats["time_elapsed"] < 120.0 and self.game_won:
            achievements.append("speed_time_traveler")
        
        if self.mines_moving and self.game_won:
            achievements.append("chaos_master")
        
        return achievements
