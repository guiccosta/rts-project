"""Estado do jogo e simulação. Não conhece tela, mouse nem teclado."""

import random

from pygame import Rect, Vector2

import combat
import config as cfg
from pathfinding import NavGrid
from terrain import Terrain
from unit import Unit
from unit_types import RANGED


class World:
    def __init__(self, obstacles=(), terrain=()):
        self.units = []
        self.strikes = []
        self.obstacles = [Rect(o) for o in obstacles]
        self.terrain = Terrain(terrain)
        self.random = random.Random()
        self.nav = NavGrid(self.obstacles, self.terrain)

    def spawn_unit(self, pos, team=cfg.PLAYER_TEAM, kind=RANGED):
        unit = Unit(pos, team, kind)
        unit.level = self.terrain.level_at(unit.pos)
        self.units.append(unit)
        return unit

    def update(self, dt):
        combat.update(self, dt)
        before = [Vector2(u.pos) for u in self.units]
        for unit in self.units:
            unit.update(dt, self.nav)
        self._separate_units()
        for unit, previous in zip(self.units, before):
            self._stay_off_cliffs(unit, previous)
            self._push_out(unit, self.obstacles)
            r = unit.radius
            unit.pos.x = min(max(unit.pos.x, r), cfg.WORLD_W - r)
            unit.pos.y = min(max(unit.pos.y, r), cfg.WORLD_H - r)
            if not self._can_step(unit, unit.pos):
                unit.pos = previous
            unit.level = self.terrain.level_at(unit.pos)

    # --- consultas --------------------------------------------------------
    def unit_at(self, point, team):
        """Unidade da equipe mais próxima do ponto clicado, ou None."""
        hits = [
            u for u in self.units
            if u.team == team
            and u.pos.distance_to(point) <= u.radius + cfg.CLICK_TOLERANCE
        ]
        return min(hits, key=lambda u: u.pos.distance_to(point), default=None)

    def units_in_rect(self, rect: Rect, team):
        return [
            u for u in self.units
            if u.team == team and rect.collidepoint(u.pos)
        ]

    def line_of_sight(self, a, b):
        """Nenhum obstáculo bloqueia o disparo de `a` até `b`?"""
        return not any(o.clipline(a, b) for o in self.obstacles)

    # --- colisão ----------------------------------------------------------
    def _can_step(self, unit, point):
        """`unit.level` ainda é o nível do passo anterior."""
        climb = abs(self.terrain.level_at(point) - unit.level)
        return climb <= cfg.MAX_CLIMB

    def _stay_off_cliffs(self, unit, previous):
        """Impede de subir ou cair mais de um nível, deslizando pela borda."""
        if not self.terrain.areas:
            return
        x, y = unit.pos
        options = (unit.pos, Vector2(x, previous.y), Vector2(previous.x, y))
        unit.pos = next(
            (p for p in options if self._can_step(unit, p)), previous
        )
        level = self.terrain.level_at(unit.pos)
        self._push_out(unit, self.terrain.walls_for(level))

    def _push_out(self, unit, walls):
        """Colisão círculo x retângulo: a unidade desliza pela parede."""
        for rect in walls:
            nearest = Vector2(
                min(max(unit.pos.x, rect.left), rect.right),
                min(max(unit.pos.y, rect.top), rect.bottom),
            )
            offset = unit.pos - nearest
            dist = offset.length()
            if dist >= unit.radius:
                continue
            if dist > 0:
                unit.pos = nearest + offset / dist * unit.radius
                continue
            # Centro dentro do obstáculo: sai pelo lado mais próximo.
            x, y, r = unit.pos.x, unit.pos.y, unit.radius
            unit.pos = min(
                (
                    Vector2(rect.left - r, y),
                    Vector2(rect.right + r, y),
                    Vector2(x, rect.top - r),
                    Vector2(x, rect.bottom + r),
                ),
                key=unit.pos.distance_to,
            )

    def _separate_units(self):
        """Afasta unidades sobrepostas.

        Compara todos os pares (O(n²)): serve para poucas centenas de
        unidades. Acima disso, troque por uma grade espacial.
        """
        for i, a in enumerate(self.units):
            for b in self.units[i + 1:]:
                if abs(a.level - b.level) > cfg.MAX_CLIMB:
                    continue  # um está no alto do penhasco, o outro embaixo
                offset = b.pos - a.pos
                min_dist = a.radius + b.radius
                dist = offset.length()
                if dist >= min_dist:
                    continue
                normal = offset / dist if dist > 0 else Vector2(1, 0)
                # O desvio lateral faz unidades frente a frente se contornarem.
                if a.moving or b.moving:
                    normal = normal.rotate(25)
                # Quem está parado cede a maior parte da passagem, e quem está
                # lutando mantém o lugar.
                order = (b.firmness > a.firmness) - (b.firmness < a.firmness)
                share = 0.5 + 0.35 * order
                push = normal * (min_dist - dist)
                a.pos -= push * share
                b.pos += push * (1 - share)
