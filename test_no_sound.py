import pygame
import sys

print("Starting game...")

from game.core import GameCore
from ui.renderer import Renderer
from ui.menu import Menu, MenuState

print("\nInitializing components...")

core = GameCore()
print("GameCore initialized")

renderer = Renderer()
print("Renderer initialized")

menu = Menu()
print("Menu initialized")

print(f"\nMenu visible: {menu.is_visible()}")
menu.show(MenuState.MAIN)
print(f"Menu visible after show: {menu.is_visible()}")
print(f"Menu items: {[item.text for item in menu.get_current_items()]}")

print("\nStarting game loop...")

running = True
try:
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif menu.is_visible():
                    menu.handle_key(event.key)
        
        renderer.clear_screen()
        
        if menu.is_visible():
            menu.draw(renderer.screen, renderer)
        
        pygame.display.flip()
        renderer.clock.tick(60)
    
    print("Game loop ended normally")
    
except Exception as e:
    print(f"\nERROR in game loop: {e}")
    import traceback
    traceback.print_exc()
    input("Press Enter to exit...")

pygame.quit()
sys.exit()
