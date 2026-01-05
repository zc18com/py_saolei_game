import pygame
import sys

print("初始化 pygame...")
pygame.init()

print("创建窗口...")
screen = pygame.display.set_mode((800, 600))
pygame.display.set_caption("测试窗口")

print("开始运行...")
running = True
clock = pygame.time.Clock()

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
    
    screen.fill((192, 192, 192))
    
    font = pygame.font.Font(None, 48)
    text = font.render("测试窗口", True, (0, 0, 0))
    text_rect = text.get_rect(center=(400, 300))
    screen.blit(text, text_rect)
    
    pygame.display.flip()
    clock.tick(60)

pygame.quit()
print("程序正常退出")
sys.exit(0)
