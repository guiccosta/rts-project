"""Traduz mouse e teclado em seleção e ordens."""

import pygame
from pygame import Rect

import commands
import config as cfg


class PlayerInput:
    def __init__(self, match, camera):
        self.match = match
        self.camera = camera
        self.clear()

    @property
    def world(self):
        return self.match.world  # muda a cada rodada

    def clear(self):
        self.selected = []
        self._drag_start = None  # em coordenadas do mundo

    def handle_event(self, event):
        shift = bool(pygame.key.get_mods() & pygame.KMOD_SHIFT)

        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                self._drag_start = self.camera.to_world(event.pos)
            elif event.button == 3:
                target = self.camera.to_world(event.pos)
                enemy = self.world.unit_at(target, cfg.ENEMY_TEAM)
                loot = self.match.relics[cfg.ENEMY_TEAM]
                if enemy:
                    commands.attack(self.world, self.selected, enemy)
                elif self._is_loot(loot, target) and not shift:
                    commands.fetch(self.world, self.selected, loot)
                else:
                    commands.move(
                        self.world, self.selected, target, queue=shift
                    )

        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if self._drag_start is not None:
                self._finish_selection(event.pos, shift)

        elif event.type == pygame.KEYDOWN and event.key == pygame.K_s:
            commands.stop(self.selected)

    def _is_loot(self, relic, point):
        return (
            relic.carrier is None
            and relic.pos.distance_to(point) <= cfg.PICKUP_RANGE
        )

    def cancel_drag(self):
        self._drag_start = None

    def update(self):
        """Tira da seleção as unidades que morreram."""
        self.selected = [u for u in self.selected if u.alive]

    def selection_box(self, mouse_pos):
        """Caixa de seleção atual no mundo, ou None se não há arrasto."""
        if self._drag_start is None:
            return None
        end = self.camera.to_world(mouse_pos)
        size = end - self._drag_start
        if max(abs(size.x), abs(size.y)) < cfg.DRAG_THRESHOLD:
            return None
        box = Rect(self._drag_start, size)
        box.normalize()
        return box

    def _finish_selection(self, mouse_pos, additive):
        box = self.selection_box(mouse_pos)
        self._drag_start = None

        if box:
            picked = self.world.units_in_rect(box, cfg.PLAYER_TEAM)
            if additive:
                picked = self.selected + [
                    u for u in picked if u not in self.selected
                ]
            self.selected = picked
            return

        point = self.camera.to_world(mouse_pos)
        unit = self.world.unit_at(point, cfg.PLAYER_TEAM)
        if not additive:
            self.selected = [unit] if unit else []
        elif unit in self.selected:
            self.selected.remove(unit)
        elif unit:
            self.selected.append(unit)
