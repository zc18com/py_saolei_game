import pygame
import sys

pygame.init()

try:
    from audio.sfx import SoundManager, SoundType, MusicType
    print("成功导入声音管理器")
    
    print("正在初始化声音管理器...")
    sound_manager = SoundManager()
    print("声音管理器初始化成功")
    
    print("正在播放点击音效...")
    sound_manager.play_sound(SoundType.CLICK)
    pygame.time.wait(500)
    
    print("正在播放菜单音乐...")
    sound_manager.play_music(MusicType.MENU)
    pygame.time.wait(2000)
    
    print("停止音乐...")
    sound_manager.stop_music()
    
    print("声音管理器测试完成！")
    
except Exception as e:
    print(f"错误: {e}")
    import traceback
    traceback.print_exc()

pygame.quit()
sys.exit()