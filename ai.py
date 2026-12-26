"""Adversário: recruta, defende a base e manda grupos roubar a relíquia.

Usa as mesmas ordens e o mesmo dinheiro que o jogador.
"""

import commands
import config as cfg

THINK_INTERVAL = 0.5
GUARD_RANGE = 420     # inimigos até aqui da base são uma ameaça
FIGHT_RANGE = 250     # em um ataque, reage a inimigos até aqui
GUARDS = 2            # ficam na base durante um ataque
FIRST_WAVE, LAST_WAVE = 8, 14


class Commander:
    def __init__(self, match, team):
        self.match = match
        self.team = team
        self._think_in = 0.0
        self._round = 0

    def update(self, dt):
        if self.match.phase != "playing":
            return
        if self._round != self.match.round:
            self._round = self.match.round
            self._wave = FIRST_WAVE
            self._raid = set()
        self._think_in -= dt
        if self._think_in <= 0:
            self._think_in = THINK_INTERVAL
            self._think()

    def _think(self):
        match = self.match
        side = match.sides[self.team]
        mine = match.units(self.team)
        foes = match.units(1 - self.team)
        own, loot = match.relics[self.team], match.relics[1 - self.team]
        self._raid.intersection_update(mine)
        self._recruit(side, mine)

        if loot.carrier:
            self._send(loot.carrier, side.home)
        fighters = [u for u in mine if u is not loot.carrier]
        guards = [u for u in fighters if u not in self._raid]

        if own.carrier:  # pega ladrão
            escort = self._raid if loot.carrier else ()
            hunters = [u for u in fighters if u not in escort]
            self._attack(hunters, own.carrier)
        else:
            if own.dropped and fighters:
                self._send(_nearest(fighters, own.pos), own.pos)
            self._defend(side, guards, foes)
            if loot.carrier is None:
                self._advance(fighters, guards, foes, loot)
        if loot.carrier:
            self._escort(foes, loot.carrier)
        if self._raid and len(self._raid) < 3 and loot.carrier is None:
            self._raid.clear()  # o ataque fracassou: os que restam voltam

    def _recruit(self, side, mine):
        melee, ranged = side.faction.kinds
        planned = [u.kind for u in mine] + list(side.queue)
        kind = melee if planned.count(melee) <= planned.count(ranged) else ranged
        if len(side.queue) < 2:
            self.match.recruit(self.team, kind)

    def _defend(self, side, guards, foes):
        threats = [
            f for f in foes if f.pos.distance_to(side.home) <= GUARD_RANGE
        ]
        for unit in guards:
            if unit.target:
                continue
            if threats:
                self._attack([unit], _nearest(threats, unit.pos))
            elif (not unit.moving
                  and unit.pos.distance_to(side.home) > GUARD_RANGE / 2):
                self._send(unit, side.home)

    def _advance(self, fighters, guards, foes, loot):
        if not self._raid:
            if len(guards) < self._wave:
                return
            guards.sort(key=lambda u: u.pos.distance_to(loot.pos))
            self._raid = set(guards[:len(guards) - GUARDS])
            self._wave = min(self._wave + 2, LAST_WAVE)
            commands.move(self.match.world, list(self._raid), loot.pos)
            return
        raid = [u for u in fighters if u in self._raid]
        if not raid:
            return
        # O mais próximo corre até a relíquia enquanto os outros lutam.
        runner = _nearest(raid, loot.pos)
        if runner.pos.distance_to(loot.pos) <= 2 * FIGHT_RANGE:
            self._send(runner, loot.pos)
        else:
            runner = None
        for unit in raid:
            if unit is runner or unit.target:
                continue
            near = [
                f for f in foes
                if f.pos.distance_to(unit.pos) <= FIGHT_RANGE
            ]
            if near:
                self._attack([unit], _nearest(near, unit.pos))
            elif not unit.moving:
                self._send(unit, loot.pos)

    def _escort(self, foes, carrier):
        for unit in self._raid:
            if unit is carrier or unit.target:
                continue
            near = [
                f for f in foes
                if f.pos.distance_to(carrier.pos) <= FIGHT_RANGE
            ]
            if near:
                self._attack([unit], _nearest(near, unit.pos))
            elif not unit.moving:
                self._send(unit, self.match.sides[self.team].home)

    # Só repete a ordem quando ela muda, para não recalcular caminhos.
    def _attack(self, units, enemy):
        units = [u for u in units if u.target is not enemy]
        if units:
            commands.attack(self.match.world, units, enemy)

    def _send(self, unit, point):
        if unit.moving and unit.target is None and (
            unit.destination.distance_to(point) <= cfg.UNIT_RADIUS
        ):
            return
        commands.move(self.match.world, [unit], point)


def _nearest(units, point):
    return min(units, key=lambda u: u.pos.distance_to(point))
