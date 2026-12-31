import random

import pygame

from constants import *
from logger import log_state, log_event
from player import Player
from asteroid import Asteroid
from asteroidfield import AsteroidField
from shot import Shot
from visual_effects import spawn_asteroid_hit_effects


def get_asteroid_score(radius):
    if radius <= ASTEROID_MIN_RADIUS:
        return 4
    if radius <= ASTEROID_MIN_RADIUS * 2:
        return 2
    return 1


def reset_game():
    updatable = pygame.sprite.Group()
    drawable = pygame.sprite.Group()
    asteroids = pygame.sprite.Group()
    shots = pygame.sprite.Group()

    Player.containers = (updatable, drawable)
    Asteroid.containers = (asteroids, updatable, drawable)
    AsteroidField.containers = updatable
    Shot.containers = (shots, updatable, drawable)

    player = Player(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2)
    asteroidfield = AsteroidField()
    return updatable, drawable, asteroids, shots, player, asteroidfield, 0


def draw_score(screen, score):
    font = pygame.font.Font(None, 36)
    text = font.render(f"Score: {score}", True, "white")
    screen.blit(text, (20, 20))


def draw_game_over(screen, score, elapsed):
    fade = min(1.0, elapsed / 0.8)
    overlay = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, round(180 * fade)))
    screen.blit(overlay, (0, 0))

    font = pygame.font.Font(None, 64)
    small_font = pygame.font.Font(None, 36)
    title = font.render("GAME OVER", True, "white")
    final_score = small_font.render(f"Final Score: {score}", True, "white")
    prompt = small_font.render("Press R to restart or ESC to quit", True, "white")
    title.set_alpha(round(255 * fade))
    final_score.set_alpha(round(255 * fade))
    prompt.set_alpha(round(255 * fade))
    title_rect = title.get_rect(center=(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 - 40))
    score_rect = final_score.get_rect(center=(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 + 20))
    prompt_rect = prompt.get_rect(center=(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 + 60))
    screen.blit(title, title_rect)
    screen.blit(final_score, score_rect)
    screen.blit(prompt, prompt_rect)


def main():
    print(f"Starting Asteroids with pygame version: {pygame.version.ver}")
    print(f"Screen width: {SCREEN_WIDTH}")
    print(f"Screen height: {SCREEN_HEIGHT}")

    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Asteroids")

    world_surface = pygame.Surface(screen.get_size())
    clock = pygame.time.Clock()
    dt: float = 0.0
    updatable, drawable, asteroids, shots, player, asteroidfield, score = reset_game()
    effects = pygame.sprite.Group()
    game_over = False
    game_over_elapsed = 0.0
    shake_timer = 0.0
    shake_strength = 0

    while True:
        log_state()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return
                if game_over and event.key == pygame.K_r:
                    updatable, drawable, asteroids, shots, player, asteroidfield, score = reset_game()
                    effects.empty()
                    game_over = False
                    game_over_elapsed = 0.0
                    shake_timer = 0.0
                    dt = 0.0

        if not game_over:
            updatable.update(dt)
            for item in asteroids:
                if item.collides_with(player):
                    log_event("player_hit")
                    spawn_asteroid_hit_effects(player.position, player.radius, effects)
                    player.thrusting = False
                    game_over = True
                    game_over_elapsed = 0.0
                    shake_timer = 0.3
                    shake_strength = 10
                    break
            for asteroid in asteroids:
                for shot in shots:
                    if shot.collides_with(asteroid):
                        log_event("asteroid_shot")
                        spawn_asteroid_hit_effects(
                            asteroid.position, asteroid.radius, effects
                        )
                        if asteroid.radius >= ASTEROID_MAX_RADIUS:
                            shake_timer = max(shake_timer, 0.18)
                            shake_strength = max(shake_strength, 5)
                        shot.kill()
                        asteroid.split()
                        score += get_asteroid_score(asteroid.radius)

        effects.update(dt)
        if game_over:
            game_over_elapsed += dt
        shake_timer = max(0.0, shake_timer - dt)

        world_surface.fill("black")
        for item in drawable:
            item.draw(world_surface)
        for effect in effects:
            effect.draw(world_surface)

        screen.fill("black")
        if shake_timer > 0:
            strength = round(shake_strength * min(1.0, shake_timer / 0.3))
            shake_offset = (
                random.randint(-strength, strength),
                random.randint(-strength, strength),
            )
        else:
            shake_offset = (0, 0)
        screen.blit(world_surface, shake_offset)
        draw_score(screen, score)
        if game_over:
            draw_game_over(screen, score, game_over_elapsed)
        pygame.display.flip()
        dt = clock.tick(60) / 1000


if __name__ == "__main__":
    main()
