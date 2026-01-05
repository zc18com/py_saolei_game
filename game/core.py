from game.board import GameBoard
from typing import Tuple, Optional, List


class GameCore:
    def __init__(self):
        self.board: Optional[GameBoard] = None
        self.difficulty = "medium"
        self.current_mode = "classic"
        self.difficulties = {
            "easy": (9, 9, 10),
            "medium": (16, 16, 40),
            "hard": (30, 16, 99),
            "custom": None
        }
        self.game_started = False
        self.game_paused = False

    def start_game(self, difficulty: str = "medium", mode: str = "classic", 
                   custom_settings: Optional[Tuple[int, int, int]] = None) -> None:
        self.difficulty = difficulty
        self.current_mode = mode
        
        if difficulty == "custom" and custom_settings:
            width, height, mines = custom_settings
        else:
            width, height, mines = self.difficulties[difficulty]
        
        self.board = GameBoard(width, height, mines, mode)
        self.game_started = True
        self.game_paused = False

    def handle_click(self, x: int, y: int, button: int) -> Optional[str]:
        if not self.board or self.game_paused:
            return None
        
        if button == 1:  # Left click
            success, effect = self.board.reveal_cell(x, y)
            if success and not self.board.first_click:
                return effect
            elif effect == "game_over":
                return "game_over"
            elif effect == "shield_broken":
                return "shield_broken"
        
        elif button == 3:  # Right click
            self.board.toggle_flag(x, y)
            return "flagged"
        
        elif button == 2:  # Middle click (chord)
            if self.board.chord(x, y):
                return "chord"
        
        return None

    def update(self, dt: float) -> None:
        if self.board and self.game_started and not self.game_paused:
            self.board.update(dt)

    def is_game_over(self) -> bool:
        return self.board.game_over if self.board else False

    def is_game_won(self) -> bool:
        return self.board.game_won if self.board else False

    def get_time_elapsed(self) -> float:
        return self.board.time_elapsed if self.board else 0.0

    def get_remaining_mines(self) -> int:
        return self.board.get_remaining_mines() if self.board else 0

    def get_board(self) -> Optional[GameBoard]:
        return self.board

    def pause_game(self) -> None:
        self.game_paused = True
        if self.board:
            self.board.timer_paused = True

    def resume_game(self) -> None:
        self.game_paused = False
        if self.board:
            self.board.timer_paused = False

    def restart_game(self) -> None:
        if self.board:
            self.board.reset()
            self.game_started = True
            self.game_paused = False

    def set_difficulty(self, difficulty: str) -> None:
        if difficulty in self.difficulties:
            self.difficulty = difficulty

    def set_mode(self, mode: str) -> None:
        self.current_mode = mode

    def get_difficulty(self) -> str:
        return self.difficulty

    def get_mode(self) -> str:
        return self.current_mode

    def get_board_size(self) -> Tuple[int, int]:
        if self.board:
            return self.board.width, self.board.height
        return 0, 0

    def get_mine_count(self) -> int:
        if self.board:
            return self.board.mine_count
        return 0
