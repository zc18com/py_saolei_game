import pygame
import sys

pygame.init()

from game.core import GameCore
from ui.renderer import Renderer
from ui.menu import Menu, MenuState

class MinimalGame:
    def __init__(self):
        self.core = GameCore()
        self.renderer = Renderer()
        self.menu = Menu()
        self.running = True
        self.in_menu = True
        self.mouse_pos = (0, 0)
        
        self.menu.show(MenuState.MAIN)
        print(f"菜单可见: {self.menu.is_visible()}")
        print(f"菜单项: {[item.text for item in self.menu.get_current_items()]}")

    def handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                print("检测到退出事件")
                self.running = False
            elif event.type == pygame.MOUSEMOTION:
                self.mouse_pos = event.pos
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    print("按下 ESC 键")
                    self.running = False
                elif self.menu.is_visible():
                    self.menu.handle_key(event.key)

    def update(self, dt: float) -> None:
        pass

    def render(self) -> None:
        self.renderer.clear_screen()
        
        if self.menu.is_visible():
            self.menu.draw(self.renderer.screen, self.renderer)
        
        self.renderer.flip()

    def run(self) -> None:
        print("开始游戏循环...")
        frame_count = 0
        while self.running:
            frame_count += 1
            dt = self.renderer.clock.tick(60) / 1000.0
            
            self.handle_events()
            self.update(dt)
            self.render()
            
            if frame_count % 60 == 0:
                print(f"运行中... (帧数: {frame_count})")
        
        print(f"游戏结束，共运行 {frame_count} 帧")

if __name__ == "__main__":
    game = MinimalGame()
    game.run()
    pygame.quit()
    sys.exit()
