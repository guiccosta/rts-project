"""Relevo: áreas retangulares elevadas, em níveis de altura."""

from pygame import Rect, Vector2

import config as cfg


class Terrain:
    """O chão é o nível 0; onde áreas se sobrepõem, vale a mais alta."""

    def __init__(self, areas=()):
        # Cada área é (x, y, largura, altura, nível).
        self.areas = sorted(
            ((Rect(area[:4]), area[4]) for area in areas), key=lambda a: a[1]
        )
        self.cliffs = self._find_cliffs()

    def level_at(self, point):
        for rect, level in reversed(self.areas):
            if rect.collidepoint(point):
                return level
        return 0

    def walls_for(self, level):
        """Áreas altas demais para quem está em `level`: são paredes."""
        return [r for r, high in self.areas if high > level + cfg.MAX_CLIMB]

    def line_walkable(self, a, b, margin):
        """Dá para ir de `a` a `b` em linha reta sem cruzar um penhasco?

        Perto de uma área alta, a menos de `margin`, o trajeto inteiro precisa
        estar em um nível do qual se possa subir até ela.
        """
        # Confere também os dois lados, para o trajeto não correr rente à borda
        # de uma rampa, onde um empurrão tiraria a unidade dela.
        side = Vector2(a.y - b.y, b.x - a.x)
        if side.length() > 0:
            side.scale_to_length(cfg.EDGE_MARGIN)
        shifts = (Vector2(), side, -side)
        for rect, level in self.areas:
            needed = level - cfg.MAX_CLIMB
            if needed <= 0:
                continue
            near = _span(rect.inflate(margin * 2, margin * 2), a, b)
            if near and not all(
                self._stays_above(needed, near, a + shift, b + shift)
                for shift in shifts
            ):
                return False
        return True

    def _stays_above(self, level, span, a, b):
        """O trecho `span` do trajeto fica todo em `level` ou mais?"""
        spans = sorted(filter(None, (
            _span(rect, a, b) for rect, high in self.areas if high >= level
        )))
        tolerance = 1 / max((b - a).length(), 1)  # 1 px
        reached, end = span
        for start, stop in spans:
            if start > reached + tolerance:
                break
            reached = max(reached, stop)
        return reached >= end - tolerance

    def _find_cliffs(self):
        """Trechos de borda que não dá para subir nem descer."""
        xs = {x for r, _ in self.areas for x in (r.left, r.right)}
        ys = {y for r, _ in self.areas for y in (r.top, r.bottom)}
        result = []
        for rect, level in self.areas:
            sides = (
                (rect.topleft, rect.topright, (0, -1)),
                (rect.bottomleft, rect.bottomright, (0, 1)),
                (rect.topleft, rect.bottomleft, (-1, 0)),
                (rect.topright, rect.bottomright, (1, 0)),
            )
            for start, end, out in sides:
                axis = 1 if out[0] else 0
                cuts = sorted(
                    c for c in (ys if axis else xs)
                    if start[axis] <= c <= end[axis]
                )
                for low, high in zip(cuts, cuts[1:]):
                    a, b = list(start), list(start)
                    a[axis], b[axis] = low, high
                    a, b = Vector2(a), Vector2(b)
                    middle, step = (a + b) / 2, Vector2(out)
                    inside = self.level_at(middle - step)
                    outside = self.level_at(middle + step)
                    if inside == level and level - outside > cfg.MAX_CLIMB:
                        result.append((a, b))
        return result


def _span(rect, a, b):
    """Parte do trajeto dentro de `rect`, como frações de 0 a 1, ou None."""
    low, high = 0.0, 1.0
    for start, end, first, last in (
        (a.x, b.x, rect.left, rect.right), (a.y, b.y, rect.top, rect.bottom)
    ):
        delta = end - start
        if abs(delta) < 1e-9:
            if not first <= start <= last:
                return None
            continue
        t1, t2 = (first - start) / delta, (last - start) / delta
        low, high = max(low, min(t1, t2)), min(high, max(t1, t2))
        if low > high:
            return None
    return low, high
