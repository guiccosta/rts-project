"""Partida: facções, dinheiro, recrutamento, roubo de relíquias e placar."""

import random
from collections import deque

from pygame import Vector2

import city
import config as cfg
from factions import FACTIONS
from world import World


class Relic:
    def __init__(self, team, home):
        self.team = team  # dona original
        self.home = Vector2(home)
        self.pos = Vector2(home)
        self.carrier = None

    @property
    def is_home(self):
        return self.carrier is None and self.pos == self.home

    @property
    def dropped(self):
        return self.carrier is None and self.pos != self.home

    def send_home(self):
        self.release()
        self.pos = Vector2(self.home)

    def release(self):
        if self.carrier:
            self.carrier.carrying = None
        self.carrier = None


class Side:
    def __init__(self, team, faction):
        self.team = team
        self.faction = faction
        self.home = Vector2(city.HOMES[team])
        self.wins = 0
        self.reset()

    def reset(self):
        self.money = cfg.START_MONEY
        self.queue = deque()
        self.progress = 0.0  # segundos já gastos no recruta atual


def draw_rival(faction, rng=random):
    """Sorteia uma facção diferente da escolhida."""
    return rng.choice([f for f in FACTIONS if f is not faction])


class Match:
    """Fases: intro, playing, scored (pausa após um roubo) e over."""

    def __init__(self, faction, rival=None, rng=None):
        self.random = rng or random.Random()
        rival = rival or draw_rival(faction, self.random)
        self.sides = (Side(cfg.PLAYER_TEAM, faction),
                      Side(cfg.ENEMY_TEAM, rival))
        self.round = 0
        self.winner = None  # equipe que venceu a última rodada
        self.events = []    # avisos para a tela: (nome, equipe)
        self._start_round()

    # --- consultas --------------------------------------------------------
    def units(self, team):
        return [u for u in self.world.units if u.team == team]

    def can_recruit(self, team, kind):
        side = self.sides[team]
        return (
            self.phase == "playing" and side.money >= kind.cost
            and len(side.queue) < cfg.QUEUE_SIZE
            and len(self.units(team)) + len(side.queue) < cfg.MAX_UNITS
        )

    # --- ordens -----------------------------------------------------------
    def recruit(self, team, kind):
        if not self.can_recruit(team, kind):
            return False
        side = self.sides[team]
        side.money -= kind.cost
        side.queue.append(kind)
        return True

    # --- simulação --------------------------------------------------------
    def update(self, dt):
        self.timer = max(0.0, self.timer - dt)
        if self.phase == "intro" and self.timer <= 0:
            self.phase = "playing"
        elif self.phase == "scored" and self.timer <= 0:
            self._start_round()
        if self.phase != "playing":
            return
        self.time += dt
        self.world.update(dt)
        for side in self.sides:
            side.money += cfg.INCOME * dt
            self._train(side, dt)
        self._update_relics()

    def _start_round(self):
        self.round += 1
        self.phase = "intro"
        self.timer = cfg.INTRO_TIME
        self.time = 0.0
        self.world = World(city.OBSTACLES, city.TERRAIN, self.random)
        self.relics = tuple(Relic(s.team, s.home) for s in self.sides)
        for side in self.sides:
            side.reset()
            forward = self._forward(side)
            for i in range(cfg.START_UNITS):
                for column, kind in enumerate(side.faction.kinds):
                    offset = Vector2(forward * (110 - 45 * column),
                                     (i - (cfg.START_UNITS - 1) / 2) * 45)
                    self._spawn(side, kind, side.home + offset)

    def _forward(self, side):
        """Sentido do campo adversário: 1 para a direita, -1 para a esquerda."""
        return 1 if side.home.x < cfg.WORLD_W / 2 else -1

    def _spawn(self, side, kind, pos):
        unit = self.world.spawn_unit(pos, side.team, kind)
        unit.facing = Vector2(self._forward(side), 0)
        return unit

    def _train(self, side, dt):
        if not side.queue:
            side.progress = 0.0
            return
        side.progress += dt
        if side.progress < side.queue[0].train_time:
            return
        side.progress = 0.0
        kind = side.queue.popleft()
        # Sai pela porta da sede e se junta ao grupo em frente à base.
        door = side.home + Vector2(-190 * self._forward(side), 115)
        unit = self._spawn(side, kind, door)
        spot = side.home + Vector2(
            self._forward(side) * self.random.uniform(70, 150),
            self.random.uniform(-110, 110),
        )
        unit.follow(self.world.nav.find_path(unit.pos, spot))
        self.events.append(("recruited", side.team))

    def _update_relics(self):
        for relic in self.relics:
            if relic.carrier and not relic.carrier.alive:
                relic.release()
                self.events.append(("dropped", relic.team))
            if relic.carrier is None:
                self._touch(relic)
            if relic.carrier:
                relic.pos = Vector2(relic.carrier.pos)
                thief = self.sides[relic.carrier.team]
                if relic.pos.distance_to(thief.home) <= cfg.HOME_RADIUS:
                    self._score(thief)
                    return

    def _touch(self, relic):
        """Quem está mais perto da relíquia a rouba ou a devolve."""
        near = [
            u for u in self.world.units
            if u.pos.distance_to(relic.pos) <= cfg.PICKUP_RANGE
            and u.carrying is None
            and (u.team != relic.team or relic.dropped)
        ]
        if not near:
            return
        unit = min(near, key=lambda u: u.pos.distance_to(relic.pos))
        if unit.team == relic.team:
            relic.send_home()
            self.events.append(("returned", relic.team))
        else:
            relic.carrier = unit
            unit.carrying = relic
            unit.target = None
            self.events.append(("stolen", relic.team))

    def _score(self, side):
        side.wins += 1
        self.winner = side.team
        self.events.append(("scored", side.team))
        if side.wins >= cfg.ROUNDS_TO_WIN:
            self.phase = "over"
        else:
            self.phase = "scored"
            self.timer = cfg.ROUND_PAUSE
