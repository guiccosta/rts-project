"""Tutorial: cada quadro mostra uma mecânica em uma pequena encenação."""

from functools import lru_cache

import pygame
from pygame import Rect, Vector2

import city
import config as cfg
import hud
import pixel_font as font
import scenery
import sprites
import stage
import ui
from factions import GALERIA, POLICIA
from slides import Slide, Slideshow
from terrain import Terrain

MINE, RIVAL = GALERIA, POLICIA
MELEE, RANGED = (kind.look for kind in MINE.kinds)
FOE_MELEE, FOE_RANGED = (kind.look for kind in RIVAL.kinds)
# Posições na escala do desenho, em pixels do mapa.
HOME, FOE_HOME = (Vector2(home) / cfg.PIXEL for home in city.HOMES)
LEFT_VIEW = Vector2(0, 280)
RIGHT_VIEW = Vector2(cfg.WORLD_W / cfg.PIXEL - cfg.VIEW_W, 280)
CENTER_VIEW = Vector2(280, 288)


def slideshow(last_label="CONCLUIR"):
    return Slideshow(SLIDES, last_label)


@lru_cache(maxsize=None)
def _map():
    return scenery.build(Terrain(city.TERRAIN), (MINE, RIVAL))


class _Scene:
    """Encenação sobre o mapa do jogo; as posições são do mapa."""

    def __init__(self, canvas, t, view):
        self.canvas, self.t, self.view = canvas, t, Vector2(view)
        canvas.blit(_map(), (0, 0), (view, (cfg.VIEW_W, 240)))
        self._actors = []

    def relic(self, faction, pos):
        spot = Vector2(pos) - self.view - (0, 10)
        stage.relic(self.canvas, faction.relic, spot, self.t)

    def actor(self, look, keys, faction, selected=False, pose="idle",
              facing=None, carrying=None):
        """`keys`: uma posição fixa ou uma lista de (tempo, posição)."""
        if not isinstance(keys, list):
            keys = [(0, keys)]
        pos, heading, walking = stage.along(self.t, keys)
        self._actors.append((pos.y, pos, look, facing or heading, walking,
                             pose, faction, selected, carrying))
        return pos

    def draw_actors(self):
        for (_, pos, look, facing, walking, pose, faction, selected,
             carrying) in sorted(self._actors, key=lambda a: a[0]):
            spot = pos - self.view
            stage.actor(self.canvas, look, spot, facing, walking, self.t,
                        pose, faction.color, selected)
            if carrying:
                stage.relic(self.canvas, carrying.relic, spot - (0, 31),
                            self.t)
                pygame.draw.circle(self.canvas, carrying.color,
                                   spot - (0, 31), 12 + int(self.t * 6) % 4, 1)

    def cursor(self, keys, clicks=()):
        """`clicks`: (tempo, botão)."""
        pos, _, _ = stage.along(self.t, keys)
        pressed = next((button for at, button in clicks
                        if at <= self.t < at + 0.35), None)
        stage.cursor(self.canvas, pos - self.view, pressed)

    def hit(self, start, end, period=0.8, offset=0.0, color=(255, 240, 200)):
        """Pedra que voa de `start` a `end` a cada `period` segundos."""
        phase = (self.t + offset) % period / 0.25
        if phase < 1:
            a = Vector2(start) - self.view - (0, 9)
            b = Vector2(end) - self.view - (0, 9)
            self.canvas.fill(color, (a.lerp(b, phase), (3, 3)))

    def health(self, pos, ratio):
        x, y = Vector2(pos) - self.view
        self.canvas.fill(cfg.COLOR_HP_BACK, (x - 8, y + 6, 16, 4))
        self.canvas.fill(cfg.COLOR_HP if ratio > 0.35 else cfg.COLOR_HP_LOW,
                         (x - 7, y + 7, round(14 * max(0, ratio)), 2))

    def label(self, text, color=cfg.COLOR_TEXT, top=14):
        box = Rect(0, top, font.width(text) + 16, 17)
        box.centerx = cfg.VIEW_W // 2
        ui.panel(self.canvas, box, color)
        font.draw(self.canvas, text, (box.centerx, box.top + 5), color,
                  "center")


def _beat(t, offset=0.0, period=0.8):
    """Pose de quem está atacando."""
    return "strike" if (t + offset) % period < 0.22 else "windup"


