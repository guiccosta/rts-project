"""Tela inicial: escolha da facção."""

import pygame
from pygame import Rect, Vector2

import config as cfg
import pixel_font as font
import scenery
import sprites
import city
from factions import FACTIONS
from terrain import Terrain

CARD_W, CARD_H, GAP = 150, 232, 6
_LEFT = (cfg.VIEW_W - 4 * CARD_W - 3 * GAP) // 2
CARDS = tuple(
    Rect(_LEFT + i * (CARD_W + GAP), 78, CARD_W, CARD_H) for i in range(4)
)


class Menu:
    def __init__(self):
        city_view = scenery.build(Terrain(city.TERRAIN), FACTIONS[:2])
        self._backdrop = city_view.subsurface(
            (200, 40, cfg.VIEW_W, cfg.VIEW_H)).copy()
        self._backdrop.fill((70, 62, 96), special_flags=pygame.BLEND_RGB_MULT)

    def handle_event(self, event):
        """A facção escolhida, ou None."""
        if event.type == pygame.KEYDOWN:
            index = event.key - pygame.K_1
            if 0 <= index < len(FACTIONS):
                return FACTIONS[index]
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for card, faction in zip(CARDS, FACTIONS):
                if card.collidepoint(Vector2(event.pos) // cfg.PIXEL):
                    return faction
        return None

    def draw(self, canvas, mouse_pos, time):
        mouse = Vector2(mouse_pos) // cfg.PIXEL
        canvas.blit(self._backdrop, (0, 0))
        title = pygame.transform.scale_by(
            font.render("ESCOLHA SUA FACÇÃO", cfg.COLOR_MONEY), 3)
        canvas.blit(title, title.get_rect(midtop=(cfg.VIEW_W // 2, 14)))
        font.draw(canvas, "A RIVAL SERÁ SORTEADA ENTRE AS OUTRAS TRÊS",
                  (cfg.VIEW_W // 2, 58), cfg.COLOR_TEXT, "center")
        for i, (card, faction) in enumerate(zip(CARDS, FACTIONS)):
            self._draw_card(canvas, card, faction, i + 1,
                            card.collidepoint(mouse), time)
        font.draw(canvas, "CLIQUE EM UMA CARTA OU USE AS TECLAS 1 A 4",
                  (cfg.VIEW_W // 2, 328), cfg.COLOR_DIM, "center")

    def _draw_card(self, canvas, card, faction, number, hovered, time):
        color = faction.color
        canvas.fill((52, 44, 78) if hovered else cfg.COLOR_PANEL, card)
        pygame.draw.rect(canvas, color, card, 2 if hovered else 1)
        canvas.fill([c * 0.35 for c in color],
                    (card.left + 2, card.top + 2, card.w - 4, 18))
        middle = card.centerx
        font.draw(canvas, faction.name, (middle, card.top + 8), color,
                  "center")
        font.draw(canvas, str(number), (card.left + 7, card.top + 8),
                  cfg.COLOR_DIM)
        step = int(time * 6) % 4 if hovered else 0
        for x, kind in zip((middle - 36, middle + 36), faction.kinds):
            image = pygame.transform.scale_by(
                sprites.unit(kind.look, "down", step), 2)
            canvas.blit(image, image.get_rect(
                midbottom=(x, card.top + 110)))
        y = card.top + 106
        for kind in faction.kinds:
            font.draw(canvas, kind.name, (middle, y), cfg.COLOR_TEXT,
                      "center")
            font.draw(canvas, f"$ {kind.cost}  VIDA {kind.hp}",
                      (middle, y + 11), cfg.COLOR_DIM, "center")
            y += 26
        for line in _wrap(faction.style, card.w - 12):
            font.draw(canvas, line, (middle, y), color, "center")
            y += 11
        relic = sprites.relic(faction.relic)
        canvas.blit(relic, relic.get_rect(center=(middle, card.top + 194)))
        for i, line in enumerate(_wrap(faction.relic_name, card.w - 12)):
            font.draw(canvas, line, (middle, card.top + 207 + i * 11),
                      cfg.COLOR_MONEY, "center")


def _wrap(text, room):
    lines = [""]
    for word in text.split():
        longer = f"{lines[-1]} {word}".strip()
        if font.width(longer) <= room:
            lines[-1] = longer
        else:
            lines.append(word)
    return lines
