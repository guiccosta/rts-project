"""Ordens dadas a um grupo de unidades.

Novos comandos (atacar, patrulhar, coletar...) entram aqui como funções que
recebem a lista de unidades. A entrada do jogador apenas chama essas funções.
"""

import math

from pygame import Vector2

import config as cfg


def move(units, target, queue=False):
    """Move o grupo para `target`, em formação voltada para o destino."""
    if not units:
        return

    # Ao enfileirar, a rota parte do último destino, não da posição atual.
    starts = {
        u: u.waypoints[-1] if queue and u.waypoints else u.pos for u in units
    }
    center = sum(starts.values(), Vector2()) / len(units)
    forward = Vector2(target) - center
    forward = forward.normalize() if forward.length() > 1 else Vector2(1, 0)
    side = Vector2(-forward.y, forward.x)

    # Quem está mais à frente ocupa as primeiras fileiras e, em cada fileira,
    # a ordem lateral é mantida. Isso reduz o cruzamento entre unidades.
    ordered = sorted(units, key=lambda u: -starts[u].dot(forward))
    columns = math.ceil(math.sqrt(len(units)))
    rows = [ordered[i:i + columns] for i in range(0, len(ordered), columns)]

    slots = {}
    for r, row in enumerate(rows):
        row.sort(key=lambda u: starts[u].dot(side))
        depth = (len(rows) - 1) / 2 - r
        for c, unit in enumerate(row):
            lateral = c - (len(row) - 1) / 2
            slots[unit] = (
                Vector2(target)
                + forward * depth * cfg.FORMATION_SPACING
                + side * lateral * cfg.FORMATION_SPACING
            )

    shift = _shift_into_world(slots.values())
    for unit, slot in slots.items():
        unit.move_to(slot + shift, queue)


def stop(units):
    for unit in units:
        unit.stop()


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
