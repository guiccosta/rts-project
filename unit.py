"""Unidade: guarda o próprio estado e segue uma fila de destinos."""

from collections import deque

from pygame import Vector2

import config as cfg


class Unit:
    def __init__(self, pos):
        self.pos = Vector2(pos)
        self.facing = Vector2(1, 0)
        self.radius = cfg.UNIT_RADIUS
        self.speed = cfg.UNIT_SPEED
        self.waypoints = deque()
        self._reset_progress()

    @property
    def moving(self):
        return bool(self.waypoints)

    # --- ordens -----------------------------------------------------------
    def move_to(self, target, queue=False):
        """Vai até `target`. Com queue=True, só depois dos destinos atuais."""
        if not queue:
            self.waypoints.clear()
        if not self.waypoints:
            self._reset_progress()
        self.waypoints.append(Vector2(target))

    def stop(self):
        self.waypoints.clear()

    # --- simulação --------------------------------------------------------
    def update(self, dt):
        if not self.waypoints:
            return

        offset = self.waypoints[0] - self.pos
        distance = offset.length()
        step = self.speed * dt

        if distance <= step:
            self.pos = Vector2(self.waypoints[0])
            self._next_waypoint()
            return

        self.facing = offset / distance
        self.pos += self.facing * step

        # Se algo ocupa o destino, desiste em vez de empurrar para sempre.
        if distance < self._best_distance - 1:
            self._best_distance = distance
            self._stuck_for = 0.0
        else:
            self._stuck_for += dt
            if self._stuck_for >= cfg.STUCK_TIME:
                self._next_waypoint()

    def _next_waypoint(self):
        self.waypoints.popleft()
        self._reset_progress()

    def _reset_progress(self):
        self._best_distance = float("inf")
        self._stuck_for = 0.0
