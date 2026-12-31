import math

import pygame

from circleshape import CircleShape
from constants import *
from shot import Shot


class Player(CircleShape):
    def __init__(self, x, y):
        super().__init__(x, y, PLAYER_RADIUS)
        self.rotation = 0
        self.shoot_timer = 0
        self.thrusting = False
        self.thrust_phase = 0.0

    def triangle(self) -> list[pygame.Vector2]:
        forward = pygame.Vector2(0, 1).rotate(self.rotation)
        right = pygame.Vector2(0, 1).rotate(self.rotation + 90) * self.radius / 1.5
        a = self.position + forward * self.radius
        b = self.position - forward * self.radius - right
        c = self.position - forward * self.radius + right
        return [a, b, c]

    def draw(self, screen):
        forward = pygame.Vector2(0, 1).rotate(self.rotation)
        right = pygame.Vector2(0, 1).rotate(self.rotation + 90)
        radius = self.radius

        if self.thrusting:
            rear = self.position - forward * radius * 0.8
            flame_length = radius * (1.2 + 0.35 * math.sin(self.thrust_phase))
            flame_tip = rear - forward * flame_length
            side = right * radius * 0.4
            pygame.draw.polygon(
                screen,
                "orangered",
                (rear - side, rear + side, flame_tip),
            )
            inner_tip = rear - forward * flame_length * 0.65
            pygame.draw.polygon(
                screen,
                "yellow",
                (rear - side * 0.5, rear + side * 0.5, inner_tip),
            )

        ship_points = [
            self.position + forward * radius,
            self.position + forward * radius * 0.18 + right * radius * 0.38,
            self.position - forward * radius * 0.12 + right * radius * 1.05,
            self.position - forward * radius * 0.42 + right * radius * 0.72,
            self.position - forward * radius * 0.68 + right * radius * 0.36,
            self.position - forward * radius * 0.68 - right * radius * 0.36,
            self.position - forward * radius * 0.42 - right * radius * 0.72,
            self.position - forward * radius * 0.12 - right * radius * 1.05,
            self.position + forward * radius * 0.18 - right * radius * 0.38,
        ]
        pygame.draw.polygon(screen, (14, 29, 43), ship_points)
        pygame.draw.polygon(screen, (105, 225, 255), ship_points, LINE_WIDTH)

        for start_index, end_index in ((1, 2), (7, 6)):
            pygame.draw.line(
                screen,
                (55, 133, 159),
                ship_points[start_index],
                ship_points[end_index],
                1,
            )

        nozzle_center = self.position - forward * radius * 0.62
        nozzle_half_width = right * radius * 0.2
        nozzle_depth = forward * radius * 0.16
        nozzle_points = (
            nozzle_center - nozzle_half_width,
            nozzle_center + nozzle_half_width,
            nozzle_center - nozzle_depth + nozzle_half_width * 0.7,
            nozzle_center - nozzle_depth - nozzle_half_width * 0.7,
        )
        pygame.draw.polygon(screen, (81, 119, 139), nozzle_points)
        pygame.draw.polygon(screen, (120, 190, 207), nozzle_points, 1)

        cockpit_center = self.position + forward * radius * 0.28
        cockpit_points = (
            cockpit_center + forward * radius * 0.25,
            cockpit_center + right * radius * 0.16,
            cockpit_center - forward * radius * 0.2,
            cockpit_center - right * radius * 0.16,
        )
        pygame.draw.polygon(screen, (72, 198, 230), cockpit_points)
        pygame.draw.polygon(screen, (193, 246, 255), cockpit_points, 1)

    def rotate(self, dt):
        self.rotation += PLAYER_TURN_SPEED * dt

    def update(self, dt):
        keys = pygame.key.get_pressed()
        self.thrusting = keys[pygame.K_w]
        if self.thrusting:
            self.thrust_phase += dt * 30

        if keys[pygame.K_a]:
            self.rotate(-dt)
        if keys[pygame.K_d]:
            self.rotate(dt)
        if keys[pygame.K_w]:
            self.move(dt)
        if keys[pygame.K_s]:
            self.move(-dt)
        if keys[pygame.K_SPACE]:
            self.shoot()
        self.shoot_timer -= dt

    def move(self, dt):
        unit_vector = pygame.Vector2(0, 1)
        rotated_vector = unit_vector.rotate(self.rotation)
        rotated_with_speed_vector = rotated_vector * PLAYER_SPEED * dt
        self.position += rotated_with_speed_vector

    def shoot(self):
        if self.shoot_timer > 0:
            return
        else:
            self.shoot_timer = PLAYER_SHOOT_COOLDOWN_TIMER
            shot = Shot(self.position.x, self.position.y)
            unit_vector = pygame.Vector2(0, 1)
            direction = unit_vector.rotate(self.rotation)
            shot.velocity = direction * PLAYER_SHOOT_SPEED
