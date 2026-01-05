import pygame
import sys

pygame.init()
screen = pygame.display.set_mode((800, 600))
pygame.display.set_caption("测试菜单渲染")

from ui.menu import Menu, MenuState
from ui.renderer import Renderer

renderer = Renderer()
menu = Menu()

print(f"Menu initialized: {menu}")
print(f"Menu visible: {menu.is_visible()}")
print(f"Menu state: {menu.current_state}")
print(f"Menu items: {menu.get_current_items()}")

menu.show(MenuState.MAIN)

print(f"After show() - Menu visible: {menu.is_visible()}")
print(f"After show() - Menu state: {menu.current_state}")
print(f"After show() - Menu items: {menu.get_current_items()}")

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
            else:
                menu.handle_key(event.key)
    
    renderer.clear_screen()
    
    if menu.is_visible():
        print(f"Drawing menu - visible: {menu.is_visible()}, items: {len(menu.get_current_items())}")
        menu.draw(renderer.screen, renderer)
    
    pygame.display.flip()
    renderer.clock.tick(60)

pygame.quit()
sys.exit()
