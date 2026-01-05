import pygame
import os
from typing import Dict, Optional, List
from enum import Enum


class SoundType(Enum):
    CLICK = "click"
    REVEAL = "reveal"
    FLAG = "flag"
    EXPLOSION = "explosion"
    VICTORY = "victory"
    GAME_OVER = "game_over"
    SPECIAL_ACTIVATE = "special_activate"
    TELEPORT = "teleport"
    SCAN = "scan"
    SHIELD = "shield"
    SHIELD_BREAK = "shield_break"
    TIME_FREEZE = "time_freeze"
    ACHIEVEMENT = "achievement"
    MENU_HOVER = "menu_hover"
    MENU_SELECT = "menu_select"
    CHAIN_REACTION = "chain_reaction"
    CHORD = "chord"
    ABILITY_USE = "ability_use"


class MusicType(Enum):
    MENU = "menu"
    GAME = "game"
    VICTORY = "victory"
    GAME_OVER = "game_over"


class SoundManager:
    def __init__(self):
        pygame.mixer.pre_init(frequency=44100, size=-16, channels=2, buffer=512)
        pygame.mixer.init()
        self.sounds: Dict[SoundType, pygame.mixer.Sound] = {}
        self.music: Dict[MusicType, str] = {}
        self.current_music: Optional[MusicType] = None
        self.volume = 0.7
        self.music_volume = 0.5
        self.sound_enabled = True
        self.music_enabled = True
        self._init_sounds()
        self._init_music()

    def _init_sounds(self) -> None:
        self.sounds = {
            SoundType.CLICK: self._create_click_sound(),
            SoundType.REVEAL: self._create_reveal_sound(),
            SoundType.FLAG: self._create_flag_sound(),
            SoundType.EXPLOSION: self._create_explosion_sound(),
            SoundType.VICTORY: self._create_victory_sound(),
            SoundType.GAME_OVER: self._create_game_over_sound(),
            SoundType.SPECIAL_ACTIVATE: self._create_special_sound(),
            SoundType.TELEPORT: self._create_teleport_sound(),
            SoundType.SCAN: self._create_scan_sound(),
            SoundType.SHIELD: self._create_shield_sound(),
            SoundType.SHIELD_BREAK: self._create_shield_break_sound(),
            SoundType.TIME_FREEZE: self._create_time_freeze_sound(),
            SoundType.ACHIEVEMENT: self._create_achievement_sound(),
            SoundType.MENU_HOVER: self._create_menu_hover_sound(),
            SoundType.MENU_SELECT: self._create_menu_select_sound(),
            SoundType.CHAIN_REACTION: self._create_chain_reaction_sound(),
            SoundType.CHORD: self._create_chord_sound(),
            SoundType.ABILITY_USE: self._create_ability_use_sound()
        }

    def _create_click_sound(self) -> pygame.mixer.Sound:
        return self._generate_tone(800, 0.05)

    def _create_reveal_sound(self) -> pygame.mixer.Sound:
        return self._generate_tone(600, 0.03)

    def _create_flag_sound(self) -> pygame.mixer.Sound:
        return self._generate_tone(1000, 0.05)

    def _create_explosion_sound(self) -> pygame.mixer.Sound:
        return self._generate_noise(0.3)

    def _create_victory_sound(self) -> pygame.mixer.Sound:
        return self._generate_melody([523, 659, 784, 1047], 0.15)

    def _create_game_over_sound(self) -> pygame.mixer.Sound:
        return self._generate_melody([400, 300, 200, 100], 0.2)

    def _create_special_sound(self) -> pygame.mixer.Sound:
        return self._generate_tone(1200, 0.1)

    def _create_teleport_sound(self) -> pygame.mixer.Sound:
        return self._generate_sweep(400, 1200, 0.15)

    def _create_scan_sound(self) -> pygame.mixer.Sound:
        return self._generate_sweep(800, 400, 0.1)

    def _create_shield_sound(self) -> pygame.mixer.Sound:
        return self._generate_tone(1500, 0.08)

    def _create_time_freeze_sound(self) -> pygame.mixer.Sound:
        return self._generate_sweep(200, 800, 0.2)

    def _create_achievement_sound(self) -> pygame.mixer.Sound:
        return self._generate_melody([659, 784, 988, 1318], 0.1)

    def _create_menu_hover_sound(self) -> pygame.mixer.Sound:
        return self._generate_tone(700, 0.02)

    def _create_menu_select_sound(self) -> pygame.mixer.Sound:
        return self._generate_tone(900, 0.05)

    def _create_chain_reaction_sound(self) -> pygame.mixer.Sound:
        return self._generate_melody([400, 500, 600, 700, 800], 0.05)

    def _create_shield_break_sound(self) -> pygame.mixer.Sound:
        return self._generate_melody([1500, 1200, 800], 0.1)

    def _create_chord_sound(self) -> pygame.mixer.Sound:
        return self._generate_melody([523, 659, 784], 0.05)

    def _create_ability_use_sound(self) -> pygame.mixer.Sound:
        return self._generate_sweep(600, 1200, 0.15)

    def _generate_tone(self, frequency: int, duration: float) -> pygame.mixer.Sound:
        sample_rate = 44100
        n_samples = int(sample_rate * duration)
        buffer = bytearray()
        
        for i in range(n_samples):
            t = i / sample_rate
            value = int(32767 * 0.3 * (1 - t / duration) * 
                       (0.5 * (1 + (2 * 3.14159 * frequency * t) % 2 - 1)))
            buffer.extend(value.to_bytes(2, 'little', signed=True))
        
        return pygame.mixer.Sound(buffer)

    def _generate_noise(self, duration: float) -> pygame.mixer.Sound:
        sample_rate = 44100
        n_samples = int(sample_rate * duration)
        buffer = bytearray()
        
        for i in range(n_samples):
            t = i / sample_rate
            value = int(32767 * 0.5 * (1 - t / duration) * 
                       (2 * (pygame.time.get_ticks() % 256) / 255 - 1))
            buffer.extend(value.to_bytes(2, 'little', signed=True))
        
        return pygame.mixer.Sound(buffer)

    def _generate_melody(self, frequencies: List[int], note_duration: float) -> pygame.mixer.Sound:
        sample_rate = 44100
        n_samples = int(sample_rate * note_duration * len(frequencies))
        buffer = bytearray()
        
        for note_idx, frequency in enumerate(frequencies):
            note_samples = int(sample_rate * note_duration)
            for i in range(note_samples):
                t = i / sample_rate
                value = int(32767 * 0.3 * (1 - t / note_duration) * 
                           (0.5 * (1 + (2 * 3.14159 * frequency * t) % 2 - 1)))
                buffer.extend(value.to_bytes(2, 'little', signed=True))
        
        return pygame.mixer.Sound(buffer)

    def _generate_sweep(self, start_freq: int, end_freq: int, duration: float) -> pygame.mixer.Sound:
        sample_rate = 44100
        n_samples = int(sample_rate * duration)
        buffer = bytearray()
        
        for i in range(n_samples):
            t = i / sample_rate
            frequency = start_freq + (end_freq - start_freq) * t
            value = int(32767 * 0.3 * (1 - t / duration) * 
                       (0.5 * (1 + (2 * 3.14159 * frequency * t) % 2 - 1)))
            buffer.extend(value.to_bytes(2, 'little', signed=True))
        
        return pygame.mixer.Sound(buffer)

    def _init_music(self) -> None:
        self.music = {
            MusicType.MENU: self._generate_background_music(120, 5),
            MusicType.GAME: self._generate_background_music(100, 10),
            MusicType.VICTORY: self._generate_victory_music(),
            MusicType.GAME_OVER: self._generate_game_over_music()
        }
        self.current_music_sound = None

    def _generate_background_music(self, base_freq: int, duration: int) -> pygame.mixer.Sound:
        sample_rate = 44100
        n_samples = sample_rate * duration
        buffer = bytearray()
        
        for i in range(n_samples):
            t = i / sample_rate
            freq = base_freq + 50 * (i % 1000) / 1000
            value = int(32767 * 0.1 * (0.5 * (1 + (2 * 3.14159 * freq * t) % 2 - 1)))
            buffer.extend(value.to_bytes(2, 'little', signed=True))
        
        sound = pygame.mixer.Sound(buffer)
        sound.set_volume(self.music_volume)
        return sound

    def _generate_victory_music(self) -> pygame.mixer.Sound:
        return self._generate_melody([523, 659, 784, 1047, 1318, 1047, 784, 659], 0.2)

    def _generate_game_over_music(self) -> pygame.mixer.Sound:
        return self._generate_melody([400, 350, 300, 250, 200, 150, 100], 0.3)

    def play_sound(self, sound_type: SoundType) -> None:
        if not self.sound_enabled:
            return
        
        if sound_type in self.sounds:
            sound = self.sounds[sound_type]
            sound.set_volume(self.volume)
            sound.play()

    def play_music(self, music_type: MusicType, loops: int = -1) -> None:
        if not self.music_enabled:
            return
        
        if music_type in self.music:
            if self.current_music_sound:
                self.current_music_sound.stop()
            
            self.current_music_sound = self.music[music_type]
            self.current_music_sound.play(loops=loops)
            self.current_music = music_type

    def stop_music(self) -> None:
        if self.current_music_sound:
            self.current_music_sound.stop()
            self.current_music_sound = None
        self.current_music = None

    def pause_music(self) -> None:
        if self.current_music_sound:
            self.current_music_sound.stop()

    def resume_music(self) -> None:
        if self.current_music and self.current_music:
            self.current_music_sound = self.music[self.current_music]
            self.current_music_sound.play(loops=-1)

    def set_volume(self, volume: float) -> None:
        self.volume = max(0.0, min(1.0, volume))

    def set_music_volume(self, volume: float) -> None:
        self.music_volume = max(0.0, min(1.0, volume))
        pygame.mixer.music.set_volume(self.music_volume)

    def get_volume(self) -> float:
        return self.volume

    def get_music_volume(self) -> float:
        return self.music_volume

    def toggle_sound(self) -> bool:
        self.sound_enabled = not self.sound_enabled
        return self.sound_enabled

    def toggle_music(self) -> bool:
        self.music_enabled = not self.music_enabled
        if not self.music_enabled:
            self.stop_music()
        elif self.current_music:
            self.play_music(self.current_music)
        return self.music_enabled

    def is_sound_enabled(self) -> bool:
        return self.sound_enabled

    def is_music_enabled(self) -> bool:
        return self.music_enabled

    def get_current_music(self) -> Optional[MusicType]:
        return self.current_music

    def stop_all_sounds(self) -> None:
        pygame.mixer.stop()
