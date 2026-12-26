"""Estado do jogo e simulação. Não conhece tela, mouse nem teclado."""

from pygame import Rect, Vector2

import config as cfg
from unit import Unit


class World:
    def __init__(self):
        self.units = []

    def spawn_unit(self, pos):
        unit = Unit(pos)
        self.units.append(unit)
        return unit

    def update(self, dt):
        for unit in self.units:
            unit.update(dt)
        self._separate_units()
        for unit in self.units:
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
                push = normal * (min_dist - dist) / 2
                a.pos -= push
                b.pos += push
