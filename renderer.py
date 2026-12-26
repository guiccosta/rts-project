"""Desenho da partida em pixel art. Só lê o estado do jogo, nunca o altera.

Tudo é desenhado em uma tela pequena, ampliada por `config.PIXEL` no fim.
"""

import math
from weakref import WeakKeyDictionary

import pygame
from pygame import Vector2

import config as cfg
import scenery
import sprites
from effects import Effects

STEP_LENGTH = 11     # px andados a cada quadro da caminhada
STRIKE_TIME = 0.2    # duração do golpe na animação
WINDUP_TIME = 0.18


class Renderer:
    def __init__(self, screen):
        self.screen = screen
        self.canvas = pygame.Surface((cfg.VIEW_W, cfg.VIEW_H))
        self.effects = Effects()
        self.time = 0.0
        self._match = None
        self._world = None
        self._motion = WeakKeyDictionary()  # unidade: [posição, px, direção]

    def present(self):
        """Amplia o desenho para a janela, sem suavizar os pixels."""
        pygame.transform.scale(self.canvas, self.screen.get_size(),
                               self.screen)
        pygame.display.flip()

    def draw_match(self, match, camera, player, mouse_pos, dt):
        self.time += dt
        if match is not self._match:
            self._match = match
            self.background = scenery.build(
                match.world.terrain, [s.faction for s in match.sides]
            )
        if match.world is not self._world:
            self._world = match.world
            self.effects.clear()
        self.effects.update(match.world, dt)

        corner = (int(camera.pos.x) // cfg.PIXEL, int(camera.pos.y) // cfg.PIXEL)

        def to_view(point):
            return Vector2(int(point[0]) // cfg.PIXEL - corner[0],
                           int(point[1]) // cfg.PIXEL - corner[1])

        self.canvas.blit(self.background, (0, 0), (corner, (cfg.VIEW_W,
                                                            cfg.VIEW_H)))
        colors = [s.faction.color for s in match.sides]
        selected = set(player.selected)
        for unit in selected:
            self._draw_path(unit, to_view)
        self.effects.draw_fallen(self.canvas, to_view)

        view = self.canvas.get_rect().inflate(60, 80)
        visible = [u for u in match.world.units
                   if view.collidepoint(to_view(u.pos))]
        targets = {u.target for u in selected if u.target}
        for unit in visible:
            self._draw_ring(to_view(unit.pos), colors[unit.team],
                            unit in selected, unit in targets)
        things = [(u.pos.y, 0, u) for u in visible]
        things += [(r.pos.y, 1, r) for r in match.relics if not r.carrier]
        things.sort(key=lambda t: t[:2])
        for _, is_relic, thing in things:
            if is_relic:
                self._draw_relic(match, thing, to_view(thing.pos))
            else:
                self._draw_unit(match, thing, to_view(thing.pos))
        self.effects.draw(self.canvas, to_view)
        for unit in visible:
            if unit.hp < unit.kind.hp or unit in selected:
                self._draw_health(unit, to_view(unit.pos))

        box = player.selection_box(mouse_pos)
        if box:
            start = to_view(box.topleft)
            size = box.w // cfg.PIXEL, box.h // cfg.PIXEL
            pygame.draw.rect(self.canvas, cfg.COLOR_SELECTED, (start, size), 1)

    # --- peças ------------------------------------------------------------
    def _draw_path(self, unit, to_view):
        if not unit.moving or unit.target:
            return
        points = [to_view(p) for p in (unit.pos, *unit.route)]
        march = int(self.time * 14) % 8  # pontos que andam até o destino
        for a, b in zip(points, points[1:]):
            length = a.distance_to(b)
            for i in range(march, int(length), 8):
                self.canvas.fill(cfg.COLOR_SELECTED, (a.lerp(b, i / length),
                                                      (1, 1)))
        for leg in unit.legs:
            x, y = to_view(leg[-1])
            for dx, dy in ((-3, -3), (2, -3), (-3, 2), (2, 2)):
                self.canvas.fill(cfg.COLOR_SELECTED, (x + dx, y + dy, 2, 2))

    def _draw_ring(self, foot, color, selected, targeted):
        area = pygame.Rect(0, 0, 18, 9)
        area.center = foot + (0, 1)
        pygame.draw.ellipse(self.canvas, (34, 30, 48), area.inflate(2, 2))
        pygame.draw.ellipse(self.canvas, [c * 0.7 for c in color], area)
        if selected or targeted:
            mark = cfg.COLOR_SELECTED if selected else cfg.COLOR_TARGET
            pygame.draw.ellipse(self.canvas, mark, area.inflate(4, 3), 1)

    def _draw_unit(self, match, unit, foot):
        facing, step = self._animate(unit)
        elapsed = unit.kind.cooldown - unit.cooldown
        if unit.striking and elapsed < STRIKE_TIME:
            pose = "strike"
        elif unit.striking and (not unit.kind.melee
                                or unit.cooldown < WINDUP_TIME):
            pose = "windup"
        else:
            pose = "idle"
        corner = foot - sprites.FOOT + (0, 1)
        self.canvas.blit(sprites.unit(unit.kind.look, facing, step, pose),
                         corner)
        if self.effects.is_hurt(unit):
            self.canvas.blit(sprites.flash(unit.kind.look, facing, step, pose),
                             corner)
        if unit.carrying:
            self._draw_relic(match, unit.carrying, foot - (0, 24))

    def _animate(self, unit):
        """Direção do desenho e quadro da caminhada."""
        motion = self._motion.setdefault(unit, [Vector2(unit.pos), 0.0, None])
        if unit.moving:
            motion[1] += min(20, unit.pos.distance_to(motion[0]))
        else:
            motion[1] = 0.0
        motion[0] = Vector2(unit.pos)
        x, y = unit.facing
        # Na diagonal, mantém a direção anterior em vez de ficar alternando.
        sideways = motion[2] in ("left", "right")
        margin = 1.35 if sideways else 0.75
        if abs(x) * margin >= abs(y):
            motion[2] = "right" if x >= 0 else "left"
        else:
            motion[2] = "down" if y >= 0 else "up"
        return motion[2], int(motion[1] / STEP_LENGTH) % 4

    def _draw_relic(self, match, relic, spot):
        faction = match.sides[relic.team].faction
        image = sprites.relic(faction.relic)
        bob = round(math.sin(self.time * 4) * 1.5)
        rect = image.get_rect(midbottom=spot + (0, bob - 3))
        if not relic.is_home:  # brilho para achar a relíquia longe de casa
            pulse = 11 + int(self.time * 6) % 4
            pygame.draw.circle(self.canvas, faction.color, rect.center,
                               pulse, 1)
        self.canvas.blit(image, rect)

    def _draw_health(self, unit, foot):
        ratio = max(0.0, unit.hp / unit.kind.hp)
        bar = pygame.Rect(foot.x - 7, foot.y + 7, 14, 2)
        self.canvas.fill(cfg.COLOR_HP_BACK, bar.inflate(2, 2))
        color = cfg.COLOR_HP if ratio > 0.35 else cfg.COLOR_HP_LOW
        self.canvas.fill(color, (bar.topleft, (max(1, round(14 * ratio)), 2)))
