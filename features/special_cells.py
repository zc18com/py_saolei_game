from typing import List, Tuple, Optional, Dict
from game.cell import EnhancedCell, SpecialCellType
from game.board import GameBoard


class SpecialCellSystem:
    def __init__(self, board: GameBoard):
        self.board = board
        self.active_effects: List[Dict] = []
        self.safe_zones: List[Tuple[int, int]] = []
        self.teleport_pairs: Dict[Tuple[int, int], Tuple[int, int]] = {}
        self.scan_results: Dict[str, List[Tuple[int, int]]] = {}
        self.shield_active = False
        self.color_change_active = False
        self.color_change_timer = 0.0
        self.color_change_duration = 5.0

    def activate_special_cell(self, x: int, y: int) -> Optional[str]:
        cell = self.board.get_cell(x, y)
        if not cell or not cell.special_type:
            return None
        
        effect = cell.activate_special()
        
        if effect == "safe_zone":
            self._activate_safe_zone(x, y)
        elif effect == "teleport":
            return self._activate_teleport(x, y)
        elif effect == "scan":
            return self._activate_scan(x, y)
        elif effect == "shield":
            self._activate_shield(x, y)
        elif effect == "color_change":
            self._activate_color_change(x, y)
        
        return effect

    def _activate_safe_zone(self, x: int, y: int) -> None:
        for dx in [-1, 0, 1]:
            for dy in [-1, 0, 1]:
                nx, ny = x + dx, y + dy
                if 0 <= nx < self.board.width and 0 <= ny < self.board.height:
                    cell = self.board.get_cell(nx, ny)
                    if cell and not cell.is_mine:
                        cell.is_safe_zone = True
                        if (nx, ny) not in self.safe_zones:
                            self.safe_zones.append((nx, ny))
        
        self.active_effects.append({
            "type": "safe_zone",
            "position": (x, y),
            "duration": 10.0,
            "elapsed": 0.0
        })

    def _activate_teleport(self, x: int, y: int) -> str:
        cell = self.board.get_cell(x, y)
        if not cell or not cell.teleport_target:
            return "teleport_failed"
        
        target_x, target_y = cell.teleport_target
        
        if 0 <= target_x < self.board.width and 0 <= target_y < self.board.height:
            self.teleport_pairs[(x, y)] = (target_x, target_y)
            self.teleport_pairs[(target_x, target_y)] = (x, y)
            
            self.active_effects.append({
                "type": "teleport",
                "positions": [(x, y), (target_x, target_y)],
                "duration": 5.0,
                "elapsed": 0.0
            })
            
            return "teleport_activated"
        
        return "teleport_failed"

    def _activate_scan(self, x: int, y: int) -> str:
        scan_directions = ["row", "column"]
        direction = scan_directions[(x + y) % 2]
        
        mines_in_scan = []
        
        if direction == "row":
            for nx in range(self.board.width):
                cell = self.board.get_cell(nx, y)
                if cell and cell.is_mine:
                    mines_in_scan.append((nx, y))
            self.scan_results[f"row_{y}"] = mines_in_scan
        else:
            for ny in range(self.board.height):
                cell = self.board.get_cell(x, ny)
                if cell and cell.is_mine:
                    mines_in_scan.append((x, ny))
            self.scan_results[f"column_{x}"] = mines_in_scan
        
        self.active_effects.append({
            "type": "scan",
            "direction": direction,
            "position": (x, y),
            "mines": mines_in_scan,
            "duration": 3.0,
            "elapsed": 0.0
        })
        
        return f"scan_{direction}"

    def _activate_shield(self, x: int, y: int) -> None:
        cell = self.board.get_cell(x, y)
        if cell:
            cell.has_shield = True
            cell.protected = True
        
        self.active_effects.append({
            "type": "shield",
            "position": (x, y),
            "duration": 15.0,
            "elapsed": 0.0
        })

    def _activate_color_change(self, x: int, y: int) -> None:
        self.color_change_active = True
        self.color_change_timer = 0.0
        
        for dx in [-1, 0, 1]:
            for dy in [-1, 0, 1]:
                if dx == 0 and dy == 0:
                    continue
                nx, ny = x + dx, y + dy
                if 0 <= nx < self.board.width and 0 <= ny < self.board.height:
                    cell = self.board.get_cell(nx, ny)
                    if cell and cell.is_revealed and cell.neighbor_mines > 0:
                        cell.color_change_active = True
        
        self.active_effects.append({
            "type": "color_change",
            "position": (x, y),
            "duration": self.color_change_duration,
            "elapsed": 0.0
        })

    def handle_teleport(self, x: int, y: int) -> Optional[Tuple[int, int]]:
        if (x, y) in self.teleport_pairs:
            return self.teleport_pairs[(x, y)]
        return None

    def is_safe_zone(self, x: int, y: int) -> bool:
        return (x, y) in self.safe_zones

    def get_scan_result(self, direction: str, index: int) -> List[Tuple[int, int]]:
        key = f"{direction}_{index}"
        return self.scan_results.get(key, [])

    def update(self, dt: float) -> None:
        for effect in self.active_effects[:]:
            effect["elapsed"] += dt
            
            if effect["elapsed"] >= effect["duration"]:
                self._deactivate_effect(effect)
                self.active_effects.remove(effect)
        
        if self.color_change_active:
            self.color_change_timer += dt
            if self.color_change_timer >= self.color_change_duration:
                self._deactivate_color_change()

    def _deactivate_effect(self, effect: Dict) -> None:
        effect_type = effect["type"]
        
        if effect_type == "safe_zone":
            position = effect["position"]
            self._deactivate_safe_zone(position)
        elif effect_type == "teleport":
            positions = effect["positions"]
            for pos in positions:
                if pos in self.teleport_pairs:
                    del self.teleport_pairs[pos]
        elif effect_type == "scan":
            direction = effect["direction"]
            position = effect["position"]
            key = f"{direction}_{position[1] if direction == 'row' else position[0]}"
            if key in self.scan_results:
                del self.scan_results[key]
        elif effect_type == "shield":
            position = effect["position"]
            cell = self.board.get_cell(position[0], position[1])
            if cell:
                cell.has_shield = False
        elif effect_type == "color_change":
            self._deactivate_color_change()

    def _deactivate_safe_zone(self, position: Tuple[int, int]) -> None:
        x, y = position
        for dx in [-1, 0, 1]:
            for dy in [-1, 0, 1]:
                nx, ny = x + dx, y + dy
                if 0 <= nx < self.board.width and 0 <= ny < self.board.height:
                    cell = self.board.get_cell(nx, ny)
                    if cell:
                        cell.is_safe_zone = False
                    if (nx, ny) in self.safe_zones:
                        self.safe_zones.remove((nx, ny))

    def _deactivate_color_change(self) -> None:
        self.color_change_active = False
        self.color_change_timer = 0.0
        
        for x in range(self.board.width):
            for y in range(self.board.height):
                cell = self.board.get_cell(x, y)
                if cell:
                    cell.color_change_active = False

    def get_active_effects(self) -> List[Dict]:
        return self.active_effects

    def get_effect_info(self, effect_type: str) -> List[Dict]:
        return [effect for effect in self.active_effects if effect["type"] == effect_type]

    def clear_all_effects(self) -> None:
        for effect in self.active_effects:
            self._deactivate_effect(effect)
        self.active_effects.clear()
        self.safe_zones.clear()
        self.teleport_pairs.clear()
        self.scan_results.clear()
        self.shield_active = False
        self.color_change_active = False
        self.color_change_timer = 0.0

    def get_special_cell_positions(self, special_type: SpecialCellType) -> List[Tuple[int, int]]:
        positions = []
        for x in range(self.board.width):
            for y in range(self.board.height):
                cell = self.board.get_cell(x, y)
                if cell and cell.special_type == special_type:
                    positions.append((x, y))
        return positions

    def count_special_cells(self) -> Dict[str, int]:
        counts = {
            "safe_zone": 0,
            "teleport": 0,
            "scan": 0,
            "shield": 0,
            "color_change": 0
        }
        
        for x in range(self.board.width):
            for y in range(self.board.height):
                cell = self.board.get_cell(x, y)
                if cell and cell.special_type:
                    counts[cell.special_type.value] += 1
        
        return counts
