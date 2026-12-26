"""Cenário fixo da cidade, desenhado uma vez por partida em pixel art."""

import random

import pygame

import city
import config as cfg
import pixel_font as font

PX = cfg.PIXEL
SIDEWALK = (126, 124, 140)
SEAM = (108, 106, 124)
CURB = (150, 148, 160)
LANE = (214, 184, 92)
CROSSING = (176, 176, 190)
NEON = ((255, 92, 170), (92, 226, 255), (255, 208, 84), (140, 255, 150),
        (255, 122, 84))
WALLS = ((118, 78, 84), (88, 92, 126), (126, 104, 86), (86, 108, 112),
         (110, 84, 118))
WINDOW_ON = ((255, 224, 130), (255, 196, 104), (170, 222, 250))
WINDOW_OFF = (48, 46, 70)
CAR_COLORS = ((200, 72, 70), (222, 222, 230), (72, 128, 190), (226, 176, 70),
              (92, 96, 116))


def build(terrain, factions):
    """Mapa inteiro, na escala do desenho. `factions`: esquerda e direita."""
    rng = random.Random(7)  # a cidade é sempre a mesma
    size = cfg.WORLD_W // PX, cfg.WORLD_H // PX
    ground = pygame.Surface(size)
    lights = pygame.Surface(size)
    _asphalt(ground, rng)
    _markings(ground)
    for rect in [*city.HEADQUARTERS, *(r for r, _ in city.BUILDINGS)]:
        _sidewalk(ground, _scaled(rect).inflate(26, 26), rng)
    for home, faction in zip(city.HOMES, factions):
        _plaza(ground, lights, home, faction)
    _roofs(ground, terrain, rng)

    for i, (rect, sign) in enumerate(city.BUILDINGS):
        _building(ground, lights, _scaled(rect), sign,
                  WALLS[i % len(WALLS)], NEON[i % len(NEON)], rng)
    for rect, faction in zip(city.HEADQUARTERS, factions):
        wall = tuple(40 + c // 4 for c in faction.color)
        _building(ground, lights, _scaled(rect), faction.signs[0], wall,
                  faction.color, rng, faction.signs[1])
    for rect in city.CARS:
        _car(ground, lights, _scaled(rect), rng)
    ground.blit(lights, (0, 0), special_flags=pygame.BLEND_RGB_ADD)
    pygame.draw.rect(ground, (22, 18, 34), ground.get_rect(), 3)
    return ground


def _scaled(rect):
    return pygame.Rect([v // PX for v in rect])


def _shade(color, factor):
    return tuple(max(0, min(255, round(c * factor))) for c in color[:3])


def _speckle(surface, rect, color, count, rng):
    """Pontos um pouco mais claros ou escuros, para tirar o liso."""
    for _ in range(count):
        x = rng.randrange(rect.left, rect.right)
        y = rng.randrange(rect.top, rect.bottom)
        surface.fill(_shade(color, rng.choice((0.9, 0.94, 1.07))),
                     (x, y, rng.choice((1, 1, 2, 3)), 1))


def _asphalt(ground, rng):
    base = cfg.COLOR_LEVELS[0]
    ground.fill(base)
    area = ground.get_rect()
    _speckle(ground, area, base, area.w * area.h // 26, rng)
    for _ in range(26):  # remendos
        patch = pygame.Rect(rng.randrange(area.w), rng.randrange(area.h),
                            rng.randrange(14, 40), rng.randrange(8, 20))
        ground.fill(_shade(base, 0.93), patch)
    for _ in range(18):  # bueiros
        x, y = rng.randrange(20, area.w - 20), rng.randrange(20, area.h - 20)
        pygame.draw.circle(ground, _shade(base, 0.62), (x, y), 5)
        pygame.draw.circle(ground, _shade(base, 0.8), (x, y), 4)
        for dy in (-2, 0, 2):
            ground.fill(_shade(base, 0.62), (x - 3, y + dy, 7, 1))


def _markings(ground):
    """Faixas das duas avenidas e das ruas que as ligam."""
    w, h = ground.get_size()
    for y in (232, 560):
        for x in range(6, w, 22):
            ground.fill(LANE, (x, y, 12, 2))
    for x in (190, w - 192):
        for y in range(6, h, 22):
            ground.fill(LANE, (x, y, 2, 12))
    for y in (214, 542):  # faixas de pedestre
        for x in (404, w - 404 - 26):
            for i in range(6):
                ground.fill(CROSSING, (x, y + i * 7, 26, 4))


def _sidewalk(ground, rect, rng):
    rect = rect.clip(ground.get_rect())
    ground.fill((48, 48, 66), rect.move(0, 2))
    ground.fill(SIDEWALK, rect)
    for x in range(rect.left, rect.right, 9):
        ground.fill(SEAM, (x, rect.top, 1, rect.h))
    for y in range(rect.top, rect.bottom, 9):
        ground.fill(SEAM, (rect.left, y, rect.w, 1))
    _speckle(ground, rect, SIDEWALK, rect.w * rect.h // 60, rng)
    pygame.draw.rect(ground, CURB, rect, 1)


def _plaza(ground, lights, home, faction):
    """Praça da base, com o pedestal da relíquia."""
    x, y = home[0] // PX, home[1] // PX
    radius = cfg.HOME_RADIUS // PX
    pygame.draw.circle(ground, _shade(faction.color, 0.32), (x, y), radius)
    pygame.draw.circle(ground, faction.color, (x, y), radius, 2)
    pygame.draw.circle(ground, _shade(faction.color, 0.55), (x, y),
                       radius - 6, 1)
    ground.fill((30, 26, 46), (x - 8, y - 1, 16, 8))
    ground.fill(_shade(faction.color, 0.8), (x - 7, y - 2, 14, 4))
    ground.fill((206, 206, 220), (x - 7, y + 2, 14, 3))
    glow(lights, (x, y), 58, faction.color, 0.2)


def _roofs(ground, terrain, rng):
    """Lajes: degraus onde dá para subir, paredes onde não dá."""
    for area, level in terrain.areas:
        rect = _scaled(area)
        base = cfg.COLOR_LEVELS[level]
        ground.fill(base, rect)
        for x in range(rect.left, rect.right, 16):
            ground.fill(_shade(base, 0.9), (x, rect.top, 1, rect.h))
        for y in range(rect.top, rect.bottom, 16):
            ground.fill(_shade(base, 0.9), (rect.left, y, rect.w, 1))
        _speckle(ground, rect, base, rect.w * rect.h // 40, rng)
    for area, level in terrain.areas:
        _stairs(ground, terrain, area, level)
    for a, b in terrain.cliffs:
        _ledge(ground, terrain, a, b)


def _stairs(ground, terrain, area, level):
    rect, base = _scaled(area), cfg.COLOR_LEVELS[level]
    middle = pygame.Vector2(area.center)
    sides = (
        ((area.left - 2, middle.y), (rect.left, rect.top, 12, rect.h), True),
        ((area.right + 2, middle.y),
         (rect.right - 12, rect.top, 12, rect.h), True),
        ((area.left + 20, area.top - 2),
         (rect.left, rect.top, rect.w, 12), False),
        ((area.left + 20, area.bottom + 2),
         (rect.left, rect.bottom - 12, rect.w, 12), False),
    )
    for outside, strip, vertical in sides:
        if level - terrain.level_at(outside) != 1:
            continue
        x, y, w, h = strip
        for i in range(0, 12, 4):
            light, dark = _shade(base, 1.45), _shade(base, 0.7)
            for along in range(h if vertical else w):
                px = (x + i, y + along) if vertical else (x + along, y + i)
                # Não cobre as lajes mais altas apoiadas nesta.
                if terrain.level_at((px[0] * PX, px[1] * PX)) != level:
                    continue
                step = (2, 1) if vertical else (1, 2)
                ground.fill(light, (px, step))
                ground.fill(dark, ((px[0] + 2, px[1]) if vertical
                                   else (px[0], px[1] + 2), step))


def _ledge(ground, terrain, a, b):
    """Borda sem passagem: parapeito claro e, ao sul, a parede de tijolos."""
    ax, ay, bx, by = (int(v) // PX for v in (*a, *b))
    light = (178, 150, 170)
    if ax == bx:
        ground.fill(light, (ax - 1, ay, 2, by - ay))
        return
    south = terrain.level_at((a + b) / 2 + (0, 2)) < terrain.level_at(
        (a + b) / 2 - (0, 2))
    if not south:
        ground.fill(light, (ax, ay - 2, bx - ax, 2))
        ground.fill((52, 44, 62), (ax, ay, bx - ax, 1))
        return
    wall, height = (132, 82, 88), 7
    ground.fill(light, (ax, ay - 4, bx - ax, 2))
    ground.fill(wall, (ax, ay - 2, bx - ax, height + 2))
    for row, y in enumerate(range(ay - 2, ay + height, 3)):
        ground.fill(_shade(wall, 0.72), (ax, y, bx - ax, 1))
        for x in range(ax + 4 * (row % 2), bx, 8):
            ground.fill(_shade(wall, 0.72), (x, y, 1, 3))
    ground.fill((40, 38, 56), (ax, ay + height, bx - ax, 2))


def _building(ground, lights, rect, sign, wall, neon, rng, second=None):
    """Prédio visto de cima e de frente: telhado, fachada e letreiro."""
    facade = min(52, rect.h // 2)
    roof = pygame.Rect(rect.left, rect.top, rect.w, rect.h - facade)
    front = pygame.Rect(rect.left, roof.bottom, rect.w, facade)
    ground.fill((44, 42, 60), rect.move(3, 3))  # sombra

    top = _shade(wall, 0.62)
    ground.fill(top, roof)
    _speckle(ground, roof, top, roof.w * roof.h // 30, rng)
    pygame.draw.rect(ground, _shade(wall, 1.3), roof, 2)
    pygame.draw.rect(ground, _shade(wall, 0.42), roof.inflate(-4, -4), 1)
    _roof_props(ground, roof.inflate(-14, -14), rng)

    ground.fill(wall, front)
    for y in range(front.top, front.bottom, 4):
        ground.fill(_shade(wall, 0.92), (front.left, y, front.w, 1))
    ground.fill(_shade(wall, 0.6), (front.right - 2, front.top, 2, front.h))
    count = max(2, (front.w - 6) // 15)
    gap = (front.w - count * 9) / (count + 1)
    for i in range(count):  # janelas
        x = round(front.left + gap + i * (9 + gap))
        lit = rng.random() < 0.6
        color = rng.choice(WINDOW_ON) if lit else WINDOW_OFF
        ground.fill(_shade(wall, 0.45), (x - 1, front.top + 4, 11, 11))
        ground.fill(color, (x, front.top + 5, 9, 9))
        ground.fill(_shade(wall, 0.45), (x + 4, front.top + 5, 1, 9))
        if lit and rng.random() < 0.35:  # alguém em casa
            ground.fill((60, 48, 64), (x + 1, front.top + 9, 3, 5))

    # Térreo: portas de aço e entrada.
    base = front.bottom - 17
    ground.fill(_shade(wall, 0.5), (front.left, base, front.w, 17))
    door = front.centerx - 6
    for x in range(front.left + 4, front.right - 16, 20):
        if abs(x + 8 - front.centerx) < 16:
            continue
        ground.fill((126, 130, 150), (x, base + 3, 16, 14))
        for y in range(base + 4, front.bottom, 3):
            ground.fill((96, 100, 122), (x, y, 16, 1))
    ground.fill((255, 214, 130), (door, base + 3, 12, 14))
    ground.fill((120, 84, 62), (door + 5, base + 3, 2, 14))
    glow(lights, (front.centerx, front.bottom + 6), 26, (255, 190, 110), 0.3)

    neon_sign(ground, lights, sign, front.centerx, base - 4, neon, front.w)
    if second:
        neon_sign(ground, lights, second, front.centerx + 14, roof.top + 10,
              neon, front.w)


def _roof_props(ground, area, rng):
    """Caixa d'água, ar-condicionado e antena."""
    if area.w < 30 or area.h < 16:
        return
    blue = (74, 126, 196)
    x, y = area.left + 8, area.top + 9
    pygame.draw.circle(ground, (34, 30, 48), (x + 2, y + 2), 8)
    pygame.draw.circle(ground, blue, (x, y), 8)
    pygame.draw.circle(ground, _shade(blue, 1.3), (x - 1, y - 1), 5)
    for i in range(rng.randrange(1, 4)):
        ax = area.right - 14 - i * 16
        if ax < area.left + 22:
            break
        ground.fill((34, 30, 48), (ax + 2, area.bottom - 9, 12, 10))
        ground.fill((168, 172, 186), (ax, area.bottom - 11, 12, 10))
        pygame.draw.circle(ground, (92, 96, 116),
                           (ax + 6, area.bottom - 6), 3)


def neon_sign(ground, lights, text, x, y, color, room):
    """Letreiro; o clarão vai para `lights`, somado ao desenho no fim."""
    width = min(font.width(text) + 8, room)
    box = pygame.Rect(x - width // 2, y - 6, width, 13)
    ground.fill((22, 18, 36), box)
    pygame.draw.rect(ground, color, box, 1)
    font.draw(ground, text, (x, y - 3), _shade(color, 1.15), "center", None)
    glow(lights, (x, y), width // 2 + 22, color, 0.24)
    glow(lights, (x, y + 34), width // 2 + 10, color, 0.18)


def _car(ground, lights, rect, rng):
    color = rng.choice(CAR_COLORS)
    ground.fill((44, 42, 60), (rect.left + 1, rect.bottom - 6, rect.w, 7))
    body = pygame.Rect(rect.left, rect.top + 7, rect.w, rect.h - 10)
    ground.fill(color, body)
    ground.fill(_shade(color, 0.7), (body.left, body.bottom - 4, body.w, 4))
    ground.fill(color, (rect.left + 10, rect.top, rect.w - 22, 8))
    ground.fill(_shade(color, 1.25), (rect.left + 11, rect.top, rect.w - 24, 1))
    ground.fill((60, 78, 108), (rect.left + 12, rect.top + 2, 11, 6))
    ground.fill((60, 78, 108), (rect.left + 25, rect.top + 2, 11, 6))
    for x in (rect.left + 9, rect.right - 11):
        pygame.draw.circle(ground, (24, 22, 36), (x, rect.bottom - 4), 4)
        ground.fill((150, 152, 168), (x - 1, rect.bottom - 5, 2, 2))
    ground.fill((255, 240, 170), (rect.right - 2, body.top + 2, 2, 3))
    ground.fill((240, 70, 70), (rect.left, body.top + 2, 2, 3))
    glow(lights, (rect.right + 8, body.top + 5), 16, (255, 230, 150), 0.3)


def glow(lights, center, radius, color, strength):
    """Luz em degraus, para combinar com os pixels."""
    size = radius * 2
    halo = pygame.Surface((size, size))
    steps = 6
    for i in range(steps):
        tone = [round(c * strength * (i + 1) / steps) for c in color[:3]]
        pygame.draw.circle(halo, tone, (radius, radius),
                           round(radius * (1 - i / steps)))
    lights.blit(halo, (center[0] - radius, center[1] - radius),
                special_flags=pygame.BLEND_RGB_MAX)
