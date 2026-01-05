from game.board import GameBoard
from game.generator import MapGenerator
from typing import Optional, Dict, List, Tuple


class PuzzleMode:
    def __init__(self, puzzle_data: Optional[Dict] = None):
        self.generator = MapGenerator()
        
        if puzzle_data is None:
            puzzle_data = self.generator.generate_puzzle("medium")
        
        self.width = puzzle_data["width"]
        self.height = puzzle_data["height"]
        self.mine_positions = puzzle_data["mines"]
        self.solution = puzzle_data["solution"]
        self.hints = puzzle_data.get("hints", [])
        self.difficulty = puzzle_data.get("difficulty", "medium")
        
        self.board = GameBoard(self.width, self.height, len(self.mine_positions), "puzzle")
        self.board.set_puzzle_mode(puzzle_data)
        
        self.first_click = True
        self.game_over = False
        self.game_won = False
        self.hints_used = 0
        self.hints_remaining = 3
        self.click_count = 0
        self.flag_count = 0
        self.start_time = 0.0
        self.end_time = 0.0
        self.puzzle_solved = False
        self.time_limit = self._get_time_limit()
        self.time_limit_exceeded = False

    def _get_time_limit(self) -> float:
        limits = {
            "easy": 180.0,
            "medium": 300.0,
            "hard": 600.0
        }
        return limits.get(self.difficulty, 300.0)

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
            
            if self.board.game_won:
                self.game_won = True
                self.game_over = True
                self.end_time = self.board.time_elapsed
                self.puzzle_solved = True
                return "victory"
            
            return "revealed"
        
        if effect == "game_over":
            self.game_over = True
            self.end_time = self.board.time_elapsed
            return "game_over"
        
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
                self.puzzle_solved = True
                return "victory"
            
            if self.board.game_over:
                self.game_over = True
                self.end_time = self.board.time_elapsed
                return "game_over"
            
            return "chord"
        
        return None

    def get_hint(self) -> Optional[Dict]:
        if self.hints_remaining <= 0 or self.game_over:
            return None
        
        unrevealed_safe = []
        for x in range(self.width):
            for y in range(self.height):
                cell = self.board.get_cell(x, y)
                if cell and not cell.is_mine and not cell.is_revealed:
                    unrevealed_safe.append((x, y))
        
        if unrevealed_safe:
            hint_position = unrevealed_safe[0]
            self.hints_used += 1
            self.hints_remaining -= 1
            
            return {
                "type": "safe_cell",
                "position": hint_position,
                "description": f"位置 ({hint_position[0]}, {hint_position[1]}) 是安全的"
            }
        
        return None

    def get_logical_hint(self) -> Optional[Dict]:
        if self.hints_remaining <= 0 or self.game_over:
            return None
        
        for x in range(self.width):
            for y in range(self.height):
                cell = self.board.get_cell(x, y)
                if cell and cell.is_revealed and cell.neighbor_mines > 0:
                    hidden_neighbors = []
                    flagged_neighbors = []
                    
                    for dx in [-1, 0, 1]:
                        for dy in [-1, 0, 1]:
                            if dx == 0 and dy == 0:
                                continue
                            nx, ny = x + dx, y + dy
                            if 0 <= nx < self.width and 0 <= ny < self.height:
                                neighbor = self.board.get_cell(nx, ny)
                                if neighbor and not neighbor.is_revealed:
                                    if neighbor.is_flagged:
                                        flagged_neighbors.append((nx, ny))
                                    else:
                                        hidden_neighbors.append((nx, ny))
                    
                    if len(flagged_neighbors) == cell.neighbor_mines:
                        for hx, hy in hidden_neighbors:
                            self.hints_used += 1
                            self.hints_remaining -= 1
                            return {
                                "type": "safe_zone",
                                "position": (hx, hy),
                                "description": f"位置 ({hx}, {hy}) 是安全的（逻辑推理）"
                            }
        
        return self.get_hint()

    def check_solution(self) -> bool:
        correct_flags = 0
        wrong_flags = 0
        
        for x, y in self.mine_positions:
            cell = self.board.get_cell(x, y)
            if cell and cell.is_flagged:
                correct_flags += 1
        
        for x in range(self.width):
            for y in range(self.height):
                cell = self.board.get_cell(x, y)
                if cell and cell.is_flagged and not cell.is_mine:
                    wrong_flags += 1
        
        return correct_flags == len(self.mine_positions) and wrong_flags == 0

    def update(self, dt: float) -> None:
        self.board.update(dt)
        
        if not self.first_click and not self.game_over:
            elapsed = self.board.time_elapsed - self.start_time
            if elapsed >= self.time_limit:
                self.time_limit_exceeded = True
                self.game_over = True
                self.end_time = self.board.time_elapsed

    def get_time_elapsed(self) -> float:
        if self.game_over:
            return self.end_time - self.start_time
        return self.board.time_elapsed - self.start_time

    def get_time_remaining(self) -> float:
        if self.game_over:
            return 0.0
        elapsed = self.board.time_elapsed - self.start_time
        return max(0.0, self.time_limit - elapsed)

    def get_remaining_mines(self) -> int:
        return self.board.get_remaining_mines()

    def is_game_over(self) -> bool:
        return self.game_over

    def is_game_won(self) -> bool:
        return self.game_won

    def is_time_limit_exceeded(self) -> bool:
        return self.time_limit_exceeded

    def get_statistics(self) -> dict:
        return {
            "click_count": self.click_count,
            "flag_count": self.flag_count,
            "time_elapsed": self.get_time_elapsed(),
            "time_limit": self.time_limit,
            "time_remaining": self.get_time_remaining(),
            "cells_revealed": self.board.cells_revealed,
            "total_cells": self.board.width * self.board.height,
            "mine_count": self.board.mine_count,
            "hints_used": self.hints_used,
            "hints_remaining": self.hints_remaining,
            "puzzle_solved": self.puzzle_solved,
            "difficulty": self.difficulty
        }

    def get_board(self) -> GameBoard:
        return self.board

    def reset(self) -> None:
        puzzle_data = self.generator.generate_puzzle(self.difficulty)
        self.width = puzzle_data["width"]
        self.height = puzzle_data["height"]
        self.mine_positions = puzzle_data["mines"]
        self.solution = puzzle_data["solution"]
        self.hints = puzzle_data.get("hints", [])
        
        self.board = GameBoard(self.width, self.height, len(self.mine_positions), "puzzle")
        self.board.set_puzzle_mode(puzzle_data)
        
        self.first_click = True
        self.game_over = False
        self.game_won = False
        self.hints_used = 0
        self.hints_remaining = 3
        self.click_count = 0
        self.flag_count = 0
        self.start_time = 0.0
        self.end_time = 0.0
        self.puzzle_solved = False
        self.time_limit_exceeded = False

    def check_achievements(self) -> list:
        achievements = []
        stats = self.get_statistics()
        
        if stats["hints_used"] == 0 and self.game_won:
            achievements.append("logic_master")
        
        if stats["time_remaining"] > stats["time_limit"] * 0.5 and self.game_won:
            achievements.append("quick_solver")
        
        if self.puzzle_solved and self.difficulty == "hard":
            achievements.append("puzzle_expert")
        
        return achievements
