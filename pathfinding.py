"""Busca de caminho: A* em grade, com suavização por linha de visão."""

import heapq
import math

import pygame
from pygame import Vector2

import config as cfg

_NEIGHBORS = [
    (dx, dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1) if (dx, dy) != (0, 0)
]


class NavGrid:
    """Mapa de navegação. Recrie-o se os obstáculos mudarem."""

    def __init__(self, obstacles):
        # Os obstáculos são inflados pelo raio da unidade, então a busca pode
        # tratar a unidade como um ponto. A visada usa uma folga menor, para
        # que uma unidade encostada na parede ainda consiga "ver".
        self._solid = [_inflate(o, cfg.UNIT_RADIUS + 1) for o in obstacles]
        self._sight = [_inflate(o, cfg.UNIT_RADIUS - 1) for o in obstacles]
        cells = [
            (cx, cy)
            for cx in range(cfg.WORLD_W // cfg.NAV_CELL)
            for cy in range(cfg.WORLD_H // cfg.NAV_CELL)
        ]
        self._free = {c for c in cells if self.is_free(_center(c))}

    # --- consultas --------------------------------------------------------
    def is_free(self, point):
        """Uma unidade cabe neste ponto?"""
        return not any(r.collidepoint(point) for r in self._solid)

    def line_clear(self, a, b):
        """Uma unidade consegue ir de `a` até `b` em linha reta?"""
        return not any(r.clipline(a, b) for r in self._sight)

    def nearest_free(self, point, accept=lambda p: True):
        """Centro de célula livre mais próximo que satisfaça `accept`."""
        x, y = _cell(point)
        heap = []
        for ring in range(max(cfg.WORLD_W, cfg.WORLD_H) // cfg.NAV_CELL + 1):
            for cell in _ring(x, y, ring):
                if cell in self._free:
                    heapq.heappush(heap, (_dist(cell, point), cell))
            # Células dos próximos anéis estão todas além deste limite.
            limit = ((ring + 0.5) * cfg.NAV_CELL) ** 2
            while heap and heap[0][0] <= limit:
                center = _center(heapq.heappop(heap)[1])
                if accept(center):
                    return center
        while heap:
            center = _center(heapq.heappop(heap)[1])
            if accept(center):
                return center
        return None

    def find_path(self, start, goal):
        """Lista de pontos até `goal`, sem incluir a posição inicial.

        Se `goal` for inalcançável, leva ao ponto acessível mais próximo.
        """
        start, goal = Vector2(start), Vector2(goal)
        if self.line_clear(start, goal):
            return [goal]

        first, last = self._entry_cell(start), self._entry_cell(goal)
        if first is None or last is None:
            return []
        cells = self._astar(first, last)
        points = [start] + [_center(c) for c in cells]
        if cells[-1] == last:
            points.append(goal)
        return self._smooth(points)

    # --- internos ---------------------------------------------------------
    def _entry_cell(self, point):
        """Célula livre mais próxima, de preferência com visada até o ponto."""
        if not self._free:
            return None
        spot = self.nearest_free(point, lambda p: self.line_clear(point, p))
        return _cell(spot or self.nearest_free(point))

    def _astar(self, start, goal):
        frontier = [(_octile(start, goal), start)]
        came_from = {start: None}
        cost = {start: 0.0}
        closed = set()
        closest = start

        while frontier:
            _, current = heapq.heappop(frontier)
            if current in closed:
                continue
            closed.add(current)
            if _octile(current, goal) < _octile(closest, goal):
                closest = current
            if current == goal:
                break

            x, y = current
            for dx, dy in _NEIGHBORS:
                nxt = (x + dx, y + dy)
                if nxt not in self._free:
                    continue
                # Não corta a quina: a diagonal exige os dois lados livres.
                if dx and dy and not (
                    (x + dx, y) in self._free and (x, y + dy) in self._free
                ):
                    continue
                new_cost = cost[current] + math.hypot(dx, dy)
                if new_cost < cost.get(nxt, math.inf):
                    cost[nxt] = new_cost
                    came_from[nxt] = current
                    heapq.heappush(
                        frontier, (new_cost + _octile(nxt, goal), nxt)
                    )

        path = []
        node = closest
        while node is not None:
            path.append(node)
            node = came_from[node]
        return path[::-1]

    def _smooth(self, points):
        """Remove pontos intermediários que podem ser pulados em linha reta."""
        result = []
        i = 0
        while i < len(points) - 1:
            j = len(points) - 1
            while j > i + 1 and not self.line_clear(points[i], points[j]):
                j -= 1
            result.append(points[j])
            i = j
        return result


def _ring(x, y, r):
    """Células à distância (Chebyshev) `r` de (x, y)."""
    if r == 0:
        return [(x, y)]
    side = range(-r, r + 1)
    inner = range(-r + 1, r)
    return (
        [(x + d, y - r) for d in side] + [(x + d, y + r) for d in side]
        + [(x - r, y + d) for d in inner] + [(x + r, y + d) for d in inner]
    )


def _inflate(rect, margin):
    return pygame.FRect(rect).inflate(margin * 2, margin * 2)


def _center(cell):
    return Vector2(cell[0] + 0.5, cell[1] + 0.5) * cfg.NAV_CELL


def _cell(point):
    return int(point[0] // cfg.NAV_CELL), int(point[1] // cfg.NAV_CELL)


def _dist(cell, point):
    return _center(cell).distance_squared_to(point)


def _octile(a, b):
    dx, dy = abs(a[0] - b[0]), abs(a[1] - b[1])
    return max(dx, dy) + (math.sqrt(2) - 1) * min(dx, dy)
