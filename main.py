"""Ponto de entrada: python main.py"""

import pygame

import config as cfg
import lore
import progress
import title
import tutorial
from ai import Commander
from camera import Camera
from hud import Hud
from match import Match
from menu import BACK, Menu
from player_input import PlayerInput
from renderer import Renderer


class Game:
    """Alterna entre as telas: title, slides, factions e match."""

    def __init__(self, screen):
        self.renderer = Renderer(screen)
        self.title = title.TitleScreen()
        self.menu = Menu()
        self.running = True
        self.time = 0.0
        self.match = None
        self.pause = None  # menu de pausa, se estiver aberto
        self.slides = None
        self.screen = "title"

    # --- troca de telas ---------------------------------------------------
    def _open(self, action):
        if action == title.PLAY:
            if progress.tutorial_seen():
                self.screen = "factions"
            else:  # primeira vez: explica o jogo antes
                self._show_slides(tutorial.slideshow("JOGAR"), "factions")
        elif action == title.LORE:
            self._show_slides(lore.slideshow(), "title")
        elif action == title.TUTORIAL:
            self._show_slides(tutorial.slideshow(), self.screen)
        elif action == title.MAIN_MENU:
            self.match = self.pause = None
            self.screen = "title"
        elif action == title.RESUME:
            self.pause = None
        elif action == title.QUIT:
            self.running = False

    def _show_slides(self, slides, after):
        self.slides, self._after_slides = slides, after
        self.screen = "slides"

    def _close_slides(self):
        if self.slides.slides is tutorial.SLIDES:
            progress.mark_tutorial_seen()
        self.slides = None
        self.screen = self._after_slides

    def start(self, faction):
        self.match = Match(faction)
        self.rival = Commander(self.match, cfg.ENEMY_TEAM)
        self.camera = Camera()
        self.player = PlayerInput(self.match, self.camera)
        self.hud = Hud(self.match, self.camera)
        self.pause = None
        self.screen = "match"
        self._accumulator = 0.0
        self._round = 0

    # --- entrada ----------------------------------------------------------
    def handle_event(self, event):
        if self.screen == "title":
            self._open(self.title.handle_event(event))
        elif self.screen == "slides":
            if self.slides.handle_event(event) == "done":
                self._close_slides()
        elif self.screen == "factions":
            choice = self.menu.handle_event(event)
            if choice is BACK:
                self.screen = "title"
            elif choice:
                self.start(choice)
        elif self.pause:
            self._open(self.pause.handle_event(event))
        else:
            self._handle_match(event)

    def _handle_match(self, event):
        over = self.match.phase == "over"
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                if over:
                    self._open(title.MAIN_MENU)
                else:
                    self.player.cancel_drag()
                    self.hud.cancel_drag()
                    self.pause = title.PauseMenu()
                return
            if event.key == pygame.K_RETURN and over:
                self.start(self.match.sides[cfg.PLAYER_TEAM].faction)
                return
        if not self.hud.handle_event(event):
            self.player.handle_event(event)

    # --- simulação e desenho ----------------------------------------------
    def update(self, dt, keys):
        self.time += dt
        if self.screen == "slides":
            self.slides.update(dt)
        elif self.screen == "match" and not self.pause:
            self._update_match(dt, keys)

    def _update_match(self, dt, keys):
        self.camera.update(dt, keys)
        self._accumulator += dt
        while self._accumulator >= cfg.SIM_DT:
            self.rival.update(cfg.SIM_DT)
            self.match.update(cfg.SIM_DT)
            self._accumulator -= cfg.SIM_DT
        if self.match.round != self._round:  # nova rodada, novo mapa
            self._round = self.match.round
            self.player.clear()
            self.camera.center_on(self.match.sides[cfg.PLAYER_TEAM].home)
        self.player.update()
        self.hud.update(dt)

    def draw(self, mouse_pos, dt):
        canvas = self.renderer.canvas
        if self.screen == "title":
            self.title.draw(canvas, self.time)
        elif self.screen == "slides":
            self.slides.draw(canvas, mouse_pos)
        elif self.screen == "factions":
            self.menu.draw(canvas, mouse_pos, self.time)
        else:
            self.renderer.draw_match(self.match, self.camera, self.player,
                                     mouse_pos, 0 if self.pause else dt)
            self.hud.draw(canvas, self.renderer.background, self.player,
                          mouse_pos, self.renderer.time)
            if self.pause:
                self.pause.draw(canvas)
        self.renderer.present()


def main():
    pygame.init()
    screen = pygame.display.set_mode((cfg.SCREEN_W, cfg.SCREEN_H))
    pygame.display.set_caption(cfg.TITLE)
    clock = pygame.time.Clock()
    game = Game(screen)

    while game.running:
        dt = min(clock.tick(cfg.FPS) / 1000, cfg.MAX_FRAME_TIME)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                game.running = False
            else:
                game.handle_event(event)
        game.update(dt, pygame.key.get_pressed())
        game.draw(pygame.mouse.get_pos(), dt)
    pygame.quit()


if __name__ == "__main__":
    main()
