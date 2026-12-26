"""Palco das telas de lore e tutorial: cidade ao fundo e atores animados."""

import math
import random
from functools import lru_cache

import pygame
from pygame import Rect, Vector2

import config as cfg
import pixel_font as font
import scenery
import sprites

W, H = cfg.VIEW_W, cfg.VIEW_H
STREET = 206  # altura do chão onde os atores pisam na rua
SKY = ((24, 18, 52), (42, 28, 76), (72, 40, 98), (118, 56, 108))


def along(t, keys):
    """Ator que passa por `keys`, uma lista de (tempo, (x, y)).

    Devolve a posição, a direção e se está andando.
    """
    if t <= keys[0][0]:
        return Vector2(keys[0][1]), _facing(keys), False
    for (t0, a), (t1, b) in zip(keys, keys[1:]):
        if t < t1:
            a, b = Vector2(a), Vector2(b)
            return (a.lerp(b, (t - t0) / (t1 - t0)), _direction(b - a, "down"),
                    a != b)
    return Vector2(keys[-1][1]), _facing(keys[::-1], -1), False


def _facing(keys, sign=1):
    for (_, a), (_, b) in zip(keys, keys[1:]):
        if a != b:
            return _direction((Vector2(b) - Vector2(a)) * sign, "down")
    return "down"


def _direction(offset, default):
    if offset.length() == 0:
        return default
    if abs(offset.x) >= abs(offset.y):
        return "right" if offset.x > 0 else "left"
    return "down" if offset.y > 0 else "up"


def actor(canvas, look, pos, facing="down", walking=False, time=0.0,
          pose="idle", color=None, selected=False, scale=1):
    """Um personagem com os pés em `pos`."""
    x, y = round(pos[0]), round(pos[1])
    if color:
        ring(canvas, (x, y), color, selected, scale)
    step = int(time * 8) % 4 if walking else 0
    image = sprites.unit(look, facing, step, pose)
    if scale > 1:
        image = pygame.transform.scale_by(image, scale)
    canvas.blit(image, (x - sprites.FOOT[0] * scale,
                        y - sprites.FOOT[1] * scale))


def ring(canvas, foot, color, selected=False, scale=1):
    area = Rect(0, 0, 18 * scale, 9 * scale)
    area.center = foot[0], foot[1] + 1
    pygame.draw.ellipse(canvas, (34, 30, 48), area.inflate(2, 2))
    pygame.draw.ellipse(canvas, [c * 0.7 for c in color], area)
    if selected:
        pygame.draw.ellipse(canvas, cfg.COLOR_SELECTED, area.inflate(4, 3), 1)


def relic(canvas, name, center, time=0.0, scale=1, halo=None):
    """Relíquia flutuando, com raios girando atrás se houver `halo`."""
    x, y = center[0], center[1] + round(math.sin(time * 3) * 1.5 * scale)
    if halo:
        for i in range(10):
            angle = time * 0.5 + i * math.tau / 10
            tip = 15 * scale + 3 * scale * math.sin(time * 3 + i * 2)
            a, b = (Vector2(math.cos(angle + d), math.sin(angle + d)) * tip
                    + (x, y) for d in (-0.13, 0.13))
            pygame.draw.polygon(canvas, [c * 0.42 for c in halo],
                                [(x, y), a, b])
    image = sprites.relic(name)
    if scale > 1:
        image = pygame.transform.scale_by(image, scale)
    canvas.blit(image, image.get_rect(center=(x, y)))


def cursor(canvas, pos, pressed=None):
    """Seta do mouse; `pressed` é left ou right, para mostrar o clique."""
    x, y = round(pos[0]), round(pos[1])
    if pressed:
        color = cfg.COLOR_SELECTED if pressed == "left" else cfg.COLOR_MONEY
        pygame.draw.circle(canvas, color, (x, y), 9, 2)
    points = [(x, y), (x, y + 11), (x + 3, y + 8), (x + 8, y + 8)]
    pygame.draw.polygon(canvas, (255, 255, 255), points)
    pygame.draw.polygon(canvas, (10, 8, 20), points, 1)


