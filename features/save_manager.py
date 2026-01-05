import json
import os
from typing import Dict, List, Optional, Any
from datetime import datetime
from game.board import GameBoard
from game.cell import EnhancedCell, SpecialCellType


class SaveManager:
    def __init__(self, save_dir: str = "saves"):
        self.save_dir = save_dir
        self._ensure_save_directory()
        self.max_save_slots = 10

    def _ensure_save_directory(self) -> None:
        if not os.path.exists(self.save_dir):
            os.makedirs(self.save_dir)

    def save_game(self, board: GameBoard, difficulty: str, mode: str, 
                  time_elapsed: float, slot: int = 1) -> bool:
        try:
            save_data = {
                "version": "1.0",
                "timestamp": datetime.now().isoformat(),
                "difficulty": difficulty,
                "mode": mode,
                "time_elapsed": time_elapsed,
                "width": board.width,
                "height": board.height,
                "mine_count": board.mine_count,
                "cells_revealed": board.cells_revealed,
                "game_over": board.game_over,
                "game_won": board.game_won,
                "cells": self._serialize_cells(board),
                "special_cells_enabled": board.special_cells_enabled,
                "mines_moving": board.mines_moving,
                "survival_mode_mines_added": board.survival_mode_mines_added
            }
            
            save_path = os.path.join(self.save_dir, f"save_slot_{slot}.json")
            with open(save_path, 'w', encoding='utf-8') as f:
                json.dump(save_data, f, ensure_ascii=False, indent=2)
            
            return True
        except Exception as e:
            print(f"保存游戏失败: {e}")
            return False

    def load_game(self, slot: int = 1) -> Optional[Dict[str, Any]]:
        try:
            save_path = os.path.join(self.save_dir, f"save_slot_{slot}.json")
            if not os.path.exists(save_path):
                return None
            
            with open(save_path, 'r', encoding='utf-8') as f:
                save_data = json.load(f)
            
            return save_data
        except Exception as e:
            print(f"加载游戏失败: {e}")
            return None

    def delete_save(self, slot: int = 1) -> bool:
        try:
            save_path = os.path.join(self.save_dir, f"save_slot_{slot}.json")
            if os.path.exists(save_path):
                os.remove(save_path)
                return True
            return False
        except Exception as e:
            print(f"删除存档失败: {e}")
            return False

    def get_save_info(self, slot: int = 1) -> Optional[Dict[str, Any]]:
        save_data = self.load_game(slot)
        if not save_data:
            return None
        
        return {
            "timestamp": save_data.get("timestamp"),
            "difficulty": save_data.get("difficulty"),
            "mode": save_data.get("mode"),
            "time_elapsed": save_data.get("time_elapsed"),
            "width": save_data.get("width"),
            "height": save_data.get("height"),
            "mine_count": save_data.get("mine_count"),
            "cells_revealed": save_data.get("cells_revealed"),
            "game_over": save_data.get("game_over"),
            "game_won": save_data.get("game_won")
        }

    def get_all_save_slots(self) -> List[Optional[Dict[str, Any]]]:
        save_slots = []
        for slot in range(1, self.max_save_slots + 1):
            save_slots.append(self.get_save_info(slot))
        return save_slots

    def restore_board(self, save_data: Dict[str, Any]) -> Optional[GameBoard]:
        try:
            board = GameBoard(
                save_data["width"],
                save_data["height"],
                save_data["mine_count"],
                save_data["mode"]
            )
            
            board.cells_revealed = save_data["cells_revealed"]
            board.game_over = save_data["game_over"]
            board.game_won = save_data["game_won"]
            board.time_elapsed = save_data["time_elapsed"]
            board.special_cells_enabled = save_data.get("special_cells_enabled", True)
            board.mines_moving = save_data.get("mines_moving", False)
            board.survival_mode_mines_added = save_data.get("survival_mode_mines_added", 0)
            board.first_click = False
            
            self._deserialize_cells(board, save_data["cells"])
            
            return board
        except Exception as e:
            print(f"恢复棋盘失败: {e}")
            return None

    def _serialize_cells(self, board: GameBoard) -> List[List[Dict]]:
        cells_data = []
        for x in range(board.width):
            row_data = []
            for y in range(board.height):
                cell = board.get_cell(x, y)
                if cell:
                    cell_data = {
                        "x": cell.x,
                        "y": cell.y,
                        "is_mine": cell.is_mine,
                        "is_revealed": cell.is_revealed,
                        "is_flagged": cell.is_flagged,
                        "is_questioned": cell.is_questioned,
                        "neighbor_mines": cell.neighbor_mines,
                        "special_type": cell.special_type.value if cell.special_type else None,
                        "has_shield": cell.has_shield,
                        "is_safe_zone": cell.is_safe_zone,
                        "teleport_target": cell.teleport_target,
                        "color_change_active": cell.color_change_active,
                        "protected": cell.protected
                    }
                    row_data.append(cell_data)
            cells_data.append(row_data)
        return cells_data

    def _deserialize_cells(self, board: GameBoard, cells_data: List[List[Dict]]) -> None:
        for x in range(board.width):
            for y in range(board.height):
                if x < len(cells_data) and y < len(cells_data[x]):
                    cell_data = cells_data[x][y]
                    cell = board.get_cell(x, y)
                    if cell:
                        cell.is_mine = cell_data["is_mine"]
                        cell.is_revealed = cell_data["is_revealed"]
                        cell.is_flagged = cell_data["is_flagged"]
                        cell.is_questioned = cell_data["is_questioned"]
                        cell.neighbor_mines = cell_data["neighbor_mines"]
                        
                        if cell_data["special_type"]:
                            cell.special_type = SpecialCellType(cell_data["special_type"])
                        
                        cell.has_shield = cell_data["has_shield"]
                        cell.is_safe_zone = cell_data["is_safe_zone"]
                        cell.teleport_target = tuple(cell_data["teleport_target"]) if cell_data["teleport_target"] else None
                        cell.color_change_active = cell_data["color_change_active"]
                        cell.protected = cell_data["protected"]

    def export_save(self, slot: int = 1, export_path: Optional[str] = None) -> bool:
        try:
            save_data = self.load_game(slot)
            if not save_data:
                return False
            
            if not export_path:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                export_path = os.path.join(self.save_dir, f"export_{timestamp}.json")
            
            with open(export_path, 'w', encoding='utf-8') as f:
                json.dump(save_data, f, ensure_ascii=False, indent=2)
            
            return True
        except Exception as e:
            print(f"导出存档失败: {e}")
            return False

    def import_save(self, import_path: str, slot: int = 1) -> bool:
        try:
            if not os.path.exists(import_path):
                return False
            
            with open(import_path, 'r', encoding='utf-8') as f:
                save_data = json.load(f)
            
            save_path = os.path.join(self.save_dir, f"save_slot_{slot}.json")
            with open(save_path, 'w', encoding='utf-8') as f:
                json.dump(save_data, f, ensure_ascii=False, indent=2)
            
            return True
        except Exception as e:
            print(f"导入存档失败: {e}")
            return False

    def clear_all_saves(self) -> bool:
        try:
            for slot in range(1, self.max_save_slots + 1):
                self.delete_save(slot)
            return True
        except Exception as e:
            print(f"清除所有存档失败: {e}")
            return False

    def get_save_statistics(self) -> Dict[str, Any]:
        save_slots = self.get_all_save_slots()
        total_saves = sum(1 for slot in save_slots if slot is not None)
        
        won_games = sum(1 for slot in save_slots if slot and slot.get("game_won", False))
        lost_games = sum(1 for slot in save_slots if slot and slot.get("game_over", False) and not slot.get("game_won", False))
        ongoing_games = total_saves - won_games - lost_games
        
        total_time = sum(slot.get("time_elapsed", 0) for slot in save_slots if slot)
        
        return {
            "total_saves": total_saves,
            "won_games": won_games,
            "lost_games": lost_games,
            "ongoing_games": ongoing_games,
            "total_time": total_time,
            "max_save_slots": self.max_save_slots
        }
