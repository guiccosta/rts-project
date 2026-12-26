"""Unidade: guarda o próprio estado e segue uma fila de caminhos."""

from collections import deque

from pygame import Vector2

import config as cfg


class Unit:
    def __init__(self, pos):
        self.pos = Vector2(pos)
        self.facing = Vector2(1, 0)
        self.radius = cfg.UNIT_RADIUS
        self.speed = cfg.UNIT_SPEED
        # Cada trecho é a lista de pontos até um destino dado pelo jogador.
        self.legs = deque()
        self._replans = 0
        # Vaga da última ordem concluída; None se não há para onde voltar.
        self._home = None
        self._away_for = 0.0
        self._returns = 0
        self._reset_progress()

    @property
    def moving(self):
        return bool(self.legs)

    @property
    def destination(self):
        """Último destino da fila, ou a posição atual se está parada."""
        return self.legs[-1][-1] if self.legs else self.pos

    @property
    def route(self):
        """Todos os pontos que faltam percorrer."""
        return [point for leg in self.legs for point in leg]

    # --- ordens -----------------------------------------------------------
    def follow(self, path, queue=False):
        """Segue `path`. Com queue=True, só depois dos destinos atuais."""
        if not queue:
            self.stop()
        if path:
            self.legs.append(deque(path))

    def stop(self):
        self.legs.clear()
        self._home = None
        self._returns = 0
        self._replans = 0
        self._reset_progress()

    # --- simulação --------------------------------------------------------
    def update(self, dt, nav):
        if not self.legs:
            self._return_home(dt, nav)
            return

        leg = self.legs[0]
        offset = leg[0] - self.pos
        distance = offset.length()
        step = self.speed * dt

        # Pontos intermediários só orientam a curva: basta passar perto.
        if len(leg) > 1 and distance <= self.radius:
            leg.popleft()
            self._reset_progress()
            return
        if distance <= step:
            self.pos = Vector2(leg[0])
            self._home = Vector2(leg[0])
            self._next_leg()
            return

        self.facing = offset / distance
        self.pos += self.facing * step

        if distance < self._best_distance - 1:
            self._best_distance = distance
            self._stuck_for = 0.0
        else:
            self._stuck_for += dt
            if self._stuck_for >= cfg.STUCK_TIME:
                self._handle_stuck(nav)

    def _handle_stuck(self, nav):
        """Desiste de um destino ocupado; se foi desviada, refaz o caminho."""
        leg = self.legs[0]
        occupied = len(leg) == 1 and nav.line_clear(self.pos, leg[0])
        if occupied or self._replans >= cfg.MAX_REPLANS:
            # Tenta de novo depois, quando o caminho pode ter sido liberado.
            self._home = Vector2(leg[-1])
            self._next_leg()
            return
        self._replans += 1
        self.legs[0] = deque(nav.find_path(self.pos, leg[-1]))
        self._reset_progress()

    def _return_home(self, dt, nav):
        """Volta à vaga depois de abrir passagem para outra unidade."""
        if self._home is None or self._returns >= cfg.MAX_RETURNS:
            return
        if self.pos.distance_to(self._home) <= 2:
            self._away_for = 0.0
            return
        self._away_for += dt
        if self._away_for >= cfg.RETURN_DELAY:
            self._away_for = 0.0
            self._returns += 1
            self.legs.append(deque(nav.find_path(self.pos, self._home)))

    def _next_leg(self):
        self.legs.popleft()
        self._replans = 0
        self._reset_progress()

    def _reset_progress(self):
        self._best_distance = float("inf")
        self._stuck_for = 0.0