# --- cidade vista da rua --------------------------------------------------
def street(canvas, time, tint=None, rain=False):
    """Prédios à noite, com o metrô passando e a calçada na frente."""
    canvas.blit(_sky(), (0, 0))
    for depth, speed in ((0, 2), (1, 5)):
        layer = _skyline(depth)
        shift = int(time * speed) % W
        canvas.blit(layer, (-shift, 0))
        canvas.blit(layer, (W - shift, 0))
        if depth == 0:
            _train(canvas, time)
    canvas.blit(_sidewalk(), (0, STREET - 16))
    if tint:
        canvas.fill([c * 0.16 for c in tint],
                    special_flags=pygame.BLEND_RGB_ADD)
    if rain:
        for i in range(70):
            x = (i * 97 + time * -60) % W
            y = (i * 53 + time * (260 + i % 5 * 30)) % 240
            canvas.fill((130, 140, 190), (x, y, 1, 5))


@lru_cache(maxsize=None)
def _sky():
    surface = pygame.Surface((W, H))
    band = 200 // len(SKY)
    for i, color in enumerate(SKY):
        surface.fill(color, (0, i * band, W, H))
    rng = random.Random(4)
    for _ in range(70):
        surface.fill((200, 196, 230), (rng.randrange(W), rng.randrange(95),
                                       1, 1))
    pygame.draw.circle(surface, (250, 238, 206), (520, 44), 17)
    pygame.draw.circle(surface, (226, 208, 180), (514, 40), 4)
    pygame.draw.circle(surface, (226, 208, 180), (526, 51), 3)
    return surface


@lru_cache(maxsize=None)
def _skyline(depth):
    """Uma fileira de prédios que se repete na horizontal."""
    rng = random.Random(11 + depth)
    surface = pygame.Surface((W, H), pygame.SRCALPHA)
    wall = ((46, 34, 78), (34, 28, 60))[depth]
    x = 0
    while x < W:
        width = min(rng.randrange(34, 64), W - x)
        if W - x - width < 34:
            width = W - x
        top = rng.randrange(*((52, 120), (104, 156))[depth])
        surface.fill(wall, (x, top, width - 2, H))
        surface.fill([c * 1.35 for c in wall], (x, top, width - 2, 2))
        if rng.random() < 0.5:  # antena
            surface.fill(wall, (x + width // 2, top - 16, 2, 16))
            surface.fill((255, 80, 80), (x + width // 2, top - 17, 2, 2))
        for wy in range(top + 7, 200, 9):
            for wx in range(x + 5, x + width - 9, 8):
                if rng.random() < 0.42:
                    color = rng.choice(scenery.WINDOW_ON)
                    dim = (0.55, 0.85)[depth]
                    surface.fill([c * dim for c in color], (wx, wy, 4, 5))
        x += width
    return surface


def _train(canvas, time):
    """Metrô elevado, entre as duas fileiras de prédios."""
    y = 128
    canvas.fill((26, 22, 44), (0, y + 13, W, 5))
    for x in range(20, W, 90):
        canvas.fill((26, 22, 44), (x, y + 18, 6, 80))
    head = int(time * 120 % (W * 2.6)) - 260
    for car in range(4):
        x = head + car * 62
        canvas.fill((176, 182, 204), (x, y, 60, 13))
        canvas.fill((226, 70, 74), (x, y + 9, 60, 2))
        for i in range(5):
            canvas.fill((255, 230, 150), (x + 5 + i * 11, y + 3, 7, 4))


@lru_cache(maxsize=None)
def _sidewalk():
    surface = pygame.Surface((W, H - STREET + 16))
    surface.fill(scenery.SIDEWALK)
    for x in range(0, W, 24):
        surface.fill(scenery.SEAM, (x, 0, 1, 30))
    surface.fill(scenery.SEAM, (0, 14, W, 1))
    surface.fill(scenery.CURB, (0, 28, W, 3))
    surface.fill(cfg.COLOR_LEVELS[0], (0, 31, W, H))
    surface.fill((60, 58, 80), (0, 31, W, 3))
    return surface


def sign(canvas, text, x, y, color, time=0.0):
    """Letreiro de neon que pisca de vez em quando."""
    lights = pygame.Surface(canvas.get_size())
    broken = time % 5 > 4.7 and int(time * 24) % 2
    tone = [c * 0.45 for c in color] if broken else color
    scenery.neon_sign(canvas, lights, text, x, y, tone,
                      font.width(text) + 8)
    if not broken:
        canvas.blit(lights, (0, 0), special_flags=pygame.BLEND_RGB_ADD)
