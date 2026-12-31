import unittest

import pygame

from asteroid import Asteroid
from player import Player


class AsteroidVisualTests(unittest.TestCase):
    def test_asteroid_shape_stays_fixed_while_rotating(self):
        asteroid = Asteroid(100, 100, 20)
        original_vertices = [vertex.copy() for vertex in asteroid.local_vertices]
        original_rotation = asteroid.rotation

        asteroid.update(0.5)

        self.assertEqual(asteroid.local_vertices, original_vertices)
        self.assertNotEqual(asteroid.rotation, original_rotation)

    def test_asteroid_and_ship_draw_without_assets(self):
        surface = pygame.Surface((200, 200))
        asteroid = Asteroid(100, 100, 30)
        player = Player(100, 100)
        player.thrusting = True

        asteroid.draw(surface)
        player.draw(surface)

        self.assertNotEqual(surface.get_at((100, 100)), pygame.Color("black"))


if __name__ == "__main__":
    unittest.main()
