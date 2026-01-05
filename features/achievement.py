from enum import Enum
from typing import Dict, List, Optional, Callable, Any
from dataclasses import dataclass, field
from datetime import datetime


class AchievementCategory(Enum):
    GENERAL = "general"
    SPEED = "speed"
    SURVIVAL = "survival"
    PUZZLE = "puzzle"
    TIME_TRAVEL = "time_travel"
    DAILY_CHALLENGE = "daily_challenge"
    SPECIAL = "special"


class AchievementType(Enum):
    COUNT = "count"
    TIME = "time"
    STREAK = "streak"
    CONDITION = "condition"


@dataclass
class AchievementReward:
    skill_points: int = 0
    special_unlock: Optional[str] = None
    title: Optional[str] = None


@dataclass
class Achievement:
    id: str
    name: str
    description: str
    category: AchievementCategory
    achievement_type: AchievementType
    target_value: float
    reward: AchievementReward
    unlocked: bool = False
    progress: float = 0.0
    unlocked_at: Optional[datetime] = None
    hidden: bool = False
    condition: Optional[Callable[[Any], bool]] = None
    
    def check_unlock(self, current_value: float, condition_data: Any = None) -> bool:
        if self.unlocked:
            return True
        
        if self.achievement_type == AchievementType.COUNT:
            self.progress = min(current_value, self.target_value)
            return current_value >= self.target_value
        elif self.achievement_type == AchievementType.TIME:
            self.progress = min(current_value, self.target_value)
            return current_value <= self.target_value
        elif self.achievement_type == AchievementType.STREAK:
            self.progress = min(current_value, self.target_value)
            return current_value >= self.target_value
        elif self.achievement_type == AchievementType.CONDITION and self.condition:
            return self.condition(condition_data)
        
        return False
    
    def unlock(self) -> None:
        if not self.unlocked:
            self.unlocked = True
            self.unlocked_at = datetime.now()
            self.progress = self.target_value


