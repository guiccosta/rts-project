"""Ponto de entrada: python main.py"""

import pygame

import config as cfg
from ai import Commander
from camera import Camera
from hud import Hud
from match import Match
from menu import Menu
from player_input import PlayerInput
from renderer import Renderer


class Game:
    """Alterna entre o menu e a partida."""

    def __init__(self, screen):
        self.renderer = Renderer(screen)
        self.menu = Menu()
        self.match = None
        self.time = 0.0

    def start(self, faction):
        self.match = Match(faction)
        self.rival = Commander(self.match, cfg.ENEMY_TEAM)
        self.camera = Camera()
        self.player = PlayerInput(self.match, self.camera)
        self.hud = Hud(self.match, self.camera)
        self._accumulator = 0.0
        self._round = 0

    def handle_event(self, event):
        if self.match is None:
            faction = self.menu.handle_event(event)
            if faction:
                self.start(faction)
            return
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.match = None
                return
            if event.key == pygame.K_RETURN and self.match.phase == "over":
                self.start(self.match.sides[cfg.PLAYER_TEAM].faction)
                return
        if not self.hud.handle_event(event):
            self.player.handle_event(event)

    def update(self, dt, keys):
        self.time += dt
        if self.match is None:
            return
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
        if self.match is None:
            self.menu.draw(canvas, mouse_pos, self.time)
        else:
            self.renderer.draw_match(self.match, self.camera, self.player,
                                     mouse_pos, dt)
            self.hud.draw(canvas, self.renderer.background, self.player,
                          mouse_pos, self.time)
        self.renderer.present()


def main():
    pygame.init()
    screen = pygame.display.set_mode((cfg.SCREEN_W, cfg.SCREEN_H))
    pygame.display.set_caption(cfg.TITLE)
    clock = pygame.time.Clock()
    game = Game(screen)

    while True:
        dt = min(clock.tick(cfg.FPS) / 1000, cfg.MAX_FRAME_TIME)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return
            game.handle_event(event)
        game.update(dt, pygame.key.get_pressed())
        game.draw(pygame.mouse.get_pos(), dt)


if __name__ == "__main__":
    main()
