"""Ponto de entrada: python main.py"""

import pygame

import config as cfg
from camera import Camera
from player_input import PlayerInput
from renderer import Renderer
from unit_types import MELEE, RANGED
from world import World


# Obstáculos do mapa: (x, y, largura, altura)
OBSTACLES = [(200, 520, 240, 60)]

# Relevos do mapa: (x, y, largura, altura, nível). Uma área alta só é
# acessível a partir do nível logo abaixo; as outras bordas são penhascos.
TERRAIN = [
    (600, 140, 560, 440, 1),
    (700, 140, 460, 340, 2),
    (860, 140, 300, 220, 3),
]


def create_world():
    world = World(OBSTACLES, TERRAIN)
    for row in range(3):
        for col in range(4):
            world.spawn_unit(
                (300 + col * 50, 280 + row * 50),
                kind=MELEE if col >= 2 else RANGED,  # na frente do grupo
            )
    for row in range(4):
        for col in range(2):
            world.spawn_unit(
                (800 + col * 150, 180 + row * 45), cfg.ENEMY_TEAM,
                kind=MELEE if col == 0 else RANGED,
            )
    return world


def main():
    pygame.init()
    screen = pygame.display.set_mode((cfg.SCREEN_W, cfg.SCREEN_H))
    pygame.display.set_caption(cfg.TITLE)
    clock = pygame.time.Clock()

    world = create_world()
    camera = Camera()
    player = PlayerInput(world, camera)
    renderer = Renderer(screen)

    accumulator = 0.0
    running = True
    while running:
        frame_time = min(clock.tick(cfg.FPS) / 1000, cfg.MAX_FRAME_TIME)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            else:
                player.handle_event(event)

        camera.update(frame_time, pygame.key.get_pressed())

        accumulator += frame_time
        while accumulator >= cfg.SIM_DT:
            world.update(cfg.SIM_DT)
            accumulator -= cfg.SIM_DT
        player.update()

        renderer.draw(world, camera, player, pygame.mouse.get_pos())

    pygame.quit()


if __name__ == "__main__":
    main()
