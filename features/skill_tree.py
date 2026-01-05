import json
import os
from typing import Dict, List, Optional, Tuple
from enum import Enum


class SkillType(Enum):
    RADAR_ENHANCEMENT = "radar_enhancement"
    SAFE_STEP_MASTER = "safe_step_master"
    EXTRA_LIFE_PRO = "extra_life_pro"
    TIME_EXTENSION = "time_extension"
    MINE_DETECTION = "mine_detection"
    SHIELD_MASTER = "shield_master"
    SCAN_RANGE = "scan_range"
    ENERGY_BOOST = "energy_boost"
    QUICK_REVEAL = "quick_reveal"
    FLAG_MASTER = "flag_master"


class Skill:
    def __init__(self, skill_type: SkillType, name: str, description: str, 
                 max_level: int, base_cost: int, requirements: List[SkillType] = None):
        self.skill_type = skill_type
        self.name = name
        self.description = description
        self.max_level = max_level
        self.base_cost = base_cost
        self.requirements = requirements or []
        self.current_level = 0

    def get_cost(self) -> int:
        return self.base_cost * (self.current_level + 1)

    def can_upgrade(self, skill_points: int, unlocked_skills: List[SkillType]) -> bool:
        if self.current_level >= self.max_level:
            return False
        if skill_points < self.get_cost():
            return False
        for req in self.requirements:
            if req not in unlocked_skills:
                return False
        return True

    def upgrade(self) -> bool:
        if self.current_level < self.max_level:
            self.current_level += 1
            return True
        return False

    def get_effect_description(self) -> str:
        if self.current_level == 0:
            return f"{self.description} (未解锁)"
        return f"{self.description} (等级 {self.current_level}/{self.max_level})"

    def to_dict(self) -> Dict:
        return {
            "skill_type": self.skill_type.value,
            "name": self.name,
            "description": self.description,
            "max_level": self.max_level,
            "base_cost": self.base_cost,
            "requirements": [req.value for req in self.requirements],
            "current_level": self.current_level
        }

    @staticmethod
    def from_dict(data: Dict) -> 'Skill':
        skill_type = SkillType(data["skill_type"])
        skill = Skill(
            skill_type,
            data["name"],
            data["description"],
            data["max_level"],
            data["base_cost"],
            [SkillType(req) for req in data["requirements"]]
        )
        skill.current_level = data["current_level"]
        return skill


