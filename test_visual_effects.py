import unittest

import pygame

from visual_effects import ImpactFlash, Particle, spawn_asteroid_hit_effects


class VisualEffectsTests(unittest.TestCase):
    def test_asteroid_hit_spawns_particles_and_flash_that_expire(self):
        effects = pygame.sprite.Group()
        spawn_asteroid_hit_effects(pygame.Vector2(100, 100), 20, effects)

        self.assertGreaterEqual(len(effects), 9)
        self.assertTrue(any(isinstance(effect, Particle) for effect in effects))
        self.assertTrue(any(isinstance(effect, ImpactFlash) for effect in effects))

        effects.update(1.0)
        self.assertEqual(len(effects), 0)


if __name__ == "__main__":
    unittest.main()
