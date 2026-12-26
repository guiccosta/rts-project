"""Peças comuns às telas: painéis, botões e texto em várias linhas."""

import pygame
from pygame import Rect, Vector2

import config as cfg
import pixel_font as font

EDGE = (90, 86, 110)
HOVER = (58, 50, 86)


def panel(canvas, box, edge=EDGE, fill=None):
    canvas.fill(fill or cfg.COLOR_PANEL, box)
    pygame.draw.rect(canvas, edge, box, 1)


def shade(canvas, box, alpha=215, color=cfg.COLOR_PANEL):
    """Escurece uma área, deixando ver o que está atrás."""
    veil = pygame.Surface(box.size, pygame.SRCALPHA)
    veil.fill((*color, alpha))
    canvas.blit(veil, box)


def wrap(text, room):
    """Quebra o texto em linhas de até `room` pixels."""
    lines = [""]
    for word in text.split():
        longer = f"{lines[-1]} {word}".strip()
        if font.width(longer) <= room:
            lines[-1] = longer
        else:
            lines.append(word)
    return lines


def to_canvas(mouse_pos):
    return Vector2(mouse_pos) // cfg.PIXEL


class ButtonList:
    """Botões em coluna, com mouse ou teclado (setas e Enter)."""

    def __init__(self, options, center_x, top, width=170, height=22, gap=6):
        self.options = options  # (ação, texto)
        self.boxes = [
            Rect(center_x - width // 2, top + i * (height + gap),
                 width, height)
            for i in range(len(options))
        ]
        self.focus = 0

    def handle_event(self, event):
        """A ação escolhida, ou None."""
        if event.type == pygame.MOUSEMOTION:
            self.focus = self._at(event.pos, self.focus)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            index = self._at(event.pos, None)
            if index is not None:
                return self.options[index][0]
        elif event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_UP, pygame.K_DOWN):
                move = 1 if event.key == pygame.K_DOWN else -1
                self.focus = (self.focus + move) % len(self.options)
            elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                return self.options[self.focus][0]
        return None

    def _at(self, mouse_pos, default):
        point = to_canvas(mouse_pos)
        for i, box in enumerate(self.boxes):
            if box.collidepoint(point):
                return i
        return default

    def draw(self, canvas):
        for i, (box, (_, text)) in enumerate(zip(self.boxes, self.options)):
            active = i == self.focus
            panel(canvas, box, cfg.COLOR_MONEY if active else EDGE,
                  HOVER if active else None)
            font.draw(canvas, text, (box.centerx, box.centery - 3),
                      cfg.COLOR_MONEY if active else cfg.COLOR_TEXT, "center")
