import pygame
from typing import List, Dict, Tuple, Optional
from enum import Enum


class AnimationType(Enum):
    REVEAL = "reveal"
    EXPLOSION = "explosion"
    CHAIN_REACTION = "chain_reaction"
    CELEBRATION = "celebration"
    FLASH = "flash"
    SHAKE = "shake"
    PARTICLE_BURST = "particle_burst"


class Animation:
    def __init__(self, animation_type: AnimationType, duration: float, 
                 position: Optional[Tuple[int, int]] = None):
        self.type = animation_type
        self.duration = duration
        self.elapsed = 0.0
        self.position = position
        self.finished = False
        self.data = {}

    def update(self, dt: float) -> None:
        self.elapsed += dt
        if self.elapsed >= self.duration:
            self.elapsed = self.duration
            self.finished = True

    def get_progress(self) -> float:
        return min(1.0, self.elapsed / self.duration)

    def is_finished(self) -> bool:
        return self.finished


class AnimationSystem:
    def __init__(self):
        self.animations: List[Animation] = []
        self.particles: List[Dict] = []
        self.screen_shake = 0.0
        self.flash_alpha = 0.0
        self.flash_color = (255, 255, 255)

    def add_animation(self, animation_type: AnimationType, duration: float, 
                     position: Optional[Tuple[int, int]] = None, 
                     data: Optional[Dict] = None) -> Animation:
        animation = Animation(animation_type, duration, position)
        if data:
            animation.data = data
        self.animations.append(animation)
        return animation

    def add_reveal_animation(self, x: int, y: int, cell_size: int) -> Animation:
        position = (x * cell_size + cell_size // 2, y * cell_size + cell_size // 2)
        return self.add_animation(AnimationType.REVEAL, 0.3, position)

    def add_explosion_animation(self, x: int, y: int, cell_size: int) -> Animation:
        position = (x * cell_size + cell_size // 2, y * cell_size + cell_size // 2)
        self.screen_shake = 0.5
        self.flash_alpha = 0.8
        self.flash_color = (255, 100, 100)
        animation = self.add_animation(AnimationType.EXPLOSION, 0.5, position)
        self._create_explosion_particles(position)
        return animation

    def add_chain_reaction_animation(self, positions: List[Tuple[int, int]], 
                                     cell_size: int) -> Animation:
        animation = self.add_animation(AnimationType.CHAIN_REACTION, 1.0)
        animation.data["positions"] = positions
        animation.data["cell_size"] = cell_size
        animation.data["current_index"] = 0
        return animation

    def add_celebration_animation(self, screen_width: int, screen_height: int) -> Animation:
        animation = self.add_animation(AnimationType.CELEBRATION, 3.0)
        animation.data["screen_width"] = screen_width
        animation.data["screen_height"] = screen_height
        self._create_celebration_particles(screen_width, screen_height)
        return animation

    def add_flash_animation(self, color: Tuple[int, int, int] = (255, 255, 255), 
                           duration: float = 0.2) -> Animation:
        self.flash_alpha = 1.0
        self.flash_color = color
        return self.add_animation(AnimationType.FLASH, duration)

    def add_shake_animation(self, intensity: float = 0.3, duration: float = 0.3) -> Animation:
        self.screen_shake = intensity
        return self.add_animation(AnimationType.SHAKE, duration)

    def _create_explosion_particles(self, position: Tuple[int, int]) -> None:
        for _ in range(30):
            angle = (pygame.time.get_ticks() % 360) * 3.14159 / 180
            speed = 2 + (pygame.time.get_ticks() % 5)
            self.particles.append({
                "x": position[0],
                "y": position[1],
                "vx": pygame.math.Vector2(1, 0).rotate(angle).x * speed,
                "vy": pygame.math.Vector2(1, 0).rotate(angle).y * speed,
                "life": 1.0,
                "color": (255, 100 + (pygame.time.get_ticks() % 100), 50),
                "size": 3 + (pygame.time.get_ticks() % 3)
            })

    def _create_celebration_particles(self, screen_width: int, screen_height: int) -> None:
        colors = [(255, 100, 100), (100, 255, 100), (100, 100, 255), 
                 (255, 255, 100), (255, 100, 255), (100, 255, 255)]
        
        for _ in range(100):
            self.particles.append({
                "x": pygame.time.get_ticks() % screen_width,
                "y": screen_height + 20,
                "vx": (pygame.time.get_ticks() % 5 - 2) * 0.5,
                "vy": -5 - (pygame.time.get_ticks() % 5),
                "life": 1.0,
                "color": colors[pygame.time.get_ticks() % len(colors)],
                "size": 3 + (pygame.time.get_ticks() % 3)
            })

    def update(self, dt: float) -> None:
        for animation in self.animations[:]:
            animation.update(dt)
            
            if animation.type == AnimationType.CHAIN_REACTION:
                self._update_chain_reaction(animation, dt)
            
            if animation.is_finished():
                self.animations.remove(animation)
        
        self._update_particles(dt)
        self._update_effects(dt)

    def _update_chain_reaction(self, animation: Animation, dt: float) -> None:
        positions = animation.data.get("positions", [])
        cell_size = animation.data.get("cell_size", 30)
        current_index = animation.data.get("current_index", 0)
        
        interval = animation.duration / len(positions) if positions else 0.1
        
        if current_index < len(positions):
            if animation.elapsed >= current_index * interval:
                x, y = positions[current_index]
                self._create_reveal_particles(
                    x * cell_size + cell_size // 2,
                    y * cell_size + cell_size // 2
                )
                animation.data["current_index"] = current_index + 1

    def _update_particles(self, dt: float) -> None:
        for particle in self.particles[:]:
            particle["x"] += particle["vx"]
            particle["y"] += particle["vy"]
            particle["vy"] += 0.1
            particle["life"] -= dt * 1.5
            
            if particle["life"] <= 0:
                self.particles.remove(particle)

    def _update_effects(self, dt: float) -> None:
        if self.screen_shake > 0:
            self.screen_shake -= dt * 2
            if self.screen_shake < 0:
                self.screen_shake = 0
        
        if self.flash_alpha > 0:
            self.flash_alpha -= dt * 3
            if self.flash_alpha < 0:
                self.flash_alpha = 0

    def draw(self, screen: pygame.Surface) -> None:
        self._draw_particles(screen)
        self._draw_flash(screen)

    def _draw_particles(self, screen: pygame.Surface) -> None:
        for particle in self.particles:
            alpha = int(particle["life"] * 255)
            if alpha > 0:
                color = (*particle["color"], alpha)
                size = int(particle["size"] * particle["life"])
                if size > 0:
                    surface = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
                    pygame.draw.circle(surface, color, (size, size), size)
                    screen.blit(surface, (particle["x"] - size, particle["y"] - size))

    def _draw_flash(self, screen: pygame.Surface) -> None:
        if self.flash_alpha > 0:
            alpha = int(self.flash_alpha * 255)
            flash_surface = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
            flash_surface.fill((*self.flash_color, alpha))
            screen.blit(flash_surface, (0, 0))

    def get_screen_offset(self) -> Tuple[int, int]:
        if self.screen_shake > 0:
            offset_x = int((pygame.time.get_ticks() % 20 - 10) * self.screen_shake)
            offset_y = int((pygame.time.get_ticks() % 20 - 10) * self.screen_shake)
            return (offset_x, offset_y)
        return (0, 0)

    def clear(self) -> None:
        self.animations.clear()
        self.particles.clear()
        self.screen_shake = 0.0
        self.flash_alpha = 0.0

    def has_active_animations(self) -> bool:
        return len(self.animations) > 0 or len(self.particles) > 0

    def get_active_animations_count(self) -> int:
        return len(self.animations) + len(self.particles)

    def _create_reveal_particles(self, x: int, y: int) -> None:
        for _ in range(5):
            angle = (pygame.time.get_ticks() % 360) * 3.14159 / 180
            speed = 1 + (pygame.time.get_ticks() % 3)
            self.particles.append({
                "x": x,
                "y": y,
                "vx": pygame.math.Vector2(1, 0).rotate(angle).x * speed,
                "vy": pygame.math.Vector2(1, 0).rotate(angle).y * speed,
                "life": 0.5,
                "color": (200, 200, 200),
                "size": 2
            })
