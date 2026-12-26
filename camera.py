"""Câmera: converte entre coordenadas do mundo e da tela."""

import pygame
from pygame import Vector2

import config as cfg


class Camera:
    def __init__(self):
        self.pos = Vector2(0, 0)  # canto superior esquerdo, no mundo

    def update(self, dt, keys):
        direction = Vector2(
            keys[pygame.K_RIGHT] - keys[pygame.K_LEFT],
            keys[pygame.K_DOWN] - keys[pygame.K_UP],
        )
        if direction.length() > 0:
            self.pos += direction.normalize() * cfg.CAMERA_SPEED * dt
        self._clamp()

    def center_on(self, point):
        self.pos = Vector2(point) - (cfg.SCREEN_W / 2, cfg.SCREEN_H / 2)
        self._clamp()

    def _clamp(self):
        self.pos.x = min(max(self.pos.x, 0), max(0, cfg.WORLD_W - cfg.SCREEN_W))
        self.pos.y = min(max(self.pos.y, 0), max(0, cfg.WORLD_H - cfg.SCREEN_H))

    def to_world(self, screen_point):
        return Vector2(screen_point) + self.pos

    def to_screen(self, world_point):
        return Vector2(world_point) - self.pos
