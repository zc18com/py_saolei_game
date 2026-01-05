import pygame
import sys

pygame.init()
screen = pygame.display.set_mode((800, 600))
pygame.display.set_caption("测试中文字体")

chinese_fonts = [
    "C:/Windows/Fonts/msyh.ttc",
    "C:/Windows/Fonts/simhei.ttf",
    "C:/Windows/Fonts/simsun.ttc",
    "msyh",
    "simhei",
    "simsun"
]

font_large = None
font_medium = None
font_small = None

for font_path in chinese_fonts:
    try:
        font_large = pygame.font.Font(font_path, 48)
        font_medium = pygame.font.Font(font_path, 36)
        font_small = pygame.font.Font(font_path, 24)
        print(f"成功加载字体: {font_path}")
        break
    except Exception as e:
        print(f"无法加载字体 {font_path}: {e}")
        continue

if font_large is None:
    font_large = pygame.font.SysFont("microsoftyahei", 48)
    font_medium = pygame.font.SysFont("microsoftyahei", 36)
    font_small = pygame.font.SysFont("microsoftyahei", 24)
    print("使用系统字体: microsoftyahei")

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
    
    screen.fill((192, 192, 192))
    
    title = font_large.render("Windows扫雷创意版", True, (0, 0, 0))
    title_rect = title.get_rect(center=(400, 100))
    screen.blit(title, title_rect)
    
    items = ["开始游戏", "游戏模式", "设置", "成就", "退出游戏"]
    for i, item in enumerate(items):
        text = font_medium.render(item, True, (0, 0, 0))
        text_rect = text.get_rect(center=(400, 200 + i * 50))
        screen.blit(text, text_rect)
    
    pygame.display.flip()
    pygame.time.Clock().tick(60)

pygame.quit()
sys.exit()
