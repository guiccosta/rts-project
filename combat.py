"""Combate: escolha de alvos, perseguição, ataques e mortes."""

from collections import deque

from pygame import Vector2

import config as cfg


class Strike:
    """Registro de um ataque, para o desenho. O dano já foi aplicado."""

    def __init__(self, attacker, target, hit):
        self.kind = attacker.kind
        self.target = target
        self.hit = hit
        self.start = Vector2(attacker.pos)
        self.end = Vector2(target.pos)
        if not hit:  # o tiro perdido passa ao lado do alvo
            aim = self.end - self.start
            self.end = self.start + aim.rotate(12) * 1.1
        self.time_left = cfg.STRIKE_DURATION


def update(world, dt):
    for strike in world.strikes:
        strike.time_left -= dt
    world.strikes = [s for s in world.strikes if s.time_left > 0]

    hits = []
    for unit in world.units:
        unit.cooldown = max(0.0, unit.cooldown - dt)
        unit.striking = False
        if unit.carrying:  # mãos ocupadas
            unit.target = None
            continue
        _check_target(unit)
        if unit.target is None:
            _look_for_enemy(world, unit, dt)
        if unit.target is None:
            continue
        if not unit.target_ordered:
            _switch_to_reachable(world, unit)
        if can_hit(world, unit, unit.target):
            unit.striking = True
            unit.halt()
            unit.face(unit.target.pos)
            if unit.cooldown <= 0:
                unit.cooldown = unit.kind.cooldown
                hits.append((unit, unit.target))
        else:
            _chase(world, unit, dt)

    # O dano só entra depois que todos agiram: a ordem na lista não dá
    # vantagem a ninguém.
    for attacker, target in hits:
        hit = world.random.random() < hit_chance(attacker, target)
        if hit:
            target.hp -= damage(attacker, target)
        world.strikes.append(Strike(attacker, target, hit))
    if hits:
        world.units = [u for u in world.units if u.alive]


def can_hit(world, unit, target):
    return (
        unit.pos.distance_to(target.pos) <= unit.kind.range
        and abs(unit.level - target.level) <= unit.kind.level_reach
        and world.line_of_sight(unit.pos, target.pos)
    )


def hit_chance(attacker, target):
    """Alvos mais altos são mais difíceis de acertar à distância."""
    climb = max(0, target.level - attacker.level)
    return max(0.0, 1 - attacker.kind.uphill_miss * climb)


def damage(attacker, target):
    armor = 0 if attacker.kind.melee else target.kind.ranged_armor
    return attacker.kind.damage * (1 - armor)


def _check_target(unit):
    """Larga o alvo que morreu ou que levou a unidade longe demais."""
    if unit.target is None:
        return
    if unit.too_far:
        unit.scan_in = cfg.GIVE_UP_TIME
    if unit.too_far or not unit.target.alive:
        unit.target = None
        unit.halt()


def _look_for_enemy(world, unit, dt):
    """Unidade sem ordem reage ao inimigo que vê ou ajuda um aliado próximo."""
    unit.scan_in -= dt
    if unit.scan_in > 0 or (unit.moving and not unit.returning):
        return
    unit.scan_in = cfg.SCAN_INTERVAL
    seen = [
        (distance, i) for i, other in enumerate(world.units)
        if other.team != unit.team
        and (distance := unit.pos.distance_to(other.pos)) <= cfg.SIGHT_RANGE
    ]
    for _, i in sorted(seen):
        if world.line_of_sight(unit.pos, world.units[i].pos):
            unit.engage(world.units[i], ordered=False)
            return

    # Sem inimigo à vista: entra na luta do aliado mais próximo. Como a ajuda
    # passa de vizinho em vizinho, o grupo inteiro acaba reagindo.
    allies = [
        (distance, i) for i, other in enumerate(world.units)
        if other.team == unit.team and other.target and other.target.alive
        and (distance := unit.pos.distance_to(other.pos)) <= cfg.HELP_RANGE
    ]
    if allies:
        unit.engage(world.units[min(allies)[1]].target, ordered=False)


def _switch_to_reachable(world, unit):
    """Sem ordem, prefere quem já está ao alcance a perseguir outro."""
    if can_hit(world, unit, unit.target):
        return
    near = [
        (distance, i) for i, other in enumerate(world.units)
        if other.team != unit.team
        and (distance := unit.pos.distance_to(other.pos)) <= unit.kind.range
        and can_hit(world, unit, other)
    ]
    if near:
        unit.engage(world.units[min(near)[1]], ordered=False)


def _chase(world, unit, dt):
    """Refaz o caminho se o alvo saiu do lugar ou se o caminho acabou."""
    unit.repath_in -= dt
    if unit.repath_in > 0:
        return
    goal = unit.target.pos
    if unit.moving and unit.destination.distance_to(goal) <= unit.kind.range:
        return
    unit.repath_in = cfg.REPATH_INTERVAL
    unit.halt()
    path = world.nav.find_path(unit.pos, goal)
    if path:
        unit.legs.append(deque(path))
