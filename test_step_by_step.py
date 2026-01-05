import pygame
import sys
import traceback

print("=" * 50)
print("逐步调试主游戏")
print("=" * 50)

try:
    print("\n1. 导入模块...")
    from game.core import GameCore
    from ui.renderer import Renderer
    from ui.menu import Menu, MenuState
    from audio.sfx import SoundManager, SoundType, MusicType
    print("   ✓ 所有模块导入成功")
    
    print("\n2. 初始化 pygame...")
    pygame.init()
    print("   ✓ pygame 初始化成功")
    
    print("\n3. 创建 GameCore...")
    core = GameCore()
    print("   ✓ GameCore 创建成功")
    
    print("\n4. 创建 Renderer...")
    renderer = Renderer()
    print("   ✓ Renderer 创建成功")
    
    print("\n5. 创建 Menu...")
    menu = Menu()
    print("   ✓ Menu 创建成功")
    
    print("\n6. 创建 SoundManager...")
    sound_manager = SoundManager()
    print("   ✓ SoundManager 创建成功")
    
    print("\n7. 显示菜单...")
    menu.show(MenuState.MAIN)
    print(f"   ✓ 菜单显示状态: {menu.is_visible()}")
    print(f"   ✓ 菜单项: {[item.text for item in menu.get_current_items()]}")
    
    print("\n8. 播放音乐...")
    sound_manager.play_music(MusicType.MENU)
    print("   ✓ 音乐播放成功")
    
    print("\n" + "=" * 50)
    print("开始游戏循环")
    print("=" * 50)
    
    running = True
    frame_count = 0
    
    while running:
        frame_count += 1
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                print(f"\n检测到退出事件 (帧数: {frame_count})")
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    print(f"\n按下 ESC 键退出 (帧数: {frame_count})")
                    running = False
                elif menu.is_visible():
                    menu.handle_key(event.key)
        
        renderer.clear_screen()
        
        if menu.is_visible():
            menu.draw(renderer.screen, renderer)
        
        pygame.display.flip()
        renderer.clock.tick(60)
        
        if frame_count % 60 == 0:
            print(f"运行中... (帧数: {frame_count})")
    
    print("\n" + "=" * 50)
    print(f"游戏正常结束，共运行 {frame_count} 帧")
    print("=" * 50)
    
except Exception as e:
    print(f"\n{'=' * 50}")
    print(f"错误: {e}")
    print("=" * 50)
    traceback.print_exc()
    input("\n按 Enter 键退出...")
    
pygame.quit()
sys.exit()
