import random
from typing import List, Tuple, Dict, Optional
from game.cell import SpecialCellType


class MapGenerator:
    def __init__(self):
        self.difficulty_presets = {
            "easy": {"width": 9, "height": 9, "mines": 10, "special_cells": 2},
            "medium": {"width": 16, "height": 16, "mines": 40, "special_cells": 5},
            "hard": {"width": 30, "height": 16, "mines": 99, "special_cells": 8},
            "expert": {"width": 30, "height": 20, "mines": 150, "special_cells": 12}
        }

    def generate_puzzle(self, difficulty: str = "medium") -> Dict:
        preset = self.difficulty_presets.get(difficulty, self.difficulty_presets["medium"])
        width, height = preset["width"], preset["height"]
        mine_count = preset["mines"]
        
        puzzle = {
            "width": width,
            "height": height,
            "mines": [],
            "solution": {},
            "hints": [],
            "difficulty": difficulty
        }
        
        positions = [(x, y) for x in range(width) for y in range(height)]
        mine_positions = random.sample(positions, mine_count)
        puzzle["mines"] = mine_positions
        
        puzzle["solution"] = self._calculate_solution(width, height, mine_positions)
        puzzle["hints"] = self._generate_hints(width, height, mine_positions)
        
        return puzzle

    def _calculate_solution(self, width: int, height: int, 
                           mine_positions: List[Tuple[int, int]]) -> Dict:
        solution = {}
        mine_set = set(mine_positions)
        
        for x in range(width):
            for y in range(height):
                if (x, y) not in mine_set:
                    count = 0
                    for dx in [-1, 0, 1]:
                        for dy in [-1, 0, 1]:
                            if dx == 0 and dy == 0:
                                continue
                            nx, ny = x + dx, y + dy
                            if 0 <= nx < width and 0 <= ny < height:
                                if (nx, ny) in mine_set:
                                    count += 1
                    solution[(x, y)] = count
        
        return solution

    def _generate_hints(self, width: int, height: int, 
                       mine_positions: List[Tuple[int, int]]) -> List[Dict]:
        hints = []
        mine_set = set(mine_positions)
        
        safe_positions = [(x, y) for x in range(width) for y in range(height) 
                        if (x, y) not in mine_set]
        
        for x, y in safe_positions:
            count = 0
            for dx in [-1, 0, 1]:
                for dy in [-1, 0, 1]:
                    if dx == 0 and dy == 0:
                        continue
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < width and 0 <= ny < height:
                        if (nx, ny) in mine_set:
                            count += 1
            
            if count == 0:
                hints.append({
                    "type": "safe_zone",
                    "position": (x, y),
                    "description": f"位置 ({x}, {y}) 是安全的"
                })
        
        return hints[:5]

    def generate_daily_challenge(self) -> Dict:
        import hashlib
        from datetime import datetime
        
        today = datetime.now().strftime("%Y-%m-%d")
        seed = int(hashlib.md5(today.encode()).hexdigest(), 16)
        random.seed(seed)
        
        difficulty = random.choice(["easy", "medium", "hard"])
        preset = self.difficulty_presets[difficulty]
        
        challenge = {
            "date": today,
            "difficulty": difficulty,
            "width": preset["width"],
            "height": preset["height"],
            "mines": preset["mines"],
            "special_cells": preset["special_cells"],
            "mode": random.choice(["classic", "time_travel", "survival"]),
            "seed": seed,
            "time_limit": self._get_time_limit(difficulty)
        }
        
        random.seed()
        return challenge

    def _get_time_limit(self, difficulty: str) -> int:
        limits = {
            "easy": 120,
            "medium": 300,
            "hard": 600
        }
        return limits.get(difficulty, 300)

    def generate_custom_map(self, width: int, height: int, mine_count: int, 
                           special_cells: int = 0) -> Dict:
        if mine_count >= width * height:
            mine_count = (width * height) // 3
        
        positions = [(x, y) for x in range(width) for y in range(height)]
        mine_positions = random.sample(positions, mine_count)
        
        custom_map = {
            "width": width,
            "height": height,
            "mines": mine_positions,
            "special_cells": [],
            "mine_count": mine_count
        }
        
        if special_cells > 0:
            available_cells = [pos for pos in positions if pos not in mine_positions]
            special_positions = random.sample(available_cells, 
                                             min(special_cells, len(available_cells)))
            
            special_types = [
                SpecialCellType.SAFE_ZONE,
                SpecialCellType.TELEPORT,
                SpecialCellType.SCAN,
                SpecialCellType.SHIELD,
                SpecialCellType.COLOR_CHANGE
            ]
            
            for x, y in special_positions:
                custom_map["special_cells"].append({
                    "position": (x, y),
                    "type": random.choice(special_types)
                })
        
        return custom_map

    def generate_tutorial_map(self, level: int = 1) -> Dict:
        if level == 1:
            return {
                "width": 5,
                "height": 5,
                "mines": [(2, 2)],
                "special_cells": [],
                "description": "初级教程：揭开所有非雷方块"
            }
        elif level == 2:
            return {
                "width": 6,
                "height": 6,
                "mines": [(1, 1), (4, 4)],
                "special_cells": [],
                "description": "中级教程：学习使用旗帜标记"
            }
        elif level == 3:
            return {
                "width": 8,
                "height": 8,
                "mines": [(2, 2), (5, 5), (2, 5), (5, 2)],
                "special_cells": [
                    {"position": (3, 3), "type": SpecialCellType.SAFE_ZONE}
                ],
                "description": "高级教程：使用特殊方块"
            }
        else:
            return self.generate_puzzle("easy")

    def validate_map(self, map_data: Dict) -> bool:
        required_keys = ["width", "height", "mines"]
        for key in required_keys:
            if key not in map_data:
                return False
        
        width = map_data["width"]
        height = map_data["height"]
        mines = map_data["mines"]
        
        if width <= 0 or height <= 0:
            return False
        
        if not isinstance(mines, list):
            return False
        
        for x, y in mines:
            if x < 0 or x >= width or y < 0 or y >= height:
                return False
        
        return True
