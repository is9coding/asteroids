import pygame
import random

from circleshape import CircleShape
from constants import *
from logger import log_event


class Asteroid(CircleShape):
    def __init__(self, x: float, y: float, radius: float) -> None:
        super().__init__(x, y, radius)
        vertex_count = random.randint(9, 12)
        self.local_vertices = [
            pygame.Vector2(
                0,
                -radius * random.uniform(0.78, 1.05),
            ).rotate(index * 360 / vertex_count + random.uniform(-9, 9))
            for index in range(vertex_count)
        ]
        self.rotation = random.uniform(0, 360)
        self.rotation_speed = random.choice((-1, 1)) * random.uniform(12, 40)
        self.fill_color, self.facet_color, self.outline_color, self.crater_color = (
            random.choice(
                (
                    ((53, 47, 44), (105, 79, 59), (218, 174, 127), (27, 26, 27)),
                    ((42, 49, 59), (75, 92, 111), (160, 194, 210), (22, 29, 37)),
                    ((58, 54, 44), (104, 89, 58), (222, 194, 137), (31, 31, 25)),
                )
            )
        )
        self.facets = [
            (
                pygame.Vector2(),
                self.local_vertices[index],
                self.local_vertices[(index + 1) % vertex_count],
            )
            for index in range(0, vertex_count, 3)
        ]
        crater_count = max(1, round(radius / ASTEROID_MIN_RADIUS))
        self.craters = [
            (
                pygame.Vector2(0, -radius * random.uniform(0.12, 0.42)).rotate(
                    random.uniform(0, 360)
                ),
                max(1, round(radius * random.uniform(0.08, 0.14))),
            )
            for _ in range(crater_count)
        ]

    def draw(self, screen):
        vertices = [
            self.position + vertex.rotate(self.rotation)
            for vertex in self.local_vertices
        ]
        pygame.draw.polygon(screen, self.fill_color, vertices)

        for facet in self.facets:
            points = [self.position + point.rotate(self.rotation) for point in facet]
            pygame.draw.polygon(screen, self.facet_color, points)

        for position, radius in self.craters:
            crater_position = self.position + position.rotate(self.rotation)
            pygame.draw.circle(
                screen,
                self.crater_color,
                crater_position,
                radius,
            )
            pygame.draw.circle(
                screen,
                self.outline_color,
                crater_position,
                radius,
                1,
            )

        pygame.draw.polygon(
            screen,
            self.outline_color,
            vertices,
            LINE_WIDTH,
        )

    def update(self, dt):
        self.position += self.velocity * dt
        self.rotation = (self.rotation + self.rotation_speed * dt) % 360

    def split(self):
        self.kill()
        if self.radius <= ASTEROID_MIN_RADIUS:
            return
        else:
            log_event("asteroid_split")
            rand_angle = random.uniform(20, 50)
            new_velocity1 = self.velocity.rotate(rand_angle)
            new_velocity2 = self.velocity.rotate(-rand_angle)
            new_radius = self.radius - ASTEROID_MIN_RADIUS
            new_asteroid1 = Asteroid(self.position.x, self.position.y, new_radius)
            new_asteroid1.velocity = new_velocity1
            new_asteroid2 = Asteroid(self.position.x, self.position.y, new_radius)
            new_asteroid2.velocity = new_velocity2
