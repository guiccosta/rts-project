"""Busca de caminho: A* em grade, com suavização por linha de visão."""

import bisect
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

    def __init__(self, obstacles, terrain):
        self._terrain = terrain
        # Os obstáculos são inflados pelo raio da unidade, então a busca pode
        # tratar a unidade como um ponto. O meio pixel a menos deixa passar em
        # um vão da largura exata da unidade. A visada usa uma folga menor,
        # para que uma unidade encostada na parede ainda consiga "ver".
        self._solid = [_inflate(o, cfg.UNIT_RADIUS - 0.5) for o in obstacles]
        self._sight = [_inflate(o, cfg.UNIT_RADIUS - 1) for o in obstacles]
        edges = self._solid + [rect for rect, _ in terrain.areas]
        # Cada célula é o cruzamento de uma linha vertical e uma horizontal.
        self._xs = _grid_lines(
            cfg.WORLD_W, [x for r in edges for x in (r.left, r.right)]
        )
        self._ys = _grid_lines(
            cfg.WORLD_H, [y for r in edges for y in (r.top, r.bottom)]
        )
        self._free = {
            (cx, cy)
            for cx in range(len(self._xs))
            for cy in range(len(self._ys))
            if self.is_free(self._center((cx, cy)))
        }
        self._cliff_steps = self._find_cliff_steps()

    # --- consultas --------------------------------------------------------
    def is_free(self, point):
        """Uma unidade cabe neste ponto?"""
        if any(r.collidepoint(point) for r in self._solid):
            return False
        walls = self._terrain.walls_for(self._terrain.level_at(point))
        return not any(
            _inflate(r, cfg.UNIT_RADIUS - 0.5).collidepoint(point)
            for r in walls
        )

    def line_clear(self, a, b):
        """Uma unidade consegue ir de `a` até `b` em linha reta?"""
        if any(r.clipline(a, b) for r in self._sight):
            return False
        return self.slope_clear(a, b)

    def slope_clear(self, a, b):
        """O relevo, sem contar obstáculos, permite ir de `a` até `b`?"""
        return self._terrain.line_walkable(a, b, cfg.UNIT_RADIUS - 1)

    def nearest_free(self, point, accept=lambda p: True):
        """Centro de célula livre mais próximo que satisfaça `accept`."""
        x, y = self._cell(point)
        heap = []
        for ring in range(max(len(self._xs), len(self._ys))):
            for cell in _ring(x, y, ring):
                if cell in self._free:
                    dist = self._center(cell).distance_squared_to(point)
                    heapq.heappush(heap, (dist, cell))
            # Células dos próximos anéis estão todas além deste limite.
            limit = min(
                _reach(self._xs, x, ring + 1, point[0]),
                _reach(self._ys, y, ring + 1, point[1]),
            ) ** 2
            while heap and heap[0][0] <= limit:
                center = self._center(heapq.heappop(heap)[1])
                if accept(center):
                    return center
        while heap:
            center = self._center(heapq.heappop(heap)[1])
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
        points = [start] + [self._center(c) for c in cells]
        if cells[-1] == last:
            points.append(goal)
        return self._smooth(points)

    # --- internos ---------------------------------------------------------
    def _find_cliff_steps(self):
        """Pares de células vizinhas separadas por um penhasco."""
        if not self._terrain.areas:
            return set()
        return {
            (cell, nxt)
            for cell in self._free
            for dx, dy in _NEIGHBORS
            if (nxt := (cell[0] + dx, cell[1] + dy)) in self._free
            and not self.slope_clear(self._center(cell), self._center(nxt))
        }

    def _entry_cell(self, point):
        """Célula livre mais próxima, de preferência com visada até o ponto."""
        if not self._free:
            return None
        spot = self.nearest_free(point, lambda p: self.line_clear(point, p))
        return self._cell(spot or self.nearest_free(point))

    def _center(self, cell):
        return Vector2(self._xs[cell[0]], self._ys[cell[1]])

    def _cell(self, point):
        return _nearest(self._xs, point[0]), _nearest(self._ys, point[1])

    def _astar(self, start, goal):
        xs, ys = self._xs, self._ys
        cliff_steps = self._cliff_steps

        def estimate(cell):
            return _octile(
                xs[cell[0]] - xs[goal[0]], ys[cell[1]] - ys[goal[1]]
            )

        frontier = [(estimate(start), start)]
        came_from = {start: None}
        cost = {start: 0.0}
        closed = set()
        closest = start

        while frontier:
            _, current = heapq.heappop(frontier)
            if current in closed:
                continue
            closed.add(current)
            if estimate(current) < estimate(closest):
                closest = current
            if current == goal:
                break

            x, y = current
            for dx, dy in _NEIGHBORS:
                nxt = (x + dx, y + dy)
                if nxt not in self._free or (current, nxt) in cliff_steps:
                    continue
                # Não corta a quina: a diagonal exige os dois lados livres.
                if dx and dy and not (
                    (x + dx, y) in self._free and (x, y + dy) in self._free
                ):
                    continue
                new_cost = cost[current] + math.hypot(
                    xs[nxt[0]] - xs[x], ys[nxt[1]] - ys[y]
                )
                if new_cost < cost.get(nxt, math.inf):
                    cost[nxt] = new_cost
                    came_from[nxt] = current
                    heapq.heappush(
                        frontier, (new_cost + estimate(nxt), nxt)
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


def _grid_lines(size, edges):
    """Linhas a cada NAV_CELL, mais uma no meio de cada vão que ficou sem."""
    lines = [i + cfg.NAV_CELL / 2 for i in range(0, size, cfg.NAV_CELL)]
    edges = sorted({e for e in edges if 0 < e < size})
    extra = [
        (a + b) / 2 for a, b in zip(edges, edges[1:])
        if not any(a < line < b for line in lines)
    ]
    return sorted(lines + extra)


def _nearest(lines, value):
    """Índice da linha mais próxima de `value`."""
    i = bisect.bisect(lines, value)
    near = range(max(i - 1, 0), min(i + 1, len(lines)))
    return min(near, key=lambda k: abs(lines[k] - value))


def _reach(lines, index, steps, value):
    """Distância mínima de `value` às linhas a `steps` ou mais de `index`."""
    low, high = index - steps, index + steps
    return min(
        value - lines[low] if low >= 0 else math.inf,
        lines[high] - value if high < len(lines) else math.inf,
    )


def _octile(dx, dy):
    dx, dy = abs(dx), abs(dy)
    return max(dx, dy) + (math.sqrt(2) - 1) * min(dx, dy)
