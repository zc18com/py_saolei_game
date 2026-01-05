import pygame
from enum import Enum
from typing import Optional, Tuple


class SpecialCellType(Enum):
    SAFE_ZONE = "safe_zone"
    TELEPORT = "teleport"
    SCAN = "scan"
    SHIELD = "shield"
    COLOR_CHANGE = "color_change"


class CellState(Enum):
    HIDDEN = 0
    REVEALED = 1
    FLAGGED = 2
    QUESTIONED = 3


class EnhancedCell:
    def __init__(self, x: int, y: int):
        self.x = x
        self.y = y
        self.is_mine = False
        self.is_revealed = False
        self.is_flagged = False
        self.is_questioned = False
        self.special_type: Optional[SpecialCellType] = None
        self.neighbor_mines = 0
        self.visual_state = 0
        self.animation_progress = 0.0
        self.has_shield = False
        self.is_safe_zone = False
        self.teleport_target: Optional[Tuple[int, int]] = None
        self.scan_direction: Optional[str] = None
        self.color_change_active = False
        self.reveal_time = 0
        self.flash_timer = 0
        self.chain_reaction = False
        self.protected = False

    def reveal(self) -> bool:
        if self.is_flagged or self.is_revealed:
            return False
        if self.protected:
            self.protected = False
            return False
        self.is_revealed = True
        self.is_flagged = False
        self.is_questioned = False
        return True

    def toggle_flag(self) -> None:
        if self.is_revealed:
            return
        if self.is_flagged:
            self.is_flagged = False
            self.is_questioned = True
        elif self.is_questioned:
            self.is_questioned = False
        else:
            self.is_flagged = True

    def get_state(self) -> CellState:
        if self.is_revealed:
            return CellState.REVEALED
        if self.is_flagged:
            return CellState.FLAGGED
        if self.is_questioned:
            return CellState.QUESTIONED
        return CellState.HIDDEN

    def reset(self) -> None:
        self.is_mine = False
        self.is_revealed = False
        self.is_flagged = False
        self.is_questioned = False
        self.special_type = None
        self.neighbor_mines = 0
        self.visual_state = 0
        self.animation_progress = 0.0
        self.has_shield = False
        self.is_safe_zone = False
        self.teleport_target = None
        self.scan_direction = None
        self.color_change_active = False
        self.reveal_time = 0
        self.flash_timer = 0
        self.chain_reaction = False
        self.protected = False

    def activate_special(self) -> Optional[str]:
        if not self.special_type:
            return None
        
        if self.special_type == SpecialCellType.SAFE_ZONE:
            self.is_safe_zone = True
            return "safe_zone"
        elif self.special_type == SpecialCellType.SHIELD:
            self.has_shield = True
            return "shield"
        elif self.special_type == SpecialCellType.COLOR_CHANGE:
            self.color_change_active = True
            return "color_change"
        elif self.special_type == SpecialCellType.SCAN:
            return "scan"
        elif self.special_type == SpecialCellType.TELEPORT:
            return "teleport"
        return None

    def update(self, dt: float) -> None:
        if self.animation_progress < 1.0:
            self.animation_progress = min(1.0, self.animation_progress + dt * 5.0)
        
        if self.flash_timer > 0:
            self.flash_timer -= dt

    def get_rect(self, cell_size: int, offset_x: int, offset_y: int) -> pygame.Rect:
        return pygame.Rect(
            offset_x + self.x * cell_size,
            offset_y + self.y * cell_size,
            cell_size,
            cell_size
        )
