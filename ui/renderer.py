import pygame
from typing import Optional, Tuple, Dict
from game.board import GameBoard
from game.cell import EnhancedCell, SpecialCellType, CellState


class Renderer:
    def __init__(self, screen_width: int = 800, screen_height: int = 600):
        self.screen = pygame.display.set_mode((screen_width, screen_height))
        pygame.display.set_caption("Windows扫雷创意版")
        self.clock = pygame.time.Clock()
        
        chinese_fonts = [
            "C:/Windows/Fonts/msyh.ttc",
            "C:/Windows/Fonts/simhei.ttf",
            "C:/Windows/Fonts/simsun.ttc",
            "msyh",
            "simhei",
            "simsun"
        ]
        
        self.font_large = None
        self.font_medium = None
        self.font_small = None
        
        for font_path in chinese_fonts:
            try:
                self.font_large = pygame.font.Font(font_path, 48)
                self.font_medium = pygame.font.Font(font_path, 36)
                self.font_small = pygame.font.Font(font_path, 24)
                break
            except:
                continue
        
        if self.font_large is None:
            self.font_large = pygame.font.SysFont("microsoftyahei", 48)
            self.font_medium = pygame.font.SysFont("microsoftyahei", 36)
            self.font_small = pygame.font.SysFont("microsoftyahei", 24)
        
        self.cell_size = 30
        self.board_offset_x = 50
        self.board_offset_y = 100
        self.current_theme = "classic"
        self.themes = self._init_themes()
        self.particles = []
        self.animations = []

    def _init_themes(self) -> Dict:
        return {
            "classic": {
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
                "special_color_change": (255, 150, 0)
            },
            "dark": {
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
                "special_color_change": (200, 120, 50)
            },
            "pixel": {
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
                "special_color_change": (255, 200, 50)
            },
            "sci_fi": {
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
                "special_color_change": (255, 200, 100)
            }
        }

    def set_theme(self, theme_name: str) -> None:
        if theme_name in self.themes:
            self.current_theme = theme_name

    def get_theme(self) -> Dict:
        return self.themes[self.current_theme]

    def clear_screen(self) -> None:
        theme = self.get_theme()
        self.screen.fill(theme["background"])

    def draw_cell(self, cell: EnhancedCell, hover: bool = False) -> None:
        theme = self.get_theme()
        rect = cell.get_rect(self.cell_size, self.board_offset_x, self.board_offset_y)
        
        if cell.is_revealed:
            color = theme["cell_revealed"]
            if cell.is_safe_zone:
                color = theme["special_safe_zone"]
        else:
            color = theme["cell_hidden"] if not hover else theme["cell_hover"]
        
        pygame.draw.rect(self.screen, color, rect)
        pygame.draw.rect(self.screen, theme["border_dark"], rect, 1)
        
        if not cell.is_revealed:
            pygame.draw.line(self.screen, theme["border_light"], 
                           (rect.left, rect.top), (rect.right, rect.top), 2)
            pygame.draw.line(self.screen, theme["border_light"], 
                           (rect.left, rect.top), (rect.left, rect.bottom), 2)
            pygame.draw.line(self.screen, theme["border_dark"], 
                           (rect.right, rect.top), (rect.right, rect.bottom), 2)
            pygame.draw.line(self.screen, theme["border_dark"], 
                           (rect.left, rect.bottom), (rect.right, rect.bottom), 2)
        
        if cell.is_revealed:
            if cell.is_mine:
                self._draw_mine(rect)
            elif cell.neighbor_mines > 0:
                self._draw_number(rect, cell.neighbor_mines)
        elif cell.is_flagged:
            self._draw_flag(rect)
        elif cell.is_questioned:
            self._draw_question(rect)
        
        if cell.special_type and not cell.is_revealed:
            self._draw_special_indicator(rect, cell.special_type)

    def _draw_mine(self, rect: pygame.Rect) -> None:
        theme = self.get_theme()
        center_x = rect.centerx
        center_y = rect.centery
        radius = min(rect.width, rect.height) // 4
        
        pygame.draw.circle(self.screen, theme["mine"], (center_x, center_y), radius)
        pygame.draw.circle(self.screen, (100, 100, 100), (center_x - 2, center_y - 2), radius // 3)

    def _draw_flag(self, rect: pygame.Rect) -> None:
        theme = self.get_theme()
        center_x = rect.centerx
        center_y = rect.centery
        
        pygame.draw.line(self.screen, theme["text"], 
                        (center_x, center_y - 10), (center_x, center_y + 10), 2)
        pygame.draw.polygon(self.screen, theme["flag"], [
            (center_x, center_y - 10),
            (center_x + 10, center_y - 5),
            (center_x, center_y)
        ])

    def _draw_question(self, rect: pygame.Rect) -> None:
        theme = self.get_theme()
        text = self.font_small.render("?", True, theme["text"])
        text_rect = text.get_rect(center=rect.center)
        self.screen.blit(text, text_rect)

    def _draw_number(self, rect: pygame.Rect, number: int) -> None:
        colors = {
            1: (0, 0, 255),
            2: (0, 128, 0),
            3: (255, 0, 0),
            4: (0, 0, 128),
            5: (128, 0, 0),
            6: (0, 128, 128),
            7: (0, 0, 0),
            8: (128, 128, 128)
        }
        
        color = colors.get(number, (0, 0, 0))
        text = self.font_medium.render(str(number), True, color)
        text_rect = text.get_rect(center=rect.center)
        self.screen.blit(text, text_rect)

    def _draw_special_indicator(self, rect: pygame.Rect, special_type: SpecialCellType) -> None:
        theme = self.get_theme()
        indicator_colors = {
            SpecialCellType.SAFE_ZONE: theme["special_safe_zone"],
            SpecialCellType.TELEPORT: theme["special_teleport"],
            SpecialCellType.SCAN: theme["special_scan"],
            SpecialCellType.SHIELD: theme["special_shield"],
            SpecialCellType.COLOR_CHANGE: theme["special_color_change"]
        }
        
        color = indicator_colors.get(special_type, (255, 255, 255))
        pygame.draw.circle(self.screen, color, rect.center, 3)

    def draw_board(self, board: GameBoard, mouse_pos: Optional[Tuple[int, int]] = None) -> None:
        for x in range(board.width):
            for y in range(board.height):
                cell = board.get_cell(x, y)
                if cell:
                    hover = False
                    if mouse_pos:
                        rect = cell.get_rect(self.cell_size, self.board_offset_x, self.board_offset_y)
                        hover = rect.collidepoint(mouse_pos)
                    self.draw_cell(cell, hover)

    def draw_hud(self, time_elapsed: float, remaining_mines: int, mode: str = "classic") -> None:
        theme = self.get_theme()
        
        time_text = f"时间: {int(time_elapsed)}s"
        mines_text = f"地雷: {remaining_mines}"
        mode_text = f"模式: {mode}"
        
        time_surface = self.font_medium.render(time_text, True, theme["text"])
        mines_surface = self.font_medium.render(mines_text, True, theme["text"])
        mode_surface = self.font_small.render(mode_text, True, theme["text"])
        
        self.screen.blit(time_surface, (50, 20))
        self.screen.blit(mines_surface, (300, 20))
        self.screen.blit(mode_surface, (550, 30))

    def draw_game_over(self, won: bool) -> None:
        theme = self.get_theme()
        
        if won:
            text = "恭喜胜利！"
            color = (0, 200, 0)
        else:
            text = "游戏结束"
            color = (200, 0, 0)
        
        text_surface = self.font_large.render(text, True, color)
        text_rect = text_surface.get_rect(center=(self.screen.get_width() // 2, 
                                                  self.screen.get_height() // 2))
        
        overlay = pygame.Surface((self.screen.get_width(), self.screen.get_height()))
        overlay.set_alpha(180)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))
        self.screen.blit(text_surface, text_rect)

    def draw_menu(self, menu_items: list, selected_index: int) -> None:
        theme = self.get_theme()
        
        title = self.font_large.render("Windows扫雷创意版", True, theme["text"])
        title_rect = title.get_rect(center=(self.screen.get_width() // 2, 100))
        self.screen.blit(title, title_rect)
        
        for i, item in enumerate(menu_items):
            color = theme["special_teleport"] if i == selected_index else theme["text"]
            text = self.font_medium.render(item, True, color)
            text_rect = text.get_rect(center=(self.screen.get_width() // 2, 200 + i * 50))
            self.screen.blit(text, text_rect)

    def draw_powerup_bar(self, energy: int, max_energy: int) -> None:
        theme = self.get_theme()
        
        bar_width = 200
        bar_height = 20
        bar_x = 50
        bar_y = 60
        
        pygame.draw.rect(self.screen, theme["border_dark"], 
                        (bar_x, bar_y, bar_width, bar_height), 2)
        
        fill_width = int((energy / max_energy) * (bar_width - 4))
        pygame.draw.rect(self.screen, theme["special_scan"], 
                        (bar_x + 2, bar_y + 2, fill_width, bar_height - 4))
        
        energy_text = f"能量: {energy}/{max_energy}"
        text = self.font_small.render(energy_text, True, theme["text"])
        self.screen.blit(text, (bar_x + bar_width + 10, bar_y))

    def add_particle(self, x: int, y: int, color: Tuple[int, int, int]) -> None:
        self.particles.append({
            "x": x,
            "y": y,
            "vx": (pygame.time.get_ticks() % 10 - 5) * 0.5,
            "vy": (pygame.time.get_ticks() % 10 - 5) * 0.5,
            "life": 1.0,
            "color": color
        })

    def update_particles(self, dt: float) -> None:
        for particle in self.particles[:]:
            particle["x"] += particle["vx"]
            particle["y"] += particle["vy"]
            particle["life"] -= dt * 2
            
            if particle["life"] <= 0:
                self.particles.remove(particle)

    def draw_particles(self) -> None:
        for particle in self.particles:
            alpha = int(particle["life"] * 255)
            color = (*particle["color"], alpha)
            pygame.draw.circle(self.screen, color[:3], 
                             (int(particle["x"]), int(particle["y"])), 3)

    def update(self, dt: float) -> None:
        self.update_particles(dt)

    def flip(self) -> None:
        pygame.display.flip()

    def tick(self, fps: int = 60) -> None:
        self.clock.tick(fps)

    def get_cell_at_position(self, pos: Tuple[int, int], board: GameBoard) -> Optional[Tuple[int, int]]:
        x = (pos[0] - self.board_offset_x) // self.cell_size
        y = (pos[1] - self.board_offset_y) // self.cell_size
        
        if 0 <= x < board.width and 0 <= y < board.height:
            return (x, y)
        return None

    def adjust_board_size(self, width: int, height: int) -> None:
        board_pixel_width = width * self.cell_size
        board_pixel_height = height * self.cell_size
        
        screen_width = max(board_pixel_width + 100, 800)
        screen_height = max(board_pixel_height + 150, 600)
        
        self.screen = pygame.display.set_mode((screen_width, screen_height))
        self.board_offset_x = (screen_width - board_pixel_width) // 2
        self.board_offset_y = (screen_height - board_pixel_height) // 2 + 30
