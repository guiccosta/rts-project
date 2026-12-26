"""Apresentação em quadros: uma cena animada e um texto que se escreve."""

from dataclasses import dataclass
from typing import Callable

import pygame
from pygame import Rect

import config as cfg
import pixel_font as font
import ui

TEXT_SPEED = 60   # letras por segundo
FADE_TIME = 0.35
SCENE = Rect(0, 0, cfg.VIEW_W, 240)
TEXT = Rect(0, 240, cfg.VIEW_W, cfg.VIEW_H - 240)
LINE = 13
_NEXT_KEYS = (pygame.K_RIGHT, pygame.K_SPACE, pygame.K_RETURN,
              pygame.K_KP_ENTER)


@dataclass(frozen=True)
class Slide:
    title: str
    text: str
    scene: Callable  # desenha em (tela, segundos desde o começo do quadro)
    color: tuple = cfg.COLOR_MONEY


class Slideshow:
    """`last_label` é o texto do botão que encerra a apresentação."""

    def __init__(self, slides, last_label="CONCLUIR", skip_label="PULAR"):
        self.slides = slides
        self.last_label = last_label
        self.skip_label = skip_label
        self.index = 0
        self.time = 0.0
        self._typed = 0.0
        y = cfg.VIEW_H - 22
        self._back = Rect(12, y, 76, 16)
        self._skip = Rect(cfg.VIEW_W // 2 - 38, y, 76, 16)
        self._next = Rect(cfg.VIEW_W - 100, y, 88, 16)

    @property
    def slide(self):
        return self.slides[self.index]

    @property
    def _written(self):
        return self._typed >= len(self.slide.text)

    def handle_event(self, event):
        """"done" quando a apresentação termina ou é pulada."""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                return "done"
            if event.key == pygame.K_LEFT:
                self._go(-1)
            elif event.key in _NEXT_KEYS:
                return self._advance()
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            point = ui.to_canvas(event.pos)
            if self._skip.collidepoint(point):
                return "done"
            if self._back.collidepoint(point):
                self._go(-1)
            else:
                return self._advance()
        return None

    def _advance(self):
        """O primeiro clique completa o texto; o segundo passa adiante."""
        if not self._written:
            self._typed = len(self.slide.text)
        elif self.index == len(self.slides) - 1:
            return "done"
        else:
            self._go(1)
        return None

    def _go(self, step):
        index = min(max(self.index + step, 0), len(self.slides) - 1)
        if index != self.index:
            self.index = index
            self.time = self._typed = 0.0

    def update(self, dt):
        self.time += dt
        if self.time > FADE_TIME:
            self._typed += TEXT_SPEED * dt

    def draw(self, canvas, mouse_pos):
        slide = self.slide
        canvas.set_clip(SCENE)
        slide.scene(canvas, self.time)
        if self.time < FADE_TIME:
            ui.shade(canvas, SCENE, round(255 * (1 - self.time / FADE_TIME)),
                     (12, 8, 24))
        canvas.set_clip(None)

        canvas.fill(cfg.COLOR_PANEL, TEXT)
        canvas.fill(slide.color, (TEXT.topleft, (TEXT.w, 2)))
        font.draw(canvas, slide.title, (20, TEXT.top + 12), slide.color)
        font.draw(canvas, f"{self.index + 1}/{len(self.slides)}",
                  (cfg.VIEW_W - 20, TEXT.top + 12), cfg.COLOR_DIM, "right")
        left = int(self._typed)
        for i, line in enumerate(ui.wrap(slide.text, cfg.VIEW_W - 40)):
            font.draw(canvas, line[:max(0, left)],
                      (20, TEXT.top + 30 + i * LINE))
            left -= len(line) + 1

        mouse = ui.to_canvas(mouse_pos)
        last = self.index == len(self.slides) - 1
        buttons = [(self._next, self.last_label if last else "AVANÇAR")]
        if self.index:
            buttons.append((self._back, "VOLTAR"))
        if not last:
            buttons.append((self._skip, self.skip_label))
        for box, text in buttons:
            over = box.collidepoint(mouse)
            main = box is self._next and self._written
            ui.panel(canvas, box, slide.color if over or main else ui.EDGE,
                     ui.HOVER if over else None)
            font.draw(canvas, text, (box.centerx, box.top + 5),
                      cfg.COLOR_TEXT, "center")
