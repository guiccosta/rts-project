"""O quarteirão: prédios, carros, lajes e bases.

Só a metade esquerda é descrita; a direita é o reflexo dela, para que
nenhum lado tenha vantagem.
"""

import config as cfg


def _mirror(x, y, w, h, *rest):
    return (cfg.WORLD_W - x - w, y, w, h, *rest)


def _both(items):
    return [side for item in items for side in (item, _mirror(*item))]


# Sede de cada equipe (x, y, largura, altura): jogador à esquerda.
HEADQUARTERS = _both([(60, 670, 200, 220)])

# Onde a relíquia fica guardada, e para onde a roubada deve ser levada.
HOMES = ((350, 800), (cfg.WORLD_W - 350, 800))

# Prédios comuns, com o letreiro da fachada.
BUILDINGS = [
    *zip(_both([(460, 170, 280, 220)]), ("PASTELARIA", "LAN HOUSE")),
    *zip(_both([(800, 170, 160, 220)]), ("XEROX", "CHAVEIRO")),
    *zip(_both([(460, 1200, 280, 220)]), ("COMPRO OURO", "HOTEL")),
    *zip(_both([(800, 1200, 160, 220)]), ("BAR", "DENTISTA")),
    *zip(_both([(600, 690, 120, 220)]), ("24 HORAS", "PENHORES")),
    ((1080, 130, 240, 190), "KARAOKE"),
    ((1080, 1280, 240, 190), "CARTÓRIO"),
]

# Carros estacionados.
CARS = _both([(420, 520, 100, 44), (900, 470, 100, 44), (850, 1090, 100, 44),
              (400, 1060, 100, 44)])

OBSTACLES = [*HEADQUARTERS, *(rect for rect, _ in BUILDINGS), *CARS]

# Lajes no centro: (x, y, largura, altura, nível). Uma área alta só é
# acessível a partir do nível logo abaixo; as outras bordas são quedas.
TERRAIN = [
    (880, 610, 640, 380, 1),
    (980, 610, 440, 380, 2),
    (1090, 610, 220, 380, 3),
]
