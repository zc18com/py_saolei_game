import pygame
from typing import List, Dict, Optional, Tuple, Callable
from enum import Enum


class MenuState(Enum):
    MAIN = "main"
    DIFFICULTY = "difficulty"
    MODE = "mode"
    SETTINGS = "settings"
    ACHIEVEMENTS = "achievements"
    PAUSE = "pause"
    GAME_OVER = "game_over"


class MenuItem:
    def __init__(self, text: str, action: Optional[Callable] = None, 
                 submenu: Optional[MenuState] = None, enabled: bool = True):
        self.text = text
        self.action = action
        self.submenu = submenu
        self.enabled = enabled
        self.hovered = False

    def trigger(self) -> Optional[MenuState]:
        if self.enabled and self.action:
            self.action()
        return self.submenu


class Menu:
    def __init__(self):
        self.current_state = MenuState.MAIN
        self.menu_items: Dict[MenuState, List[MenuItem]] = {}
        self.selected_index = 0
        self.visible = False
        self._init_menus()

    def _init_menus(self) -> None:
        self.menu_items[MenuState.MAIN] = [
            MenuItem("开始游戏", submenu=MenuState.DIFFICULTY),
            MenuItem("游戏模式", submenu=MenuState.MODE),
            MenuItem("设置", submenu=MenuState.SETTINGS),
            MenuItem("成就", submenu=MenuState.ACHIEVEMENTS),
            MenuItem("退出游戏", action=self._exit_game)
        ]
        
        self.menu_items[MenuState.DIFFICULTY] = [
            MenuItem("简单", submenu=MenuState.MODE),
            MenuItem("中等", submenu=MenuState.MODE),
            MenuItem("困难", submenu=MenuState.MODE),
            MenuItem("自定义", submenu=MenuState.MODE),
            MenuItem("返回", submenu=MenuState.MAIN)
        ]
        
        self.menu_items[MenuState.MODE] = [
            MenuItem("经典模式", submenu=MenuState.MAIN),
            MenuItem("时间旅行模式", submenu=MenuState.MAIN),
            MenuItem("解谜模式", submenu=MenuState.MAIN),
            MenuItem("生存模式", submenu=MenuState.MAIN),
            MenuItem("返回", submenu=MenuState.DIFFICULTY)
        ]
        
        self.menu_items[MenuState.SETTINGS] = [
            MenuItem("主题设置", submenu=MenuState.MAIN),
            MenuItem("音效设置", submenu=MenuState.MAIN),
            MenuItem("游戏设置", submenu=MenuState.MAIN),
            MenuItem("返回", submenu=MenuState.MAIN)
        ]
        
        self.menu_items[MenuState.ACHIEVEMENTS] = [
            MenuItem("查看成就", submenu=MenuState.MAIN),
            MenuItem("返回", submenu=MenuState.MAIN)
        ]
        
        self.menu_items[MenuState.PAUSE] = [
            MenuItem("继续游戏", action=self._resume_game),
            MenuItem("重新开始", action=self._restart_game),
            MenuItem("返回菜单", action=self._return_to_menu)
        ]
        
        self.menu_items[MenuState.GAME_OVER] = [
            MenuItem("重新开始", action=self._restart_game),
            MenuItem("返回菜单", action=self._return_to_menu)
        ]

    def _exit_game(self) -> None:
        pygame.event.post(pygame.event.Event(pygame.QUIT))

    def _resume_game(self) -> None:
        self.visible = False

    def _restart_game(self) -> None:
        self.visible = False

    def _return_to_menu(self) -> None:
        self.current_state = MenuState.MAIN
        self.visible = False

    def show(self, state: MenuState = MenuState.MAIN) -> None:
        self.current_state = state
        self.selected_index = 0
        self.visible = True

    def hide(self) -> None:
        self.visible = False

    def is_visible(self) -> bool:
        return self.visible

    def get_current_items(self) -> List[MenuItem]:
        return self.menu_items.get(self.current_state, [])

    def get_selected_item(self) -> Optional[MenuItem]:
        items = self.get_current_items()
        if 0 <= self.selected_index < len(items):
            return items[self.selected_index]
        return None

    def handle_key(self, key: int) -> Optional[MenuState]:
        if not self.visible:
            return None
        
        items = self.get_current_items()
        
        if key == pygame.K_UP:
            self.selected_index = (self.selected_index - 1) % len(items)
        elif key == pygame.K_DOWN:
            self.selected_index = (self.selected_index + 1) % len(items)
        elif key == pygame.K_RETURN or key == pygame.K_SPACE:
            selected_item = self.get_selected_item()
            if selected_item:
                new_state = selected_item.trigger()
                if new_state:
                    self.current_state = new_state
                    self.selected_index = 0
                return new_state
        elif key == pygame.K_ESCAPE:
            if self.current_state != MenuState.MAIN:
                self.current_state = MenuState.MAIN
                self.selected_index = 0
            else:
                self.visible = False
        
        return None

    def handle_mouse(self, pos: Tuple[int, int], clicked: bool = False, screen_size: Optional[Tuple[int, int]] = None) -> Optional[MenuState]:
        if not self.visible:
            return None
        
        items = self.get_current_items()
        
        if self.current_state == MenuState.GAME_OVER:
            panel_width = 400
            panel_height = 200
            screen_width = screen_size[0] if screen_size else 800
            panel_x = screen_width // 2 - panel_width // 2
            panel_y = 50
            
            panel_pos = (pos[0] - panel_x, pos[1] - panel_y)
            
            if panel_pos[0] < 0 or panel_pos[0] >= panel_width or panel_pos[1] < 0 or panel_pos[1] >= panel_height:
                return None
            
            item_height = 40
            item_width = 300
            start_y = 60
            item_x = panel_width // 2 - item_width // 2
            
            for i, item in enumerate(items):
                y = start_y + i * item_height
                rect = pygame.Rect(item_x, y, item_width, item_height)
                if rect.collidepoint(panel_pos):
                    self.selected_index = i
                    if clicked:
                        new_state = item.trigger()
                        if new_state:
                            self.current_state = new_state
                            self.selected_index = 0
                        return new_state
                    break
        else:
            for i, item in enumerate(items):
                item_rect = self._get_item_rect(i, len(items))
                if item_rect.collidepoint(pos):
                    self.selected_index = i
                    if clicked:
                        new_state = item.trigger()
                        if new_state:
                            self.current_state = new_state
                            self.selected_index = 0
                        return new_state
                    break
        
        return None

    def _get_item_rect(self, index: int, total_items: int, 
                      screen_width: int = 800, screen_height: int = 600) -> pygame.Rect:
        item_height = 50
        start_y = 200
        y = start_y + index * item_height
        x = screen_width // 2 - 150
        return pygame.Rect(x, y, 300, item_height)

    def draw(self, screen: pygame.Surface, renderer) -> None:
        if not self.visible:
            return
        
        items = self.get_current_items()
        screen_width = screen.get_width()
        screen_height = screen.get_height()
        
        if self.current_state == MenuState.GAME_OVER:
            panel_width = 400
            panel_height = 200
            panel_x = screen_width // 2 - panel_width // 2
            panel_y = 50
            
            panel_surface = pygame.Surface((panel_width, panel_height))
            panel_surface.fill((50, 50, 50))
            pygame.draw.rect(panel_surface, (100, 100, 100), panel_surface.get_rect(), 2, border_radius=10)
            
            title = self._get_title()
            title_surface = renderer.font_large.render(title, True, (255, 255, 255))
            title_rect = title_surface.get_rect(center=(panel_width // 2, 30))
            panel_surface.blit(title_surface, title_rect)
            
            for i, item in enumerate(items):
                self._draw_menu_item_on_panel(panel_surface, renderer, item, i, len(items), panel_width, panel_height, start_y=60)
            
            screen.blit(panel_surface, (panel_x, panel_y))
        else:
            overlay = pygame.Surface((screen_width, screen_height))
            overlay.set_alpha(200)
            overlay.fill((0, 0, 0))
            screen.blit(overlay, (0, 0))
            
            title = self._get_title()
            title_surface = renderer.font_large.render(title, True, (255, 255, 255))
            title_rect = title_surface.get_rect(center=(screen_width // 2, 100))
            screen.blit(title_surface, title_rect)
            
            for i, item in enumerate(items):
                self._draw_menu_item(screen, renderer, item, i, len(items), screen_width, screen_height)

    def _draw_menu_item(self, screen: pygame.Surface, renderer, item: MenuItem, 
                       index: int, total_items: int, screen_width: int, screen_height: int) -> None:
        rect = self._get_item_rect(index, total_items, screen_width, screen_height)
        
        if index == self.selected_index:
            color = (100, 150, 255)
        elif item.enabled:
            color = (80, 80, 80)
        else:
            color = (50, 50, 50)
        
        pygame.draw.rect(screen, color, rect, border_radius=5)
        pygame.draw.rect(screen, (200, 200, 200), rect, 2, border_radius=5)
        
        text_color = (255, 255, 255) if item.enabled else (150, 150, 150)
        text_surface = renderer.font_medium.render(item.text, True, text_color)
        text_rect = text_surface.get_rect(center=rect.center)
        screen.blit(text_surface, text_rect)

    def _draw_menu_item_on_panel(self, panel: pygame.Surface, renderer, item: MenuItem, 
                                 index: int, total_items: int, panel_width: int, panel_height: int, start_y: int = 60) -> None:
        item_height = 40
        item_width = 300
        y = start_y + index * item_height
        x = panel_width // 2 - item_width // 2
        rect = pygame.Rect(x, y, item_width, item_height)
        
        if index == self.selected_index:
            color = (100, 150, 255)
        elif item.enabled:
            color = (80, 80, 80)
        else:
            color = (50, 50, 50)
        
        pygame.draw.rect(panel, color, rect, border_radius=5)
        pygame.draw.rect(panel, (200, 200, 200), rect, 2, border_radius=5)
        
        text_color = (255, 255, 255) if item.enabled else (150, 150, 150)
        text_surface = renderer.font_medium.render(item.text, True, text_color)
        text_rect = text_surface.get_rect(center=rect.center)
        panel.blit(text_surface, text_rect)

    def _get_title(self) -> str:
        titles = {
            MenuState.MAIN: "Windows扫雷创意版",
            MenuState.DIFFICULTY: "选择难度",
            MenuState.MODE: "选择模式",
            MenuState.SETTINGS: "设置",
            MenuState.ACHIEVEMENTS: "成就",
            MenuState.PAUSE: "暂停",
            MenuState.GAME_OVER: "游戏结束"
        }
        return titles.get(self.current_state, "菜单")

    def set_difficulty_action(self, difficulty: str, action: Callable) -> None:
        if MenuState.DIFFICULTY in self.menu_items:
            for item in self.menu_items[MenuState.DIFFICULTY]:
                if item.text in ["简单", "中等", "困难", "自定义"]:
                    item.action = action

    def set_mode_action(self, mode: str, action: Callable) -> None:
        if MenuState.MODE in self.menu_items:
            for item in self.menu_items[MenuState.MODE]:
                if mode in item.text:
                    item.action = action

    def reset(self) -> None:
        self.current_state = MenuState.MAIN
        self.selected_index = 0
        self.visible = False
