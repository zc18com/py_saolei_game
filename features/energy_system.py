from typing import Dict, List, Optional, Tuple
from enum import Enum


class EnergyType(Enum):
    BASIC = "basic"
    POWER = "power"
    ULTIMATE = "ultimate"


class AbilityType(Enum):
    REVEAL_SAFE = "reveal_safe"
    SCAN_AREA = "scan_area"
    PROTECT_CELL = "protect_cell"
    TIME_FREEZE = "time_freeze"
    MINE_DETECTOR = "mine_detector"
    AUTO_FLAG = "auto_flag"
    DOUBLE_POINTS = "double_points"
    SHIELD_BARRIER = "shield_barrier"


class Ability:
    def __init__(self, ability_type: AbilityType, name: str, description: str, 
                 energy_cost: int, cooldown: float, duration: Optional[float] = None):
        self.type = ability_type
        self.name = name
        self.description = description
        self.energy_cost = energy_cost
        self.cooldown = cooldown
        self.duration = duration
        self.current_cooldown = 0.0
        self.active = False
        self.active_time = 0.0

    def can_use(self) -> bool:
        return self.current_cooldown <= 0 and not self.active

    def use(self) -> bool:
        if self.can_use():
            self.current_cooldown = self.cooldown
            if self.duration:
                self.active = True
                self.active_time = 0.0
            return True
        return False

    def update(self, dt: float) -> None:
        if self.current_cooldown > 0:
            self.current_cooldown -= dt
            if self.current_cooldown < 0:
                self.current_cooldown = 0
        
        if self.active:
            self.active_time += dt
            if self.active_time >= self.duration:
                self.active = False
                self.active_time = 0.0

    def get_cooldown_progress(self) -> float:
        if self.cooldown > 0:
            return 1.0 - (self.current_cooldown / self.cooldown)
        return 1.0

    def get_active_progress(self) -> float:
        if self.duration:
            return 1.0 - (self.active_time / self.duration)
        return 0.0


