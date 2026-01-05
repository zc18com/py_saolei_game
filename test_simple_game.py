import pygame
import sys
from game.core import GameCore
from ui.renderer import Renderer
from ui.menu import Menu, MenuState
from audio.sfx import SoundManager, SoundType, MusicType

class SimpleGame:
    def __init__(self):
        print("Initializing game...")
        self.core = GameCore()
        print("GameCore initialized")
        
        self.renderer = Renderer()
        print("Renderer initialized")
        
        self.menu = Menu()
        print("Menu initialized")
        
        self.sound_manager = SoundManager()
        print("SoundManager initialized")
        
        self.running = True
        self.in_menu = True
        self.mouse_pos = (0, 0)
        
        print(f"Menu visible before show: {self.menu.is_visible()}")
        self.menu.show(MenuState.MAIN)
        print(f"Menu visible after show: {self.menu.is_visible()}")
        print(f"Menu state: {self.menu.current_state}")
        print(f"Menu items count: {len(self.menu.get_current_items())}")
        
        self.sound_manager.play_music(MusicType.MENU)
        print("Music started")

    def handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            elif event.type == pygame.MOUSEMOTION:
                self.mouse_pos = event.pos
            
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False
                elif self.menu.is_visible():
                    self.menu.handle_key(event.key)

    def update(self, dt: float) -> None:
        pass

    def render(self) -> None:
        self.renderer.clear_screen()
        
        if self.menu.is_visible():
            print(f"Rendering menu - visible: {self.menu.is_visible()}, items: {len(self.menu.get_current_items())}")
            self.menu.draw(self.renderer.screen, self.renderer)
        
        self.renderer.flip()

    def run(self) -> None:
        print("Starting game loop...")
        while self.running:
            dt = self.renderer.clock.tick(60) / 1000.0
            
            self.handle_events()
            self.update(dt)
            self.render()
        
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = SimpleGame()
    game.run()
