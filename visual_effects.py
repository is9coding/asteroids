import random

import pygame


class Particle(pygame.sprite.Sprite):
    def __init__(
        self,
        position: pygame.Vector2,
        velocity: pygame.Vector2,
        radius: float,
        lifetime: float,
        group: pygame.sprite.Group,
    ) -> None:
        super().__init__(group)
        self.position = pygame.Vector2(position)
        self.velocity = pygame.Vector2(velocity)
        self.radius = radius
        self.lifetime = lifetime
        self.max_lifetime = lifetime

    def update(self, dt: float) -> None:
        self.position += self.velocity * dt
        self.lifetime -= dt
        if self.lifetime <= 0:
            self.kill()

    def draw(self, screen: pygame.Surface) -> None:
        life_ratio = max(0.0, self.lifetime / self.max_lifetime)
        color = (
            255,
            int(70 + 150 * life_ratio),
            int(30 + 110 * life_ratio),
        )
        radius = max(1, round(self.radius * life_ratio))
        pygame.draw.circle(screen, color, self.position, radius)


class ImpactFlash(pygame.sprite.Sprite):
    def __init__(
        self,
        position: pygame.Vector2,
        max_radius: float,
        group: pygame.sprite.Group,
    ) -> None:
        super().__init__(group)
        self.position = pygame.Vector2(position)
        self.max_radius = max_radius
        self.lifetime = 0.18
        self.max_lifetime = self.lifetime

    def update(self, dt: float) -> None:
        self.lifetime -= dt
        if self.lifetime <= 0:
            self.kill()

    def draw(self, screen: pygame.Surface) -> None:
        life_ratio = max(0.0, self.lifetime / self.max_lifetime)
        progress = 1 - life_ratio
        radius = round(2 + self.max_radius * progress)
        color = (255, int(100 + 145 * life_ratio), int(30 + 150 * life_ratio))
        pygame.draw.circle(
            screen,
            color,
            self.position,
            radius,
            max(1, round(4 * life_ratio)),
        )


def spawn_asteroid_hit_effects(
    position: pygame.Vector2,
    asteroid_radius: float,
    group: pygame.sprite.Group,
) -> None:
    particle_count = max(8, min(24, round(asteroid_radius / 2)))
    for _ in range(particle_count):
        direction = pygame.Vector2(1, 0).rotate(random.uniform(0, 360))
        speed = random.uniform(50, 170)
        Particle(
            position,
            direction * speed,
            random.uniform(1.5, 3.5),
            random.uniform(0.25, 0.65),
            group,
        )

    ImpactFlash(position, max(14, asteroid_radius * 1.35), group)