class AchievementManager:
    def __init__(self, save_dir: str = "achievements"):
        self.save_dir = save_dir
        self._ensure_save_directory()
        self.achievements: Dict[str, Achievement] = {}
        self._initialize_default_achievements()
        self._load_achievements()
    
    def _ensure_save_directory(self) -> None:
        import os
        os.makedirs(self.save_dir, exist_ok=True)
    
    def _initialize_default_achievements(self) -> None:
        self.achievements = {
            "first_win": Achievement(
                id="first_win",
                name="初战告捷",
                description="赢得第一场游戏",
                category=AchievementCategory.GENERAL,
                achievement_type=AchievementType.COUNT,
                target_value=1,
                reward=AchievementReward(skill_points=5)
            ),
            "win_10_games": Achievement(
                id="win_10_games",
                name="扫雷新手",
                description="赢得10场游戏",
                category=AchievementCategory.GENERAL,
                achievement_type=AchievementType.COUNT,
                target_value=10,
                reward=AchievementReward(skill_points=10)
            ),
            "win_100_games": Achievement(
                id="win_100_games",
                name="扫雷专家",
                description="赢得100场游戏",
                category=AchievementCategory.GENERAL,
                achievement_type=AchievementType.COUNT,
                target_value=100,
                reward=AchievementReward(skill_points=50, title="扫雷专家")
            ),
            "easy_speed": Achievement(
                id="easy_speed",
                name="闪电扫雷",
                description="在30秒内完成简单难度",
                category=AchievementCategory.SPEED,
                achievement_type=AchievementType.TIME,
                target_value=30.0,
                reward=AchievementReward(skill_points=15)
            ),
            "medium_speed": Achievement(
                id="medium_speed",
                name="快速扫雷",
                description="在120秒内完成中等难度",
                category=AchievementCategory.SPEED,
                achievement_type=AchievementType.TIME,
                target_value=120.0,
                reward=AchievementReward(skill_points=20)
            ),
            "hard_speed": Achievement(
                id="hard_speed",
                name="极速扫雷",
                description="在240秒内完成困难难度",
                category=AchievementCategory.SPEED,
                achievement_type=AchievementType.TIME,
                target_value=240.0,
                reward=AchievementReward(skill_points=30)
            ),
            "survival_10_mines": Achievement(
                id="survival_10_mines",
                name="生存专家",
                description="在生存模式中处理10个新增地雷",
                category=AchievementCategory.SURVIVAL,
                achievement_type=AchievementType.COUNT,
                target_value=10,
                reward=AchievementReward(skill_points=15)
            ),
            "survival_20_mines": Achievement(
                id="survival_20_mines",
                name="生存大师",
                description="在生存模式中处理20个新增地雷",
                category=AchievementCategory.SURVIVAL,
                achievement_type=AchievementType.COUNT,
                target_value=20,
                reward=AchievementReward(skill_points=25)
            ),
            "puzzle_complete": Achievement(
                id="puzzle_complete",
                name="解谜高手",
                description="完成一个谜题模式关卡",
                category=AchievementCategory.PUZZLE,
                achievement_type=AchievementType.COUNT,
                target_value=1,
                reward=AchievementReward(skill_points=10)
            ),
            "puzzle_10_complete": Achievement(
                id="puzzle_10_complete",
                name="解谜大师",
                description="完成10个谜题模式关卡",
                category=AchievementCategory.PUZZLE,
                achievement_type=AchievementType.COUNT,
                target_value=10,
                reward=AchievementReward(skill_points=30)
            ),
            "time_travel_win": Achievement(
                id="time_travel_win",
                name="时空旅行者",
                description="赢得一场时间旅行模式游戏",
                category=AchievementCategory.TIME_TRAVEL,
                achievement_type=AchievementType.COUNT,
                target_value=1,
                reward=AchievementReward(skill_points=15)
            ),
            "daily_challenge_win": Achievement(
                id="daily_challenge_win",
                name="每日挑战者",
                description="完成一个每日挑战",
                category=AchievementCategory.DAILY_CHALLENGE,
                achievement_type=AchievementType.COUNT,
                target_value=1,
                reward=AchievementReward(skill_points=10)
            ),
            "daily_challenge_7_streak": Achievement(
                id="daily_challenge_7_streak",
                name="连续挑战者",
                description="连续7天完成每日挑战",
                category=AchievementCategory.DAILY_CHALLENGE,
                achievement_type=AchievementType.STREAK,
                target_value=7,
                reward=AchievementReward(skill_points=50, title="连续挑战者")
            ),
            "daily_challenge_30_streak": Achievement(
                id="daily_challenge_30_streak",
                name="月度挑战者",
                description="连续30天完成每日挑战",
                category=AchievementCategory.DAILY_CHALLENGE,
                achievement_type=AchievementType.STREAK,
                target_value=30,
                reward=AchievementReward(skill_points=200, title="月度挑战者")
            ),
            "use_safe_zone": Achievement(
                id="use_safe_zone",
                name="安全第一",
                description="使用安全区特殊方块",
                category=AchievementCategory.SPECIAL,
                achievement_type=AchievementType.COUNT,
                target_value=1,
                reward=AchievementReward(skill_points=5)
            ),
            "use_teleport": Achievement(
                id="use_teleport",
                name="瞬间移动",
                description="使用传送门特殊方块",
                category=AchievementCategory.SPECIAL,
                achievement_type=AchievementType.COUNT,
                target_value=1,
                reward=AchievementReward(skill_points=5)
            ),
            "use_scan": Achievement(
                id="use_scan",
                name="雷达探测",
                description="使用扫描器特殊方块",
                category=AchievementCategory.SPECIAL,
                achievement_type=AchievementType.COUNT,
                target_value=1,
                reward=AchievementReward(skill_points=5)
            ),
            "use_shield": Achievement(
                id="use_shield",
                name="护盾保护",
                description="使用护盾特殊方块",
                category=AchievementCategory.SPECIAL,
                achievement_type=AchievementType.COUNT,
                target_value=1,
                reward=AchievementReward(skill_points=5)
            ),
            "no_flag_win": Achievement(
                id="no_flag_win",
                name="直觉扫雷",
                description="不使用旗帜标记赢得游戏",
                category=AchievementCategory.GENERAL,
                achievement_type=AchievementType.COUNT,
                target_value=1,
                reward=AchievementReward(skill_points=20)
            ),
            "perfect_game": Achievement(
                id="perfect_game",
                name="完美扫雷",
                description="第一次点击就揭开所有安全方块",
                category=AchievementCategory.GENERAL,
                achievement_type=AchievementType.COUNT,
                target_value=1,
                reward=AchievementReward(skill_points=50, title="完美扫雷者")
            ),
            "all_difficulties": Achievement(
                id="all_difficulties",
                name="全能扫雷者",
                description="在所有难度下都赢得游戏",
                category=AchievementCategory.GENERAL,
                achievement_type=AchievementType.COUNT,
                target_value=3,
                reward=AchievementReward(skill_points=30, title="全能扫雷者")
            )
        }
    
    def _load_achievements(self) -> None:
        import os
        import json
        
        save_path = os.path.join(self.save_dir, "achievements.json")
        if not os.path.exists(save_path):
            return
        
        try:
            with open(save_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            for achievement_id, achievement_data in data.items():
                if achievement_id in self.achievements:
                    achievement = self.achievements[achievement_id]
                    achievement.unlocked = achievement_data.get("unlocked", False)
                    achievement.progress = achievement_data.get("progress", 0.0)
                    
                    if achievement_data.get("unlocked_at"):
                        achievement.unlocked_at = datetime.fromisoformat(achievement_data["unlocked_at"])
        except Exception as e:
            print(f"加载成就数据失败: {e}")
    
    def _save_achievements(self) -> None:
        import os
        import json
        
        save_path = os.path.join(self.save_dir, "achievements.json")
        
        try:
            data = {}
            for achievement_id, achievement in self.achievements.items():
                data[achievement_id] = {
                    "unlocked": achievement.unlocked,
                    "progress": achievement.progress,
                    "unlocked_at": achievement.unlocked_at.isoformat() if achievement.unlocked_at else None
                }
            
            with open(save_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存成就数据失败: {e}")
    
    def get_achievement(self, achievement_id: str) -> Optional[Achievement]:
        return self.achievements.get(achievement_id)
    
    def get_all_achievements(self) -> List[Achievement]:
        return list(self.achievements.values())
    
    def get_achievements_by_category(self, category: AchievementCategory) -> List[Achievement]:
        return [a for a in self.achievements.values() if a.category == category]
    
    def get_unlocked_achievements(self) -> List[Achievement]:
        return [a for a in self.achievements.values() if a.unlocked]
    
    def get_locked_achievements(self) -> List[Achievement]:
        return [a for a in self.achievements.values() if not a.unlocked and not a.hidden]
    
    def update_achievement(self, achievement_id: str, current_value: float, 
                          condition_data: Any = None) -> bool:
        achievement = self.achievements.get(achievement_id)
        if not achievement:
            return False
        
        if achievement.check_unlock(current_value, condition_data):
            achievement.unlock()
            self._save_achievements()
            return True
        
        if achievement.progress != min(current_value, achievement.target_value):
            achievement.progress = min(current_value, achievement.target_value)
            self._save_achievements()
        
        return False
    
    def check_game_completion(self, won: bool, difficulty: str, mode: str, 
                            time_elapsed: float, flags_used: int,
                            first_click_revealed: int = 0) -> List[Achievement]:
        unlocked_achievements = []
        
        if won:
            self.update_achievement("first_win", 1)
            self.update_achievement("win_10_games", 1)
            self.update_achievement("win_100_games", 1)
            
            if difficulty == "easy" and time_elapsed <= 30:
                if self.update_achievement("easy_speed", time_elapsed):
                    unlocked_achievements.append(self.achievements["easy_speed"])
            
            if difficulty == "medium" and time_elapsed <= 120:
                if self.update_achievement("medium_speed", time_elapsed):
                    unlocked_achievements.append(self.achievements["medium_speed"])
            
            if difficulty == "hard" and time_elapsed <= 240:
                if self.update_achievement("hard_speed", time_elapsed):
                    unlocked_achievements.append(self.achievements["hard_speed"])
            
            if mode == "survival":
                pass
            
            if mode == "puzzle":
                self.update_achievement("puzzle_complete", 1)
                self.update_achievement("puzzle_10_complete", 1)
            
            if mode == "time_travel":
                if self.update_achievement("time_travel_win", 1):
                    unlocked_achievements.append(self.achievements["time_travel_win"])
            
            if mode == "daily_challenge":
                if self.update_achievement("daily_challenge_win", 1):
                    unlocked_achievements.append(self.achievements["daily_challenge_win"])
            
            if flags_used == 0:
                if self.update_achievement("no_flag_win", 1):
                    unlocked_achievements.append(self.achievements["no_flag_win"])
            
            if first_click_revealed > 0:
                pass
        
        return unlocked_achievements
    
    def check_special_cell_usage(self, cell_type: str) -> Optional[Achievement]:
        achievement_map = {
            "safe_zone": "use_safe_zone",
            "teleport": "use_teleport",
            "teleport_activated": "use_teleport",
            "scan": "use_scan",
            "scan_row": "use_scan",
            "scan_column": "use_scan",
            "shield": "use_shield"
        }
        
        achievement_id = achievement_map.get(cell_type)
        if achievement_id and self.update_achievement(achievement_id, 1):
            return self.achievements[achievement_id]
        
        return None
    
    def check_daily_challenge_streak(self, streak: int) -> List[Achievement]:
        unlocked_achievements = []
        
        if self.update_achievement("daily_challenge_7_streak", streak):
            unlocked_achievements.append(self.achievements["daily_challenge_7_streak"])
        
        if self.update_achievement("daily_challenge_30_streak", streak):
            unlocked_achievements.append(self.achievements["daily_challenge_30_streak"])
        
        return unlocked_achievements
    
    def check_survival_mines(self, mines_added: int) -> List[Achievement]:
        unlocked_achievements = []
        
        if self.update_achievement("survival_10_mines", mines_added):
            unlocked_achievements.append(self.achievements["survival_10_mines"])
        
        if self.update_achievement("survival_20_mines", mines_added):
            unlocked_achievements.append(self.achievements["survival_20_mines"])
        
        return unlocked_achievements
    
    def get_total_skill_points_earned(self) -> int:
        return sum(a.reward.skill_points for a in self.achievements.values() if a.unlocked)
    
    def get_completion_percentage(self) -> float:
        total = len(self.achievements)
        unlocked = len([a for a in self.achievements.values() if a.unlocked])
        return (unlocked / total * 100) if total > 0 else 0.0
