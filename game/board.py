import random
from typing import List, Tuple, Optional
from game.cell import EnhancedCell, SpecialCellType


class GameBoard:
    def __init__(self, width: int, height: int, mine_count: int, mode: str = "classic"):
        self.width = width
        self.height = height
        self.mine_count = mine_count
        self.mode = mode
        self.cells: List[List[EnhancedCell]] = []
        self.first_click = True
        self.game_over = False
        self.game_won = False
        self.mines_flagged = 0
        self.cells_revealed = 0
        self.safe_cells_count = width * height - mine_count
        self.time_elapsed = 0.0
        self.timer_paused = False
        self.special_cells_enabled = True
        self.mines_moving = False
        self.mine_move_interval = 10.0
        self.last_mine_move = 0.0
        self.survival_mode_mines_added = 0
        self.survival_mode_interval = 15.0
        self.last_survival_add = 0.0
        self.puzzle_solution = None
        self.init_board()

    def init_board(self) -> None:
        self.cells = [[EnhancedCell(x, y) for y in range(self.height)] for x in range(self.width)]
        self.first_click = True
        self.game_over = False
        self.game_won = False
        self.mines_flagged = 0
        self.cells_revealed = 0
        self.time_elapsed = 0.0
        self.timer_paused = False
        self.last_mine_move = 0.0
        self.last_survival_add = 0.0

    def generate_board(self, first_click_x: int, first_click_y: int) -> None:
        positions = [(x, y) for x in range(self.width) for y in range(self.height)]
        safe_zone = self._get_safe_zone(first_click_x, first_click_y)
        available_positions = [pos for pos in positions if pos not in safe_zone]
        
        mine_positions = random.sample(available_positions, min(self.mine_count, len(available_positions)))
        
        for x, y in mine_positions:
            self.cells[x][y].is_mine = True
        
        self._calculate_neighbor_mines()
        
        if self.special_cells_enabled and self.mode != "puzzle":
            self._generate_special_cells()
        
        self.first_click = False

    def _get_safe_zone(self, x: int, y: int) -> List[Tuple[int, int]]:
        safe_zone = []
        for dx in [-1, 0, 1]:
            for dy in [-1, 0, 1]:
                nx, ny = x + dx, y + dy
                if 0 <= nx < self.width and 0 <= ny < self.height:
                    safe_zone.append((nx, ny))
        return safe_zone

    def _calculate_neighbor_mines(self) -> None:
        for x in range(self.width):
            for y in range(self.height):
                if not self.cells[x][y].is_mine:
                    count = 0
                    for dx in [-1, 0, 1]:
                        for dy in [-1, 0, 1]:
                            if dx == 0 and dy == 0:
                                continue
                            nx, ny = x + dx, y + dy
                            if 0 <= nx < self.width and 0 <= ny < self.height:
                                if self.cells[nx][ny].is_mine:
                                    count += 1
                    self.cells[x][y].neighbor_mines = count

    def _generate_special_cells(self) -> None:
        special_types = [
            SpecialCellType.SAFE_ZONE,
            SpecialCellType.TELEPORT,
            SpecialCellType.SCAN,
            SpecialCellType.SHIELD,
            SpecialCellType.COLOR_CHANGE
        ]
        
        special_count = max(3, (self.width * self.height) // 50)
        available_cells = []
        
        for x in range(self.width):
            for y in range(self.height):
                if not self.cells[x][y].is_mine and not self.cells[x][y].is_safe_zone:
                    available_cells.append((x, y))
        
        selected_cells = random.sample(available_cells, min(special_count, len(available_cells)))
        
        for x, y in selected_cells:
            special_type = random.choice(special_types)
            self.cells[x][y].special_type = special_type
            
            if special_type == SpecialCellType.TELEPORT:
                target = random.choice([cell for cell in available_cells if cell != (x, y)])
                self.cells[x][y].teleport_target = target

    def reveal_cell(self, x: int, y: int) -> Tuple[bool, Optional[str]]:
        if self.game_over or not self._is_valid_position(x, y):
            return False, None
        
        cell = self.cells[x][y]
        
        if cell.is_flagged or cell.is_questioned:
            return False, None
        
        if self.first_click:
            self.generate_board(x, y)
        
        if cell.is_mine:
            if cell.has_shield:
                cell.has_shield = False
                cell.protected = True
                return True, "shield_broken"
            else:
                self.game_over = True
                self._reveal_all_mines()
                return False, "game_over"
        
        special_effect = cell.activate_special()
        
        if cell.reveal():
            self.cells_revealed += 1
            
            if cell.neighbor_mines == 0:
                self._reveal_adjacent_cells(x, y)
            
            if self.cells_revealed == self.safe_cells_count:
                self.game_won = True
                self.game_over = True
            
            return True, special_effect
        
        return False, None

    def _reveal_adjacent_cells(self, x: int, y: int) -> None:
        for dx in [-1, 0, 1]:
            for dy in [-1, 0, 1]:
                if dx == 0 and dy == 0:
                    continue
                nx, ny = x + dx, y + dy
                if 0 <= nx < self.width and 0 <= ny < self.height:
                    cell = self.cells[nx][ny]
                    if not cell.is_revealed and not cell.is_flagged and not cell.is_questioned:
                        if cell.reveal():
                            self.cells_revealed += 1
                            if cell.neighbor_mines == 0:
                                self._reveal_adjacent_cells(nx, ny)

    def _reveal_all_mines(self) -> None:
        for x in range(self.width):
            for y in range(self.height):
                if self.cells[x][y].is_mine:
                    self.cells[x][y].is_revealed = True

    def toggle_flag(self, x: int, y: int) -> bool:
        if self.game_over or not self._is_valid_position(x, y):
            return False
        
        cell = self.cells[x][y]
        if cell.is_revealed:
            return False
        
        old_flagged = cell.is_flagged
        cell.toggle_flag()
        
        if old_flagged and not cell.is_flagged:
            self.mines_flagged -= 1
        elif not old_flagged and cell.is_flagged:
            self.mines_flagged += 1
        
        return True

    def chord(self, x: int, y: int) -> bool:
        if self.game_over or not self._is_valid_position(x, y):
            return False
        
        cell = self.cells[x][y]
        if not cell.is_revealed or cell.neighbor_mines == 0:
            return False
        
        flagged_count = 0
        neighbors = []
        
        for dx in [-1, 0, 1]:
            for dy in [-1, 0, 1]:
                if dx == 0 and dy == 0:
                    continue
                nx, ny = x + dx, y + dy
                if 0 <= nx < self.width and 0 <= ny < self.height:
                    neighbors.append((nx, ny))
                    if self.cells[nx][ny].is_flagged:
                        flagged_count += 1
        
        if flagged_count == cell.neighbor_mines:
            for nx, ny in neighbors:
                if not self.cells[nx][ny].is_flagged and not self.cells[nx][ny].is_questioned:
                    self.reveal_cell(nx, ny)
            return True
        
        return False

    def _is_valid_position(self, x: int, y: int) -> bool:
        return 0 <= x < self.width and 0 <= y < self.height

    def update(self, dt: float) -> None:
        if not self.game_over and not self.timer_paused:
            self.time_elapsed += dt
        
        for row in self.cells:
            for cell in row:
                cell.update(dt)
        
        if self.mode == "time_travel" and self.mines_moving:
            if self.time_elapsed - self.last_mine_move >= self.mine_move_interval:
                self._move_mines()
                self.last_mine_move = self.time_elapsed
        
        if self.mode == "survival" and not self.game_over:
            if self.time_elapsed - self.last_survival_add >= self.survival_mode_interval:
                self._add_survival_mine()
                self.last_survival_add = self.time_elapsed

    def _move_mines(self) -> None:
        mine_positions = []
        empty_positions = []
        
        for x in range(self.width):
            for y in range(self.height):
                if self.cells[x][y].is_mine and not self.cells[x][y].is_revealed:
                    mine_positions.append((x, y))
                elif not self.cells[x][y].is_mine and not self.cells[x][y].is_revealed:
                    empty_positions.append((x, y))
        
        if mine_positions and empty_positions:
            move_count = min(len(mine_positions) // 3, len(empty_positions))
            mines_to_move = random.sample(mine_positions, move_count)
            
            for x, y in mines_to_move:
                self.cells[x][y].is_mine = False
            
            new_positions = random.sample(empty_positions, move_count)
            for x, y in new_positions:
                self.cells[x][y].is_mine = True
            
            self._calculate_neighbor_mines()

    def _add_survival_mine(self) -> None:
        empty_positions = []
        
        for x in range(self.width):
            for y in range(self.height):
                if not self.cells[x][y].is_mine and not self.cells[x][y].is_revealed:
                    empty_positions.append((x, y))
        
        if empty_positions:
            x, y = random.choice(empty_positions)
            self.cells[x][y].is_mine = True
            self.survival_mode_mines_added += 1
            self.mine_count += 1
            self.safe_cells_count -= 1
            self._calculate_neighbor_mines()

    def get_remaining_mines(self) -> int:
        return self.mine_count - self.mines_flagged

    def get_cell(self, x: int, y: int) -> Optional[EnhancedCell]:
        if self._is_valid_position(x, y):
            return self.cells[x][y]
        return None

    def reset(self) -> None:
        self.init_board()

    def set_puzzle_mode(self, puzzle_data: dict) -> None:
        self.mode = "puzzle"
        self.puzzle_solution = puzzle_data.get("solution")
        self.special_cells_enabled = False
        
        if "mines" in puzzle_data:
            for x, y in puzzle_data["mines"]:
                if self._is_valid_position(x, y):
                    self.cells[x][y].is_mine = True
        
        self._calculate_neighbor_mines()
        self.first_click = False
