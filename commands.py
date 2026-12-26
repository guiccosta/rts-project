"""Ordens dadas a um grupo de unidades.

Novos comandos (atacar, patrulhar, coletar...) entram aqui como funções que
recebem a lista de unidades e, se precisarem do mapa, o mundo. A entrada do
jogador apenas chama essas funções.
"""

import math

from pygame import Vector2

import config as cfg


def move(world, units, target, queue=False):
    """Move o grupo para `target`, em formação.

    Cada bloco de unidades próximas faz uma única busca de caminho, e suas
    unidades seguem essa rota em faixas paralelas.
    """
    if not units:
        return

    for unit in units:
        if unit.target:  # a nova ordem substitui o ataque, mesmo com queue
            unit.stop()

    nav = world.nav
    target = Vector2(target)
    starts = {u: Vector2(u.destination if queue else u.pos) for u in units}
    anchor = target if nav.is_free(target) else nav.nearest_free(target)
    if anchor is None:
        return

    blocks = []
    for members in _split_blocks(units, starts):
        center = sum((starts[u] for u in members), Vector2()) / len(members)
        route = nav.find_path(center, anchor)
        if route:
            blocks.append((members, center, route))
    if not blocks:
        return

    # A formação final fica voltada para a direção de chegada.
    arrival = Vector2()
    ordered, lateral = [], {}
    for members, center, route in blocks:
        points = [center] + route
        arrival += _direction(points[-2], points[-1]) * len(members)
        first = _direction(points[0], points[1])
        side = Vector2(-first.y, first.x)
        for u in members:
            lateral[u] = (starts[u] - center).dot(side)
        ordered += sorted(members, key=lambda u: -starts[u].dot(first))
    forward = _direction(Vector2(), arrival)
    side = Vector2(-forward.y, forward.x)

    columns = math.ceil(math.sqrt(len(units)))
    rows = [ordered[i:i + columns] for i in range(0, len(ordered), columns)]
    slots, column = {}, {}
    for r, row in enumerate(rows):
        row.sort(key=lateral.get)
        depth = (len(rows) - 1) / 2 - r
        for c, u in enumerate(row):
            column[u] = c
            slots[u] = target + cfg.FORMATION_SPACING * (
                forward * depth + side * (c - (len(row) - 1) / 2)
            )
    shift = _shift_into_world(slots.values())
    slots = {u: s + shift for u, s in slots.items()}
    slots = _avoid_obstacles(nav, slots, target)

    for members, center, route in blocks:
        lanes = _corner_lanes(nav, [center] + route, columns)
        for u in members:
            path, current = [], starts[u]
            for turn, points in lanes:
                lane = columns - 1 - column[u] if turn > 0 else column[u]
                point = points[min(lane, len(points) - 1)]
                if not nav.line_clear(current, point):
                    point = points[0]
                path += nav.find_path(current, point)
                current = path[-1] if path else current
            u.follow(path + nav.find_path(current, slots[u]), queue)


def attack(world, units, enemy):
    """Ataca `enemy`: o grupo vai até ele em blocos e ataca ao alcance."""
    units = [u for u in units if not u.carrying]
    move(world, units, enemy.pos)
    for i, unit in enumerate(units):
        unit.engage(enemy, ordered=True)
        # Espalha as correções de caminho, para não caírem no mesmo quadro.
        unit.repath_in = cfg.REPATH_INTERVAL * (1 + i / len(units))


def fetch(world, units, relic):
    """Vai até a relíquia; a unidade mais próxima vai exatamente até ela."""
    if not units:
        return
    move(world, units, relic.pos)
    runner = min(units, key=lambda u: u.pos.distance_to(relic.pos))
    runner.follow(world.nav.find_path(runner.pos, relic.pos))


def stop(units):
    for unit in units:
        unit.stop()


def _avoid_obstacles(nav, slots, target):
    """Realoca vagas que caíram em um obstáculo ou do outro lado dele."""
    anchor = target if nav.is_free(target) else nav.nearest_free(target)
    if anchor is None:
        return {}

    def usable(point):
        return nav.is_free(point) and nav.line_clear(anchor, point)

    result = {u: s for u, s in slots.items() if usable(s)}
    for unit in slots:
        if unit in result:
            continue
        spot = nav.nearest_free(anchor, lambda p: usable(p) and all(
            p.distance_to(s) > 2 * cfg.UNIT_RADIUS for s in result.values()
        ))
        result[unit] = spot or anchor
    return result


def _shift_into_world(points):
    """Deslocamento que traz a formação inteira para dentro do mapa."""
    margin = cfg.UNIT_RADIUS
    xs = [p.x for p in points]
    ys = [p.y for p in points]

    def axis(low, high, size):
        if low < margin:
            return margin - low
        if high > size - margin:
            return size - margin - high
        return 0

    return Vector2(
        axis(min(xs), max(xs), cfg.WORLD_W),
        axis(min(ys), max(ys), cfg.WORLD_H),
    )


def _corner_lanes(nav, points, count):
    """Para cada curva: o lado da curva e as faixas, de dentro para fora."""
    result = []
    for a, corner, b in zip(points, points[1:], points[2:]):
        d1, d2 = _direction(a, corner), _direction(corner, b)
        outward = _direction(d2, d1)
        lanes = [corner]
        for i in range(1, count):
            p = corner + outward * i * cfg.FORMATION_SPACING
            inside = (
                cfg.UNIT_RADIUS <= p.x <= cfg.WORLD_W - cfg.UNIT_RADIUS
                and cfg.UNIT_RADIUS <= p.y <= cfg.WORLD_H - cfg.UNIT_RADIUS
            )
            if not (inside and nav.is_free(p) and nav.line_clear(corner, p)):
                break
            lanes.append(p)
        result.append((d1.cross(d2), lanes))
    return result


def _split_blocks(units, starts):
    """Agrupa unidades próximas entre si."""
    pending, blocks = set(units), []
    for unit in units:
        if unit not in pending:
            continue
        pending.remove(unit)
        block = [unit]
        for member in block:  # cresce enquanto percorre
            near = [
                u for u in units if u in pending
                and starts[u].distance_to(starts[member]) <= cfg.BLOCK_GAP
            ]
            pending.difference_update(near)
            block += near
        blocks.append(block)
    return blocks


def _direction(a, b):
    offset = b - a
    return offset.normalize() if offset.length() > 1e-6 else Vector2(1, 0)