class SkillTree:
    def __init__(self):
        self.skills: Dict[SkillType, Skill] = {}
        self.skill_points = 0
        self.total_skill_points_earned = 0
        self._init_skills()

    def _init_skills(self) -> None:
        self.skills = {
            SkillType.RADAR_ENHANCEMENT: Skill(
                SkillType.RADAR_ENHANCEMENT,
                "雷达增强",
                "增加雷达扫描范围",
                5,
                100
            ),
            SkillType.SAFE_STEP_MASTER: Skill(
                SkillType.SAFE_STEP_MASTER,
                "安全步大师",
                "增加安全步的使用次数",
                5,
                100
            ),
            SkillType.EXTRA_LIFE_PRO: Skill(
                SkillType.EXTRA_LIFE_PRO,
                "额外生命专业版",
                "减少额外生命的冷却时间",
                5,
                150
            ),
            SkillType.TIME_EXTENSION: Skill(
                SkillType.TIME_EXTENSION,
                "时间延长",
                "增加时间限制",
                3,
                200
            ),
            SkillType.MINE_DETECTION: Skill(
                SkillType.MINE_DETECTION,
                "地雷检测",
                "提高地雷检测准确率",
                3,
                150,
                [SkillType.RADAR_ENHANCEMENT]
            ),
            SkillType.SHIELD_MASTER: Skill(
                SkillType.SHIELD_MASTER,
                "护盾大师",
                "增加护盾持续时间",
                3,
                150
            ),
            SkillType.SCAN_RANGE: Skill(
                SkillType.SCAN_RANGE,
                "扫描范围",
                "增加扫描方块的范围",
                3,
                150,
                [SkillType.MINE_DETECTION]
            ),
            SkillType.ENERGY_BOOST: Skill(
                SkillType.ENERGY_BOOST,
                "能量提升",
                "增加最大能量值",
                5,
                100
            ),
            SkillType.QUICK_REVEAL: Skill(
                SkillType.QUICK_REVEAL,
                "快速揭示",
                "加快揭示方块的速度",
                3,
                150,
                [SkillType.ENERGY_BOOST]
            ),
            SkillType.FLAG_MASTER: Skill(
                SkillType.FLAG_MASTER,
                "旗帜大师",
                "提高旗帜的准确性",
                3,
                100
            )
        }

    def get_skill(self, skill_type: SkillType) -> Optional[Skill]:
        return self.skills.get(skill_type)

    def get_all_skills(self) -> List[Skill]:
        return list(self.skills.values())

    def get_unlocked_skills(self) -> List[SkillType]:
        return [skill_type for skill_type, skill in self.skills.items() 
                if skill.current_level > 0]

    def upgrade_skill(self, skill_type: SkillType) -> bool:
        skill = self.get_skill(skill_type)
        if not skill:
            return False
        
        unlocked_skills = self.get_unlocked_skills()
        if not skill.can_upgrade(self.skill_points, unlocked_skills):
            return False
        
        cost = skill.get_cost()
        if self.skill_points < cost:
            return False
        
        self.skill_points -= cost
        return skill.upgrade()

    def add_skill_points(self, points: int) -> None:
        self.skill_points += points
        self.total_skill_points_earned += points

    def get_skill_effect(self, skill_type: SkillType) -> float:
        skill = self.get_skill(skill_type)
        if not skill:
            return 0.0
        
        level = skill.current_level
        if level == 0:
            return 0.0
        
        if skill_type == SkillType.RADAR_ENHANCEMENT:
            return level * 0.2
        elif skill_type == SkillType.SAFE_STEP_MASTER:
            return level
        elif skill_type == SkillType.EXTRA_LIFE_PRO:
            return level * 0.1
        elif skill_type == SkillType.TIME_EXTENSION:
            return level * 30.0
        elif skill_type == SkillType.MINE_DETECTION:
            return level * 0.1
        elif skill_type == SkillType.SHIELD_MASTER:
            return level * 5.0
        elif skill_type == SkillType.SCAN_RANGE:
            return level
        elif skill_type == SkillType.ENERGY_BOOST:
            return level * 20
        elif skill_type == SkillType.QUICK_REVEAL:
            return level * 0.1
        elif skill_type == SkillType.FLAG_MASTER:
            return level * 0.05
        
        return 0.0

    def get_total_level(self) -> int:
        return sum(skill.current_level for skill in self.skills.values())

    def get_max_total_level(self) -> int:
        return sum(skill.max_level for skill in self.skills.values())

    def get_progress_percentage(self) -> float:
        max_level = self.get_max_total_level()
        if max_level == 0:
            return 0.0
        return (self.get_total_level() / max_level) * 100

    def reset_skills(self) -> None:
        refund = 0
        for skill in self.skills.values():
            for level in range(skill.current_level):
                refund += skill.base_cost * (level + 1)
            skill.current_level = 0
        self.skill_points += refund

    def to_dict(self) -> Dict:
        return {
            "skill_points": self.skill_points,
            "total_skill_points_earned": self.total_skill_points_earned,
            "skills": {skill_type.value: skill.to_dict() 
                      for skill_type, skill in self.skills.items()}
        }

    def from_dict(self, data: Dict) -> None:
        self.skill_points = data["skill_points"]
        self.total_skill_points_earned = data["total_skill_points_earned"]
        
        for skill_type_str, skill_data in data["skills"].items():
            skill_type = SkillType(skill_type_str)
            if skill_type in self.skills:
                self.skills[skill_type] = Skill.from_dict(skill_data)


class SkillTreeManager:
    def __init__(self, save_dir: str = "skill_trees"):
        self.save_dir = save_dir
        self._ensure_save_directory()
        self.skill_tree = SkillTree()

    def _ensure_save_directory(self) -> None:
        if not os.path.exists(self.save_dir):
            os.makedirs(self.save_dir)

    def _get_save_file_path(self) -> str:
        return os.path.join(self.save_dir, "skill_tree.json")

    def save_skill_tree(self) -> bool:
        try:
            save_path = self._get_save_file_path()
            with open(save_path, 'w', encoding='utf-8') as f:
                json.dump(self.skill_tree.to_dict(), f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"保存技能树失败: {e}")
            return False

    def load_skill_tree(self) -> bool:
        try:
            save_path = self._get_save_file_path()
            if not os.path.exists(save_path):
                return False
            
            with open(save_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            self.skill_tree.from_dict(data)
            return True
        except Exception as e:
            print(f"加载技能树失败: {e}")
            return False

    def get_skill_tree(self) -> SkillTree:
        return self.skill_tree

    def award_skill_points(self, points: int) -> None:
        self.skill_tree.add_skill_points(points)
        self.save_skill_tree()

    def upgrade_skill(self, skill_type: SkillType) -> bool:
        success = self.skill_tree.upgrade_skill(skill_type)
        if success:
            self.save_skill_tree()
        return success

    def reset_skill_tree(self) -> bool:
        self.skill_tree.reset_skills()
        return self.save_skill_tree()

    def get_statistics(self) -> Dict:
        return {
            "total_skill_points": self.skill_tree.skill_points,
            "total_points_earned": self.skill_tree.total_skill_points_earned,
            "total_level": self.skill_tree.get_total_level(),
            "max_total_level": self.skill_tree.get_max_total_level(),
            "progress_percentage": self.skill_tree.get_progress_percentage(),
            "unlocked_skills": len(self.skill_tree.get_unlocked_skills()),
            "total_skills": len(self.skill_tree.skills)
        }