def _goal(canvas, t):
    t %= 10
    path = [(0, FOE_HOME - (90, 0)), (1, FOE_HOME), (1.4, FOE_HOME),
            (2.6, FOE_HOME + (-140, 112)), (6.4, HOME + (140, 112)),
            (7.8, HOME)]
    runner, _, _ = stage.along(t, path)
    x = min(max(runner.x - cfg.VIEW_W / 2, 0), RIGHT_VIEW.x)
    scene = _Scene(canvas, t, (int(x), 280))
    stolen = t > 1
    scene.relic(MINE, HOME)
    if not stolen:
        scene.relic(RIVAL, FOE_HOME)
    scene.actor(MELEE, path, MINE, carrying=RIVAL if stolen else None)
    scene.draw_actors()
    if t > 7.8:
        scene.label("RODADA VENCIDA!", cfg.COLOR_HP, 40)
    elif stolen:
        scene.label("LEVE A RELÍQUIA PARA A SUA BASE", MINE.color)


def _select(canvas, t):
    t %= 8
    scene = _Scene(canvas, t, LEFT_VIEW)
    scene.relic(MINE, HOME)
    chosen = t > 2.2
    spots = [HOME + (x, y) for x in (42, 66) for y in (-22, 4)]
    for i, spot in enumerate(spots):
        goal = spot + (-20, 92)
        scene.actor((RANGED, MELEE)[i // 2],
                    [(0, spot), (3.6, spot), (5.4, goal)], MINE, chosen,
                    facing="right" if t < 3.6 or t > 5.4 else None)
    a, b = HOME + (18, -62), HOME + (92, 22)
    target = HOME + (34, 84)
    if 1 < t < 2.2:
        start = a - scene.view
        size = (b - a) * min(1, (t - 1) / 0.9)
        pygame.draw.rect(canvas, cfg.COLOR_SELECTED, (start, size), 1)
    scene.draw_actors()
    scene.cursor([(0.2, a - (30, 20)), (1, a), (1.9, b), (2.4, b),
                  (3.4, target)], [(1, "left"), (3.5, "right")])
    if 0.8 < t < 2.4:
        scene.label("ESQUERDO: ARRASTE PARA SELECIONAR", cfg.COLOR_SELECTED)
    elif 3 < t < 5.4:
        scene.label("DIREITO: MANDE ATÉ LÁ", cfg.COLOR_MONEY)


def _recruit(canvas, t):
    t %= 7
    scene = _Scene(canvas, t, LEFT_VIEW)
    scene.relic(MINE, HOME)
    kind = MINE.melee
    bought = t > 1.5
    done = min(1, max(0, t - 1.5) / 2)
    if done >= 1:
        door = HOME + (-95, 57)
        scene.actor(MELEE, [(3.5, door), (5.2, HOME + (60, 42))], MINE)
    scene.actor(RANGED, HOME + (48, -14), MINE, facing="right")
    scene.draw_actors()
    money = 42 + t * cfg.INCOME - (kind.cost if bought else 0)
    ui.panel(canvas, Rect(400, 60, 74, 18))
    font.draw(canvas, f"$ {int(money)}", (408, 66), cfg.COLOR_MONEY)
    for i, (unit, key) in enumerate(zip(MINE.kinds, "QW")):
        box = Rect(400, 92 + i * 42, 160, 36)
        pressed = i == 0 and 1.4 < t < 1.8
        ui.panel(canvas, box, MINE.color, ui.HOVER if pressed else None)
        canvas.blit(sprites.unit(unit.look, "down"),
                    (box.left - 2, box.top - 6), (0, 0, 40, 40))
        for row, line in enumerate(ui.wrap(unit.name, 92)):
            font.draw(canvas, line, (box.left + 40, box.top + 5 + row * 11))
        font.draw(canvas, f"$ {unit.cost}", (box.right - 6, box.top + 25),
                  cfg.COLOR_MONEY, "right")
        cap = Rect(box.right + 10, box.top + 8, 20, 20)
        ui.panel(canvas, cap.move(0, 2 * pressed), cfg.COLOR_TEXT,
                 ui.HOVER if pressed else None)
        font.draw(canvas, key, (cap.centerx, cap.top + 7 + 2 * pressed),
                  cfg.COLOR_MONEY, "center")
    if bought and done < 1:
        bar = Rect(400, 180, 160, 8)
        canvas.fill(cfg.COLOR_PANEL, bar)
        canvas.fill(MINE.color, (bar.topleft, (round(160 * done), 8)))
        pygame.draw.rect(canvas, MINE.color, bar, 1)


def _fight(canvas, t):
    t %= 8
    scene = _Scene(canvas, t, LEFT_VIEW)
    scene.relic(MINE, HOME)
    foe = HOME + (92, 70)
    fighting = t > 2.4
    ratio = 1 - max(0, t - 2.4) / 3.6
    pose = _beat(t) if fighting and ratio > 0 else "idle"
    for i in range(2):
        start = HOME + (30, 58 + i * 26)
        near = foe + (-17, -7 + i * 16)
        scene.actor(MELEE, [(0, start), (1.4, start), (2.4, near)], MINE,
                    True, pose, "right")
        far = foe + (-62, -8 + i * 20)
        start = HOME + (0, 58 + i * 26)
        scene.actor(RANGED, [(0, start), (1.4, start), (2.4, far)], MINE,
                    True, pose, "right")
        if pose != "idle":
            scene.hit(far + (10, 0), foe, offset=i * 0.4)
    if ratio > 0:
        scene.actor(FOE_MELEE, foe, RIVAL, pose=_beat(t, 0.4) if fighting
                    else "idle", facing="left")
    elif t < 7.4:
        image = sprites.fallen(FOE_MELEE)
        canvas.blit(image, image.get_rect(center=foe - scene.view))
    scene.draw_actors()
    if fighting and ratio > 0:
        scene.health(foe, ratio)
    scene.cursor([(0, foe + (60, 50)), (1.1, foe + (0, -8))],
                 [(1.2, "right")])
    if t < 2.4:
        scene.label("DIREITO NO INIMIGO: ATACAR", cfg.COLOR_MONEY)


def _steal(canvas, t):
    t %= 8
    scene = _Scene(canvas, t, RIGHT_VIEW)
    stolen = t > 2.6
    if not stolen:
        scene.relic(RIVAL, FOE_HOME)
    start = FOE_HOME + (-150, 92)
    scene.actor(MELEE, [(0, start), (1.4, start), (2.6, FOE_HOME),
                        (3.8, FOE_HOME), (6, FOE_HOME + (-110, 92)),
                        (8, FOE_HOME + (-240, 92))], MINE,
                True, carrying=RIVAL if stolen else None)
    for i, offset in enumerate(((-20, 24), (16, 22))):
        spot = start + (-26, -12 + i * 24)
        near = FOE_HOME + offset
        scene.actor(RANGED, [(0, spot), (1.4, spot), (2.7, near),
                             (4.2, near), (6, FOE_HOME + offset + (-90, 78)),
                             (8, FOE_HOME + offset + (-220, 78))], MINE, True)
    scene.draw_actors()
    scene.cursor([(0, start + (40, 30)), (1.1, FOE_HOME + (0, -8)),
                  (2.8, FOE_HOME + (0, -8)), (3.5, FOE_HOME + (-170, 80))],
                 [(1.2, "right"), (3.6, "right")])
    if t < 2.6:
        scene.label("DIREITO NA RELÍQUIA: ROUBAR", cfg.COLOR_MONEY)
    elif t > 3.4:
        scene.label("AGORA VOLTE PARA A SUA BASE", MINE.color)


def _defend(canvas, t):
    t %= 9
    scene = _Scene(canvas, t, LEFT_VIEW)
    caught, rescued = t > 4, t > 5.8
    drop = HOME + (92, 66)
    chaser = [(0, HOME + (-10, 84)), (1.6, HOME + (-10, 84)),
              (3, drop + (-18, 2)), (5.2, drop + (-18, 2)), (5.8, drop)]
    if rescued:
        scene.relic(MINE, HOME)
    elif caught:
        scene.relic(MINE, drop)
    if not caught:
        hurt = t > 3
        scene.actor(FOE_RANGED, [(0, HOME), (0.8, HOME), (3, drop)], RIVAL,
                    carrying=MINE)
        if hurt:
            scene.health(drop, 1 - (t - 3))
    elif t < 5.4:
        image = sprites.fallen(FOE_RANGED)
        canvas.blit(image, image.get_rect(center=drop - scene.view + (12, 4)))
    scene.actor(MELEE, chaser, MINE, pose=_beat(t) if 3 < t < 4 else "idle",
                facing="right" if t > 3 else None)
    scene.draw_actors()
    if rescued:
        scene.label("A RELÍQUIA VOLTOU!", cfg.COLOR_HP)
    elif caught:
        scene.label("TOQUE NELA PARA DEVOLVER", MINE.color)
    else:
        scene.label("PEGUE O LADRÃO!", cfg.COLOR_HP_LOW)


def _roofs(canvas, t):
    t %= 9
    scene = _Scene(canvas, t, CENTER_VIEW)
    walk = [(0, (405, 400)), (0.6, (405, 400)), (2, (465, 400)),
            (3.2, (518, 400)), (4.6, (575, 400))]
    for i in range(2):
        scene.actor(RANGED, [(at, (x, y + i * 26)) for at, (x, y) in walk],
                    MINE, pose=_beat(t, i * 0.4) if t > 5 else "idle",
                    facing="right" if t > 4.6 else None)
    foe = Vector2(800, 412)
    scene.actor(FOE_RANGED, foe, RIVAL, facing="left",
                pose=_beat(t, 0.2) if t > 5 else "idle")
    scene.draw_actors()
    if t > 5:
        # De cima acerta; de baixo, o tiro passa ao lado.
        scene.hit((590, 400), foe)
        scene.hit(foe, (575, 340), offset=0.2, color=(150, 226, 255))
    for level, x in enumerate((420, 465, 517, 600)):
        spot = Vector2(x, 330) - scene.view
        text = "CHÃO" if level == 0 else str(level)
        font.draw(canvas, text, spot, cfg.COLOR_MONEY, "center")


def _camera(canvas, t):
    t %= 8
    jump = t > 3.6
    if jump:
        view = RIGHT_VIEW
    else:
        view = LEFT_VIEW + (int(max(0, min(1, t - 0.6)) * 120), 0)
    scene = _Scene(canvas, t, view)
    scene.relic(MINE, HOME)
    scene.relic(RIVAL, FOE_HOME)
    scene.actor(MELEE, HOME + (50, 0), MINE, facing="right")
    scene.actor(FOE_MELEE, FOE_HOME - (50, 0), RIVAL, facing="left")
    scene.draw_actors()
    box = Rect(cfg.VIEW_W - 146, 144, *hud.MAP.size)
    canvas.blit(_small_map(), box)
    pygame.draw.rect(canvas, MINE.color, box.inflate(4, 4), 2)
    scale = box.w / (cfg.WORLD_W / cfg.PIXEL)
    for faction, spot in ((MINE, HOME), (RIVAL, FOE_HOME)):
        canvas.fill(faction.color, (box.topleft + spot * scale - (2, 2),
                                    (4, 4)))
    window = Rect(box.topleft + view * scale,
                  (cfg.VIEW_W * scale, cfg.VIEW_H * scale))
    pygame.draw.rect(canvas, cfg.COLOR_TEXT, window.clip(box), 1)
    target = box.topleft + FOE_HOME * scale
    pos, _, _ = stage.along(t, [(0, (470, 120)), (2, (470, 120)),
                                (3.4, target)])
    stage.cursor(canvas, pos, "left" if 3.5 < t < 3.9 else None)
    if t < 2:
        scene.label("SETAS: MOVER A CÂMERA")
    elif t > 3:
        scene.label("CLIQUE NO MINIMAPA: IR DIRETO", cfg.COLOR_SELECTED)


@lru_cache(maxsize=None)
def _small_map():
    return pygame.transform.smoothscale(_map(), hud.MAP.size)


SLIDES = (
    Slide("O OBJETIVO",
          "Cada facção guarda uma relíquia na base. Roube a da rival e leve-a "
          "até a sua base para vencer a rodada. Quem vencer "
          f"{cfg.ROUNDS_TO_WIN} rodadas leva a partida.", _goal),
    Slide("SELECIONAR E MOVER",
          "Clique em uma unidade com o botão esquerdo, ou arraste para "
          "selecionar várias. Depois, clique com o direito no chão para "
          "mandá-las até lá. Shift soma unidades à seleção, e a tecla S faz "
          "todas pararem.", _select),
    Slide("RECRUTAR",
          "O dinheiro entra sozinho, com o tempo. Use Q para recrutar uma "
          "unidade corpo a corpo e W para uma à distância, ou clique nos "
          f"botões. Cabem até {cfg.MAX_UNITS} unidades por lado.", _recruit),
    Slide("LUTAR",
          "Clique com o direito em um inimigo para atacar. O corpo a corpo "
          "aguenta mais, e o outro bate de longe: combine os dois. Unidades "
          "paradas se defendem sozinhas, mas quem está andando só luta "
          "depois de chegar.", _fight),
    Slide("ROUBAR",
          "Clique com o direito na relíquia rival para mandar o grupo "
          "pegá-la. Quem a carrega anda mais devagar e não ataca, então "
          "proteja o ladrão no caminho de volta.", _steal),
    Slide("DEFENDER",
          "Se roubarem a sua relíquia, derrube o ladrão antes que ele chegue "
          "à base dele. Ela cai no chão, e basta uma unidade sua tocar nela "
          "para que volte. Se um inimigo tocar antes, a fuga continua.",
          _defend),
    Slide("AS LAJES",
          "No centro há lajes de três alturas: quanto mais escura, mais alta. "
          "Só se sobe um nível por vez, pelas escadas. Quem atira para cima "
          "erra mais, e o corpo a corpo não alcança dois níveis de "
          "diferença. Prédios e carros bloqueiam tiros.", _roofs),
    Slide("A CÂMERA",
          "Mova a câmera com as setas ou clique no minimapa. Nele, uma "
          "relíquia piscando está fora da base. Esc pausa o jogo, e de lá "
          "você pode rever este tutorial.", _camera),
)
