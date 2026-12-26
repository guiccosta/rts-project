"""Painel da partida: placar, dinheiro, recrutamento, minimapa e avisos."""

import pygame
from pygame import Rect, Vector2

import config as cfg
import pixel_font as font
import sprites

MAP = Rect(cfg.VIEW_W - 126, cfg.VIEW_H - 86, 120, 80)
BUTTONS = tuple(Rect(6 + i * 142, cfg.VIEW_H - 40, 138, 34) for i in (0, 1))
KEYS = (pygame.K_q, pygame.K_w)
HELP = "ESQ: SELECIONAR   DIR: MOVER/ATACAR/ROUBAR   SHIFT: SOMAR   " \
       "S: PARAR   SETAS: CÂMERA   ESC: MENU"
NOTICE_TIME = 3.5


class Hud:
    def __init__(self, match, camera):
        self.match = match
        self.camera = camera
        self._dragging_map = False
        self._notice = None  # (texto, cor, segundos restantes)
        self._minimap = None

    # --- entrada ----------------------------------------------------------
    def handle_event(self, event):
        """True se o evento foi do painel e não deve chegar ao mapa."""
        kinds = self.match.sides[cfg.PLAYER_TEAM].faction.kinds
        if event.type == pygame.KEYDOWN and event.key in KEYS:
            self.match.recruit(cfg.PLAYER_TEAM, kinds[KEYS.index(event.key)])
            return True
        if event.type == pygame.MOUSEBUTTONUP and self._dragging_map:
            self._dragging_map = False
            return True
        if event.type == pygame.MOUSEMOTION and self._dragging_map:
            self._look_at(event.pos)
            return True
        if event.type != pygame.MOUSEBUTTONDOWN:
            return False
        point = Vector2(event.pos) // cfg.PIXEL
        for button, kind in zip(BUTTONS, kinds):
            if button.collidepoint(point):
                if event.button == 1:
                    self.match.recruit(cfg.PLAYER_TEAM, kind)
                return True
        if MAP.collidepoint(point):
            if event.button == 1:
                self._dragging_map = True
                self._look_at(event.pos)
            return True
        return False

    def _look_at(self, mouse):
        point = Vector2(mouse) / cfg.PIXEL - MAP.topleft
        self.camera.center_on((point.x * cfg.WORLD_W / MAP.w,
                               point.y * cfg.WORLD_H / MAP.h))

    # --- avisos -----------------------------------------------------------
    def update(self, dt):
        for name, team in self.match.events:
            self._announce(name, team)
        self.match.events.clear()
        if self._notice:
            text, color, left = self._notice
            self._notice = (text, color, left - dt) if left > dt else None

    def _announce(self, name, team):
        mine = team == cfg.PLAYER_TEAM
        texts = {
            "stolen": ("ROUBARAM SUA RELÍQUIA! PEGUE O LADRÃO!",
                       "RELÍQUIA ROUBADA! LEVE-A PARA A SUA BASE!"),
            "dropped": ("SUA RELÍQUIA CAIU! TOQUE NELA PARA DEVOLVER",
                        "O LADRÃO CAIU! PEGUE A RELÍQUIA DE NOVO"),
            "returned": ("SUA RELÍQUIA VOLTOU PARA A BASE",
                         "A RIVAL RECUPEROU A RELÍQUIA DELA"),
        }
        if name in texts:
            bad = mine == (name != "returned")
            color = cfg.COLOR_HP_LOW if bad else cfg.COLOR_HP
            self._notice = (texts[name][0 if mine else 1], color, NOTICE_TIME)

    # --- desenho ----------------------------------------------------------
    def draw(self, canvas, background, player, mouse_pos, time):
        match = self.match
        mouse = Vector2(mouse_pos) // cfg.PIXEL
        side = match.sides[cfg.PLAYER_TEAM]
        self._draw_score(canvas)
        _panel(canvas, Rect(6, 6, 74, 28))
        font.draw(canvas, f"$ {int(side.money)}", (12, 10), cfg.COLOR_MONEY)
        count = len(match.units(cfg.PLAYER_TEAM))
        font.draw(canvas, f"{count}/{cfg.MAX_UNITS} UN.", (12, 22),
                  cfg.COLOR_DIM)
        for i, (button, kind) in enumerate(zip(BUTTONS, side.faction.kinds)):
            self._draw_button(canvas, button, kind, "QW"[i], side,
                              button.collidepoint(mouse))
        self._draw_queue(canvas, side)
        if player.selected:
            font.draw(canvas, f"SELECIONADAS: {len(player.selected)}",
                      (6, BUTTONS[0].top - 24))
        self._draw_map(canvas, background, time)
        if match.round == 1 and match.time < 25 and match.phase == "playing":
            _banner(canvas, 34, [(HELP, cfg.COLOR_TEXT)])
        if self._notice and match.phase == "playing":
            text, color, left = self._notice
            _banner(canvas, 62, [(text, color)])
        self._draw_phase(canvas)

    def _draw_score(self, canvas):
        left, right = self.match.sides
        box = Rect(0, 6, 270, 20)
        box.centerx = cfg.VIEW_W // 2
        _panel(canvas, box)
        middle = box.centerx
        font.draw(canvas, f"RODADA {self.match.round}", (middle, 13),
                  cfg.COLOR_DIM, "center")
        for side, direction in ((left, -1), (right, 1)):
            for i in range(cfg.ROUNDS_TO_WIN):
                pip = Rect(0, 0, 7, 7)
                pip.center = middle + direction * (36 + i * 10), 16
                if i < side.wins:
                    canvas.fill(side.faction.color, pip)
                pygame.draw.rect(canvas, side.faction.color, pip, 1)
            font.draw(canvas, side.faction.name,
                      (middle + direction * 62, 13), side.faction.color,
                      "right" if direction < 0 else "left")

    def _draw_button(self, canvas, box, kind, key, side, hovered):
        ready = self.match.can_recruit(cfg.PLAYER_TEAM, kind)
        edge = side.faction.color if ready else (90, 86, 110)
        _panel(canvas, box, edge, (52, 46, 74) if hovered and ready else None)
        portrait = sprites.unit(kind.look, "down")
        canvas.blit(portrait, (box.left - 2, box.top - 6), (0, 0, 40, 39))
        bright = cfg.COLOR_TEXT if ready else cfg.COLOR_DIM
        words = kind.name.split(" ", 1)
        font.draw(canvas, words[0], (box.left + 40, box.top + 4), bright)
        font.draw(canvas, words[1], (box.left + 40, box.top + 15), bright)
        font.draw(canvas, f"$ {kind.cost}", (box.left + 40, box.top + 25),
                  cfg.COLOR_MONEY if ready else cfg.COLOR_DIM)
        font.draw(canvas, key, (box.right - 5, box.bottom - 11),
                  cfg.COLOR_DIM, "right")

    def _draw_queue(self, canvas, side):
        """Fila de recrutamento, com o progresso do primeiro."""
        top = BUTTONS[0].top - 11
        for i, kind in enumerate(side.queue):
            box = Rect(6 + i * 26, top, 24, 7)
            canvas.fill(cfg.COLOR_PANEL, box)
            if i == 0:
                done = side.progress / kind.train_time
                canvas.fill(side.faction.color,
                            (box.topleft, (round(box.w * done), box.h)))
            pygame.draw.rect(canvas, side.faction.color, box, 1)

    def _draw_map(self, canvas, background, time):
        if self._minimap is None:
            small = pygame.transform.smoothscale(background, MAP.size)
            small.fill((205, 205, 215), special_flags=pygame.BLEND_RGB_MULT)
            self._minimap = small
        canvas.blit(self._minimap, MAP)
        colors = [s.faction.color for s in self.match.sides]

        def spot(pos):
            return (MAP.left + int(pos.x * MAP.w / cfg.WORLD_W),
                    MAP.top + int(pos.y * MAP.h / cfg.WORLD_H))

        for unit in self.match.world.units:
            x, y = spot(unit.pos)
            canvas.fill(colors[unit.team], (x - 1, y - 1, 2, 2))
        for relic in self.match.relics:
            if relic.is_home or int(time * 5) % 2:
                x, y = spot(relic.pos)
                canvas.fill(sprites.OUTLINE, (x - 3, y - 3, 6, 6))
                canvas.fill((255, 255, 255), (x - 2, y - 2, 4, 4))
                canvas.fill(colors[relic.team], (x - 1, y - 1, 2, 2))
        view = Rect(spot(self.camera.pos),
                    (cfg.SCREEN_W * MAP.w // cfg.WORLD_W,
                     cfg.SCREEN_H * MAP.h // cfg.WORLD_H))
        pygame.draw.rect(canvas, cfg.COLOR_TEXT, view.clip(MAP), 1)
        pygame.draw.rect(canvas, colors[0], MAP.inflate(4, 4), 2)

    def _draw_phase(self, canvas):
        match = self.match
        mine, rival = (s.faction for s in match.sides)
        if match.phase == "intro":
            _banner(canvas, 232, [
                (f"RODADA {match.round}", cfg.COLOR_TEXT),
                (f"{mine.name} CONTRA {rival.name}", rival.color),
                (f"ROUBE: {rival.relic_name}", cfg.COLOR_MONEY),
            ])
        elif match.phase == "scored":
            won = match.winner == cfg.PLAYER_TEAM
            loot = (rival if won else mine).relic_name
            _banner(canvas, 130, [
                ("RODADA VENCIDA!" if won else "RODADA PERDIDA",
                 cfg.COLOR_HP if won else cfg.COLOR_HP_LOW),
                (f"{loot} MUDOU DE DONO", cfg.COLOR_TEXT),
            ])
        elif match.phase == "over":
            won = match.winner == cfg.PLAYER_TEAM
            faction = match.sides[match.winner].faction
            score = " X ".join(str(s.wins) for s in match.sides)
            _banner(canvas, 118, [
                ("VITÓRIA!" if won else "DERROTA",
                 cfg.COLOR_HP if won else cfg.COLOR_HP_LOW),
                (f"{faction.name} DOMINA O QUARTEIRÃO - {score}",
                 faction.color),
                (faction.motto, cfg.COLOR_TEXT),
                ("ENTER: JOGAR DE NOVO   ESC: MENU", cfg.COLOR_DIM),
            ])


def _panel(canvas, box, edge=(90, 86, 110), fill=None):
    canvas.fill(fill or cfg.COLOR_PANEL, box)
    pygame.draw.rect(canvas, edge, box, 1)


def _banner(canvas, top, lines):
    """Faixa central com uma ou mais linhas de texto."""
    height = len(lines) * 15 + 9
    shade = pygame.Surface((cfg.VIEW_W, height), pygame.SRCALPHA)
    shade.fill((*cfg.COLOR_PANEL, 215))
    canvas.blit(shade, (0, top))
    for i, (text, color) in enumerate(lines):
        font.draw(canvas, text, (cfg.VIEW_W // 2, top + 9 + i * 15), color,
                  "center")