class EnergySystem:
    def __init__(self):
        self.max_energy = 100
        self.current_energy = 50
        self.energy_regen_rate = 5.0
        self.abilities: Dict[AbilityType, Ability] = {}
        self.active_effects: List[Dict] = []
        self._init_abilities()

    def _init_abilities(self) -> None:
        self.abilities = {
            AbilityType.REVEAL_SAFE: Ability(
                AbilityType.REVEAL_SAFE,
                "安全揭示",
                "揭示一个安全区域",
                energy_cost=15,
                cooldown=10.0
            ),
            AbilityType.SCAN_AREA: Ability(
                AbilityType.SCAN_AREA,
                "区域扫描",
                "扫描3x3区域显示地雷数量",
                energy_cost=20,
                cooldown=15.0
            ),
            AbilityType.PROTECT_CELL: Ability(
                AbilityType.PROTECT_CELL,
                "保护方块",
                "保护一个方块不被地雷伤害",
                energy_cost=25,
                cooldown=20.0,
                duration=10.0
            ),
            AbilityType.TIME_FREEZE: Ability(
                AbilityType.TIME_FREEZE,
                "时间冻结",
                "冻结游戏计时器",
                energy_cost=30,
                cooldown=30.0,
                duration=5.0
            ),
            AbilityType.MINE_DETECTOR: Ability(
                AbilityType.MINE_DETECTOR,
                "地雷探测",
                "高亮显示一个地雷",
                energy_cost=35,
                cooldown=25.0
            ),
            AbilityType.AUTO_FLAG: Ability(
                AbilityType.AUTO_FLAG,
                "自动标记",
                "自动标记所有确定的地雷",
                energy_cost=40,
                cooldown=20.0
            ),
            AbilityType.DOUBLE_POINTS: Ability(
                AbilityType.DOUBLE_POINTS,
                "双倍积分",
                "获得双倍积分",
                energy_cost=45,
                cooldown=30.0,
                duration=10.0
            ),
            AbilityType.SHIELD_BARRIER: Ability(
                AbilityType.SHIELD_BARRIER,
                "护盾屏障",
                "免疫一次地雷爆炸",
                energy_cost=50,
                cooldown=40.0,
                duration=15.0
            )
        }

    def add_energy(self, amount: int) -> None:
        self.current_energy += amount
        if self.current_energy > self.max_energy:
            self.current_energy = self.max_energy

    def use_energy(self, amount: int) -> bool:
        if self.current_energy >= amount:
            self.current_energy -= amount
            return True
        return False

    def get_energy_percentage(self) -> float:
        return self.current_energy / self.max_energy

    def can_use_ability(self, ability_type: AbilityType) -> bool:
        if ability_type not in self.abilities:
            return False
        ability = self.abilities[ability_type]
        return ability.can_use() and self.current_energy >= ability.energy_cost

    def use_ability(self, ability_type: AbilityType) -> bool:
        if not self.can_use_ability(ability_type):
            return False
        
        ability = self.abilities[ability_type]
        if self.use_energy(ability.energy_cost):
            ability.use()
            self.active_effects.append({
                "type": ability_type,
                "duration": ability.duration,
                "elapsed": 0.0,
                "active": ability.active
            })
            return True
        return False

    def update(self, dt: float) -> None:
        self.current_energy += self.energy_regen_rate * dt
        if self.current_energy > self.max_energy:
            self.current_energy = self.max_energy
        
        for ability in self.abilities.values():
            ability.update(dt)
        
        for effect in self.active_effects[:]:
            effect["elapsed"] += dt
            if effect["duration"] and effect["elapsed"] >= effect["duration"]:
                effect["active"] = False
                self.active_effects.remove(effect)

    def get_ability(self, ability_type: AbilityType) -> Optional[Ability]:
        return self.abilities.get(ability_type)

    def get_all_abilities(self) -> Dict[AbilityType, Ability]:
        return self.abilities

    def get_available_abilities(self) -> List[Ability]:
        return [ability for ability in self.abilities.values() 
                if self.can_use_ability(ability.type)]

    def get_active_effects(self) -> List[Dict]:
        return [effect for effect in self.active_effects if effect["active"]]

    def is_ability_active(self, ability_type: AbilityType) -> bool:
        return any(effect["type"] == ability_type and effect["active"] 
                  for effect in self.active_effects)

    def reset(self) -> None:
        self.current_energy = 50
        self.active_effects.clear()
        for ability in self.abilities.values():
            ability.current_cooldown = 0.0
            ability.active = False
            ability.active_time = 0.0

    def set_max_energy(self, max_energy: int) -> None:
        self.max_energy = max_energy
        if self.current_energy > self.max_energy:
            self.current_energy = self.max_energy

    def set_energy_regen_rate(self, rate: float) -> None:
        self.energy_regen_rate = rate

    def get_ability_info(self, ability_type: AbilityType) -> Optional[Dict]:
        ability = self.abilities.get(ability_type)
        if ability:
            return {
                "name": ability.name,
                "description": ability.description,
                "energy_cost": ability.energy_cost,
                "cooldown": ability.cooldown,
                "duration": ability.duration,
                "can_use": self.can_use_ability(ability_type),
                "cooldown_progress": ability.get_cooldown_progress(),
                "active_progress": ability.get_active_progress()
            }
        return None

    def get_all_abilities_info(self) -> Dict[str, Dict]:
        return {
            ability_type.value: self.get_ability_info(ability_type)
            for ability_type in self.abilities
        }

    def get_energy_status(self) -> Dict:
        return {
            "current": self.current_energy,
            "max": self.max_energy,
            "percentage": self.get_energy_percentage(),
            "regen_rate": self.energy_regen_rate
        }

    def upgrade_ability(self, ability_type: AbilityType, upgrade_type: str) -> bool:
        ability = self.abilities.get(ability_type)
        if not ability:
            return False
        
        if upgrade_type == "reduce_cost":
            ability.energy_cost = max(5, ability.energy_cost - 5)
        elif upgrade_type == "reduce_cooldown":
            ability.cooldown = max(2.0, ability.cooldown - 2.0)
        elif upgrade_type == "increase_duration" and ability.duration:
            ability.duration += 2.0
        
        return True
