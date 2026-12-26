"""Efeitos passageiros: disparos, golpes, faíscas e quedas.

Só observa a simulação. Nada aqui muda o resultado de uma luta.
"""

import math
import random

import pygame
from pygame import Vector2

import config as cfg
import sprites

# Disparo de cada arma: (cor, comprimento do rastro, velocidade em px/s).
SHOTS = {
    "dwarf": ((255, 196, 84), 3, 900),
    "slinger": ((226, 220, 232), 1, 700),
    "elf": ((150, 255, 206), 12, 1800),
}
CHEST = Vector2(0, -16)  # altura de onde saem e onde acertam os golpes
FALL_TIME = 1.6


class Effects:
    def __init__(self):
        self._random = random.Random()
        self.clear()

    def clear(self):
        self._units = set()
        self._strikes = []
        self._shots = []      # [início, fim, idade, duração, tipo, alvo]
        self._arcs = []       # raios e golpes: [início, fim, idade, cor]
        self._sparks = []     # [posição, velocidade, idade, cor]
        self._fallen = []     # [tipo, posição, idade, virado]
        self._hurt = {}       # unidade: segundos restantes do clarão

    def update(self, world, dt):
        for strike in world.strikes:
            if not any(strike is seen for seen in self._strikes):
                self._add(strike)
        self._strikes = list(world.strikes)

        alive = set(world.units)
        for unit in self._units - alive:
            if not unit.alive:
                self._fallen.append([unit.kind, Vector2(unit.pos), 0.0,
                                     unit.facing.x < 0])
        self._units = alive

        for shot in self._shots:
            shot[2] += dt
            if shot[2] >= shot[3] and shot[5]:
                self._impact(shot[1], SHOTS[shot[4]][0], shot[5])
        self._shots = [s for s in self._shots if s[2] < s[3]]
        for spark in self._sparks:
            spark[0] += spark[1] * dt
            spark[1].y += 260 * dt
            spark[2] += dt
        self._sparks = [s for s in self._sparks if s[2] < 0.3]
        for group, limit in ((self._arcs, 0.14), (self._fallen, FALL_TIME)):
            for item in group:
                item[2] += dt
            group[:] = [item for item in group if item[2] < limit]
        self._hurt = {u: t - dt for u, t in self._hurt.items() if t > dt}

    def is_hurt(self, unit):
        return unit in self._hurt

    def _add(self, strike):
        start, end = strike.start + CHEST, strike.end + CHEST
        victim = strike.target if strike.hit else None
        if strike.kind.look in SHOTS:
            speed = SHOTS[strike.kind.look][2]
            time = max(0.05, start.distance_to(end) / speed)
            self._shots.append([start, end, 0.0, time, strike.kind.look,
                                victim])
            return
        color = (255, 250, 220) if strike.kind.melee else (150, 226, 255)
        kind = "slash" if strike.kind.melee else "bolt"
        self._arcs.append([start, end, 0.0, color, kind])
        if victim:
            self._impact(end, color, victim)

    def _impact(self, point, color, victim):
        self._hurt[victim] = 0.09
        for _ in range(5):
            angle = self._random.uniform(0, math.tau)
            speed = self._random.uniform(50, 130)
            velocity = Vector2(math.cos(angle), math.sin(angle)) * speed
            self._sparks.append([Vector2(point), velocity, 0.0, color])

    # --- desenho ----------------------------------------------------------
    def draw_fallen(self, canvas, to_view):
        for kind, pos, age, flipped in self._fallen:
            image = sprites.fallen(kind.look)
            if flipped:
                image = pygame.transform.flip(image, True, False)
            else:
                image = image.copy()
            fade = 1 - max(0.0, age - 0.6) / (FALL_TIME - 0.6)
            image.set_alpha(round(220 * fade))
            canvas.blit(image, image.get_rect(center=to_view(pos)))

    def draw(self, canvas, to_view):
        for start, end, age, duration, look, _ in self._shots:
            color, trail, _ = SHOTS[look]
            head = start.lerp(end, min(1.0, age / duration))
            back = (start - end)
            if back.length() > 0:
                back.scale_to_length(min(trail * cfg.PIXEL * 2,
                                         start.distance_to(head)))
            a, b = to_view(head + back), to_view(head)
            pygame.draw.line(canvas, sprites.OUTLINE, a + (0, 1), b + (0, 1), 2)
            pygame.draw.line(canvas, color, a, b, 2)
        for start, end, age, color, kind in self._arcs:
            if kind == "bolt":
                self._bolt(canvas, to_view(start), to_view(end), color)
            else:
                self._slash(canvas, to_view(start), to_view(end), age, color)
        for pos, _, _, color in self._sparks:
            canvas.fill(color, (to_view(pos), (2, 2)))

    def _bolt(self, canvas, a, b, color):
        points = [a]
        for i in range(1, 6):
            jitter = Vector2(self._random.uniform(-3, 3),
                             self._random.uniform(-3, 3))
            points.append(a.lerp(b, i / 6) + jitter)
        points.append(b)
        pygame.draw.lines(canvas, (60, 110, 220), False, points, 3)
        pygame.draw.lines(canvas, color, False, points, 1)

    def _slash(self, canvas, a, b, age, color):
        aim = b - a
        if aim.length() == 0:
            return
        aim.scale_to_length(11)
        sweep = -60 + 120 * age / 0.14
        points = [a + aim.rotate(sweep + 14 * i) for i in range(-3, 3)]
        pygame.draw.lines(canvas, color, False, points, 2)
