"""Estado do jogo e simulação. Não conhece tela, mouse nem teclado."""

from pygame import Rect, Vector2

import config as cfg
from pathfinding import NavGrid
from unit import Unit


class World:
    def __init__(self, obstacles=()):
        self.units = []
        self.obstacles = [Rect(o) for o in obstacles]
        self.nav = NavGrid(self.obstacles)

    def spawn_unit(self, pos):
        unit = Unit(pos)
        self.units.append(unit)
        return unit

    def update(self, dt):
        for unit in self.units:
            unit.update(dt, self.nav)
        self._separate_units()
        for unit in self.units:
            self._push_out_of_obstacles(unit)
            r = unit.radius
            unit.pos.x = min(max(unit.pos.x, r), cfg.WORLD_W - r)
            unit.pos.y = min(max(unit.pos.y, r), cfg.WORLD_H - r)

    # --- consultas --------------------------------------------------------
    def unit_at(self, point):
        """Unidade mais próxima do ponto clicado, ou None."""
        hits = [
            u for u in self.units
            if u.pos.distance_to(point) <= u.radius + cfg.CLICK_TOLERANCE
        ]
        return min(hits, key=lambda u: u.pos.distance_to(point), default=None)

    def units_in_rect(self, rect: Rect):
        return [u for u in self.units if rect.collidepoint(u.pos)]

    # --- colisão ----------------------------------------------------------
    def _push_out_of_obstacles(self, unit):
        """Colisão círculo x retângulo: a unidade desliza pela parede."""
        for rect in self.obstacles:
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
                offset = b.pos - a.pos
                min_dist = a.radius + b.radius
                dist = offset.length()
                if dist >= min_dist:
                    continue
                normal = offset / dist if dist > 0 else Vector2(1, 0)
                # O desvio lateral faz unidades frente a frente se contornarem.
                if a.moving or b.moving:
                    normal = normal.rotate(25)
                # Quem está parado cede a maior parte da passagem.
                share = 0.5 + 0.35 * (b.moving - a.moving)
                push = normal * (min_dist - dist)
                a.pos -= push * share
                b.pos += push * (1 - share)
