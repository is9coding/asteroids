import random

import pygame

from constants import *
from logger import log_state, log_event
from player import Player
from asteroid import Asteroid
from asteroidfield import AsteroidField
from shot import Shot
from leaderboard import (
    MAX_NAME_LENGTH,
    ScoreEntry,
    append_name_character,
    load_leaderboard,
    record_score,
)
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


def draw_name_entry(screen, score, elapsed, name, error):
    fade = min(1.0, elapsed / 0.8)
    overlay = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, round(180 * fade)))
    screen.blit(overlay, (0, 0))

    font = pygame.font.Font(None, 64)
    small_font = pygame.font.Font(None, 36)
    title = font.render("GAME OVER", True, "white")
    final_score = small_font.render(f"Final Score: {score}", True, "white")
    name_prompt = small_font.render(
        f"Name (max {MAX_NAME_LENGTH} characters): {name.rstrip()}_", True, "white"
    )
    instructions = pygame.font.Font(None, 28).render(
        "Type your name and press Enter to see the leaderboard", True, "white"
    )
    title.set_alpha(round(255 * fade))
    final_score.set_alpha(round(255 * fade))
    name_prompt.set_alpha(round(255 * fade))
    instructions.set_alpha(round(255 * fade))
    title_rect = title.get_rect(center=(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 - 80))
    score_rect = final_score.get_rect(center=(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 - 20))
    name_rect = name_prompt.get_rect(center=(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 + 40))
    instructions_rect = instructions.get_rect(
        center=(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 + 90)
    )
    screen.blit(title, title_rect)
    screen.blit(final_score, score_rect)
    screen.blit(name_prompt, name_rect)
    screen.blit(instructions, instructions_rect)
    if error:
        error_text = pygame.font.Font(None, 28).render(error, True, "tomato")
        error_rect = error_text.get_rect(
            center=(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 + 130)
        )
        screen.blit(error_text, error_rect)


def draw_leaderboard(screen, score, entries, made_leaderboard, elapsed):
    fade = min(1.0, elapsed / 0.8)
    overlay = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, round(180 * fade)))
    screen.blit(overlay, (0, 0))

    title = pygame.font.Font(None, 64).render("LEADERBOARD", True, "white")
    summary = pygame.font.Font(None, 32).render(
        f"Final Score: {score} - "
        f"{'You made the top 5!' if made_leaderboard else 'Not in the top 5 this time.'}",
        True,
        "white",
    )
    title.set_alpha(round(255 * fade))
    summary.set_alpha(round(255 * fade))
    screen.blit(title, title.get_rect(center=(SCREEN_WIDTH / 2, 190)))
    screen.blit(summary, summary.get_rect(center=(SCREEN_WIDTH / 2, 250)))

    entry_font = pygame.font.Font(None, 36)
    for rank, entry in enumerate(entries, start=1):
        text = entry_font.render(
            f"{rank}. {entry['name']:<12} {entry['score']}", True, "white"
        )
        text.set_alpha(round(255 * fade))
        screen.blit(text, text.get_rect(center=(SCREEN_WIDTH / 2, 320 + rank * 42)))

    prompt = pygame.font.Font(None, 30).render(
        "Press R to restart or ESC to quit", True, "white"
    )
    prompt.set_alpha(round(255 * fade))
    screen.blit(prompt, prompt.get_rect(center=(SCREEN_WIDTH / 2, 640)))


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
    leaderboard: list[ScoreEntry] = load_leaderboard()
    game_state = "playing"
    player_name = ""
    leaderboard_error = ""
    score_ranked = False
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
                if game_state == "name_entry":
                    if event.key == pygame.K_BACKSPACE:
                        player_name = player_name[:-1]
                        leaderboard_error = ""
                    elif event.key == pygame.K_RETURN:
                        if player_name.strip():
                            try:
                                leaderboard, score_ranked = record_score(
                                    player_name, score
                                )
                            except (OSError, ValueError) as error:
                                leaderboard_error = f"Could not save score: {error}"
                            else:
                                game_state = "leaderboard"
                                leaderboard_error = ""
                        else:
                            leaderboard_error = "Enter a name before submitting."
                    else:
                        updated_name = append_name_character(
                            player_name, getattr(event, "unicode", "")
                        )
                        if updated_name != player_name:
                            player_name = updated_name
                            leaderboard_error = ""
                elif game_state == "leaderboard" and event.key == pygame.K_r:
                    updatable, drawable, asteroids, shots, player, asteroidfield, score = reset_game()
                    effects.empty()
                    game_state = "playing"
                    player_name = ""
                    leaderboard_error = ""
                    score_ranked = False
                    game_over_elapsed = 0.0
                    shake_timer = 0.0
                    dt = 0.0

        if game_state == "playing":
            updatable.update(dt)
            for item in asteroids:
                if item.collides_with(player):
                    log_event("player_hit")
                    spawn_asteroid_hit_effects(player.position, player.radius, effects)
                    player.thrusting = False
                    game_state = "name_entry"
                    game_over_elapsed = 0.0
                    shake_timer = 0.3
                    shake_strength = 10
                    break
            if game_state == "playing":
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
        if game_state != "playing":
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
        if game_state == "playing":
            draw_score(screen, score)
        elif game_state == "name_entry":
            draw_name_entry(
                screen, score, game_over_elapsed, player_name, leaderboard_error
            )
        else:
            draw_leaderboard(
                screen, score, leaderboard, score_ranked, game_over_elapsed
            )
        pygame.display.flip()
        dt = clock.tick(60) / 1000


if __name__ == "__main__":
    main()
