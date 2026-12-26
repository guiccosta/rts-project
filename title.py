"""Tela inicial e menu de pausa."""

import pygame

import config as cfg
import lore
import pixel_font as font
import stage
import ui

PLAY, LORE, TUTORIAL, QUIT = "play", "lore", "tutorial", "quit"
SKY_SPACE = 92  # linhas de céu acima da cidade
RESUME, MAIN_MENU = "resume", "main_menu"


class TitleScreen:
    def __init__(self):
        self.buttons = ui.ButtonList((
            (PLAY, "JOGAR"), (LORE, "ENTENDA A LORE"),
            (TUTORIAL, "TUTORIAL"), (QUIT, "FECHAR O JOGO"),
        ), cfg.VIEW_W // 2, 112)

    def handle_event(self, event):
        return self.buttons.handle_event(event)

    def draw(self, canvas, time):
        # A rua fica mais embaixo que nos quadros da lore; sobra céu no alto.
        canvas.fill(stage.SKY[0])
        street = canvas.subsurface((0, SKY_SPACE, cfg.VIEW_W,
                                    cfg.VIEW_H - SKY_SPACE))
        stage.street(street, time)
        lore.passersby(street, time)
        name = font.render(cfg.TITLE, cfg.COLOR_MONEY)
        back = font.render(cfg.TITLE, (120, 40, 90))
        for image, offset in ((back, 3), (name, 0)):
            image = pygame.transform.scale_by(image, 4)
            canvas.blit(image, image.get_rect(
                midtop=(cfg.VIEW_W // 2 + offset, 30 + offset)))
        self.buttons.draw(canvas)
        font.draw(canvas, "MOUSE, OU SETAS E ENTER",
                  (cfg.VIEW_W // 2, cfg.VIEW_H - 14), cfg.COLOR_TEXT,
                  "center")


class PauseMenu:
    def __init__(self):
        self.buttons = ui.ButtonList((
            (RESUME, "CONTINUAR"), (TUTORIAL, "TUTORIAL"),
            (MAIN_MENU, "VOLTAR PARA O MENU PRINCIPAL"),
        ), cfg.VIEW_W // 2, 142, 200)

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            return RESUME
        return self.buttons.handle_event(event)

    def draw(self, canvas):
        ui.shade(canvas, canvas.get_rect(), 130, (12, 8, 24))
        box = pygame.Rect(0, 104, 232, 132)
        box.centerx = cfg.VIEW_W // 2
        ui.panel(canvas, box, cfg.COLOR_MONEY)
        title = pygame.transform.scale_by(
            font.render("PAUSA", cfg.COLOR_MONEY), 2)
        canvas.blit(title, title.get_rect(midtop=(box.centerx, 108)))
        self.buttons.draw(canvas)
