"""Desenho. Só lê o estado do jogo, nunca o altera."""

import pygame

import config as cfg

HELP = (
    "Esq.: selecionar (arraste = caixa)   Dir.: mover / atacar   "
    "Shift: somar seleção / enfileirar destino   S: parar   Setas: câmera"
)


class Renderer:
    def __init__(self, screen):
        self.screen = screen
        self.font = pygame.font.Font(None, 22)

    def draw(self, world, camera, player, mouse_pos):
        self.screen.fill(cfg.COLOR_LEVELS[0])
        self._draw_ground(camera)
        self._draw_terrain(world.terrain, camera)
        self._draw_obstacles(world, camera)
        for unit in player.selected:
            self._draw_path(unit, camera)
        for unit in world.units:
            self._draw_unit(unit, camera, unit in player.selected)
        for target in {u.target for u in player.selected if u.target}:
            pygame.draw.circle(self.screen, cfg.COLOR_TARGET,
                               camera.to_screen(target.pos),
                               target.radius + 4, 2)
        for strike in world.strikes:
            pygame.draw.line(self.screen, cfg.COLOR_STRIKES[strike.team],
                             camera.to_screen(strike.start),
                             camera.to_screen(strike.end), strike.width)
        for unit in world.units:
            if unit.hp < unit.kind.hp:
                self._draw_health(unit, camera)

        box = player.selection_box(mouse_pos)
        if box:
            box.topleft = camera.to_screen(box.topleft)
            pygame.draw.rect(self.screen, cfg.COLOR_SELECTED, box, 1)

        self._text(HELP, (12, 10))
        self._text(f"Selecionadas: {len(player.selected)}", (12, 32))
        pygame.display.flip()

    def _draw_ground(self, camera):
        for x in range(0, cfg.WORLD_W + 1, cfg.GRID_SIZE):
            pygame.draw.line(self.screen, cfg.COLOR_GRID,
                             camera.to_screen((x, 0)),
                             camera.to_screen((x, cfg.WORLD_H)))
        for y in range(0, cfg.WORLD_H + 1, cfg.GRID_SIZE):
            pygame.draw.line(self.screen, cfg.COLOR_GRID,
                             camera.to_screen((0, y)),
                             camera.to_screen((cfg.WORLD_W, y)))
        border = pygame.Rect(camera.to_screen((0, 0)),
                             (cfg.WORLD_W, cfg.WORLD_H))
        pygame.draw.rect(self.screen, cfg.COLOR_BORDER, border, 3)

    def _draw_terrain(self, terrain, camera):
        for area, level in terrain.areas:
            rect = pygame.Rect(camera.to_screen(area.topleft), area.size)
            pygame.draw.rect(self.screen, cfg.COLOR_LEVELS[level], rect)
        for a, b in terrain.cliffs:
            pygame.draw.line(self.screen, cfg.COLOR_CLIFF,
                             camera.to_screen(a), camera.to_screen(b), 5)

    def _draw_obstacles(self, world, camera):
        for obstacle in world.obstacles:
            rect = pygame.Rect(camera.to_screen(obstacle.topleft),
                               obstacle.size)
            pygame.draw.rect(self.screen, cfg.COLOR_OBSTACLE, rect)
            pygame.draw.rect(self.screen, cfg.COLOR_OBSTACLE_EDGE, rect, 2)

    def _draw_path(self, unit, camera):
        if not unit.moving:
            return
        points = [camera.to_screen(p) for p in (unit.pos, *unit.route)]
        pygame.draw.lines(self.screen, cfg.COLOR_PATH, False, points)
        for point in points[1:]:
            pygame.draw.circle(self.screen, cfg.COLOR_PATH, point, 4)

    def _draw_unit(self, unit, camera, selected):
        center = camera.to_screen(unit.pos)
        color = [c * unit.kind.shade for c in cfg.COLOR_TEAMS[unit.team]]
        pygame.draw.circle(self.screen, color, center, unit.radius)
        pygame.draw.line(self.screen, cfg.COLOR_UNIT_DIR, center,
                         center + unit.facing * unit.radius, 3)
        if selected:
            pygame.draw.circle(self.screen, cfg.COLOR_SELECTED, center,
                               unit.radius + 4, 2)

    def _draw_health(self, unit, camera):
        ratio = unit.hp / unit.kind.hp
        bar = pygame.Rect(0, 0, unit.radius * 2, 5)
        bar.midbottom = camera.to_screen(unit.pos) - (0, unit.radius + 5)
        color = cfg.COLOR_HP if ratio > 0.35 else cfg.COLOR_HP_LOW
        pygame.draw.rect(self.screen, cfg.COLOR_HP_BACK, bar)
        bar.width = max(1, round(bar.width * ratio))
        pygame.draw.rect(self.screen, color, bar)

    def _text(self, text, pos):
        self.screen.blit(self.font.render(text, True, cfg.COLOR_TEXT), pos)
