from typing import Dict, Tuple


class ThemeManager:
    def __init__(self):
        self.current_theme = "classic"
        self.themes = {
            "classic": {
                "name": "经典Windows",
                "description": "经典Windows扫雷风格",
                "background": (192, 192, 192),
                "cell_hidden": (192, 192, 192),
                "cell_revealed": (220, 220, 220),
                "cell_hover": (200, 200, 200),
                "border_light": (255, 255, 255),
                "border_dark": (128, 128, 128),
                "mine": (0, 0, 0),
                "flag": (255, 0, 0),
                "text": (0, 0, 0),
                "special_safe_zone": (100, 255, 100),
                "special_teleport": (100, 100, 255),
                "special_scan": (255, 255, 100),
                "special_shield": (255, 100, 255),
                "special_color_change": (255, 150, 0),
                "particle_colors": [(255, 255, 255), (200, 200, 200), (150, 150, 150)]
            },
            "dark": {
                "name": "黑暗模式",
                "description": "护眼的黑暗主题",
                "background": (40, 40, 40),
                "cell_hidden": (60, 60, 60),
                "cell_revealed": (80, 80, 80),
                "cell_hover": (70, 70, 70),
                "border_light": (100, 100, 100),
                "border_dark": (30, 30, 30),
                "mine": (200, 200, 200),
                "flag": (255, 100, 100),
                "text": (220, 220, 220),
                "special_safe_zone": (80, 200, 80),
                "special_teleport": (80, 80, 200),
                "special_scan": (200, 200, 80),
                "special_shield": (200, 80, 200),
                "special_color_change": (200, 120, 50),
                "particle_colors": [(100, 100, 100), (150, 150, 150), (200, 200, 200)]
            },
            "pixel": {
                "name": "像素艺术",
                "description": "复古像素风格",
                "background": (50, 50, 70),
                "cell_hidden": (70, 70, 90),
                "cell_revealed": (90, 90, 110),
                "cell_hover": (80, 80, 100),
                "border_light": (120, 120, 140),
                "border_dark": (40, 40, 60),
                "mine": (255, 255, 100),
                "flag": (255, 50, 50),
                "text": (255, 255, 255),
                "special_safe_zone": (100, 255, 150),
                "special_teleport": (150, 100, 255),
                "special_scan": (255, 255, 100),
                "special_shield": (255, 150, 255),
                "special_color_change": (255, 200, 50),
                "particle_colors": [(255, 255, 100), (100, 255, 150), (150, 100, 255)]
            },
            "sci_fi": {
                "name": "科幻主题",
                "description": "未来科技风格",
                "background": (10, 20, 30),
                "cell_hidden": (20, 40, 60),
                "cell_revealed": (30, 60, 90),
                "cell_hover": (25, 50, 75),
                "border_light": (50, 100, 150),
                "border_dark": (10, 20, 30),
                "mine": (0, 255, 255),
                "flag": (255, 50, 100),
                "text": (100, 200, 255),
                "special_safe_zone": (50, 255, 100),
                "special_teleport": (100, 50, 255),
                "special_scan": (255, 255, 50),
                "special_shield": (255, 100, 200),
                "special_color_change": (255, 200, 100),
                "particle_colors": [(0, 255, 255), (50, 255, 100), (100, 50, 255)]
            }
        }

    def get_theme(self, theme_name: str) -> Dict:
        return self.themes.get(theme_name, self.themes["classic"])

    def get_current_theme(self) -> Dict:
        return self.themes[self.current_theme]

    def set_theme(self, theme_name: str) -> bool:
        if theme_name in self.themes:
            self.current_theme = theme_name
            return True
        return False

    def get_theme_list(self) -> list:
        return list(self.themes.keys())

    def get_theme_info(self, theme_name: str) -> Dict:
        if theme_name in self.themes:
            theme = self.themes[theme_name]
            return {
                "name": theme["name"],
                "description": theme["description"]
            }
        return {}

    def get_all_themes_info(self) -> Dict[str, Dict]:
        return {
            theme_name: {
                "name": theme["name"],
                "description": theme["description"]
            }
            for theme_name, theme in self.themes.items()
        }
