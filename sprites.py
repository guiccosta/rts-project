"""Personagens e relíquias em pixel art, desenhados por código.

Cada personagem nasce de uma ficha (`Look`) e é montado peça por peça. Um
pixel do desenho vale `config.PIXEL` pixels do mundo.
"""

from dataclasses import dataclass
from functools import lru_cache

import pygame

SIZE = 44
FOOT = (22, 35)  # ponto do desenho que fica sobre a posição da unidade
OUTLINE = (18, 14, 30)
WHITE = (240, 240, 236)
STEEL = (176, 188, 204)
DARK = (44, 42, 58)


@dataclass(frozen=True)
class Look:
    skin: tuple
    shirt: tuple
    pants: tuple
    weapon: str
    body: tuple = (8, 6)    # largura e altura do tronco
    head: tuple = (8, 7)
    legs: int = 4
    arm: int = 2
    hair: tuple = None
    hat: str = None         # cap, helmet ou bandana
    hat_color: tuple = None
    ears: str = None        # goblin ou elf
    tusks: bool = False
    beard: tuple = None
    apron: tuple = None
    tie: tuple = None
    glasses: bool = False
    long_hair: bool = False
    shield: bool = False


LOOKS = {
    "orc": Look(
        skin=(112, 164, 84), shirt=(232, 120, 40), pants=(66, 72, 98),
        weapon="wrench", body=(12, 8), head=(9, 7), legs=4, arm=3,
        hair=(36, 30, 40), tusks=True, apron=(110, 72, 50),
    ),
    "dwarf": Look(
        skin=(232, 178, 140), shirt=(240, 142, 48), pants=(84, 66, 58),
        weapon="rivet", body=(10, 6), head=(8, 6), legs=3,
        hat="helmet", hat_color=(250, 206, 70), beard=(176, 78, 40),
    ),
    "goblin": Look(
        skin=(146, 202, 80), shirt=(244, 84, 168), pants=(72, 60, 104),
        weapon="umbrella", body=(7, 5), head=(9, 6), legs=3,
        hat="cap", hat_color=(120, 70, 190), ears="goblin",
    ),
    "slinger": Look(
        skin=(150, 98, 70), shirt=(236, 76, 156), pants=(62, 78, 128),
        weapon="slingshot", hair=(38, 26, 32),
        hat="bandana", hat_color=(255, 214, 90),
    ),
    "troll": Look(
        skin=(122, 158, 178), shirt=(38, 70, 76), pants=(30, 48, 58),
        weapon="briefcase", body=(13, 9), head=(8, 7), legs=5, arm=3,
        tusks=True, tie=(64, 224, 150), glasses=True,
    ),
    "elf": Look(
        skin=(246, 212, 184), shirt=(50, 184, 130), pants=(34, 58, 64),
        weapon="rifle", body=(7, 7), head=(7, 7), legs=5,
        hair=(250, 226, 140), long_hair=True, ears="elf",
    ),
    "ogre": Look(
        skin=(206, 154, 110), shirt=(48, 88, 184), pants=(34, 42, 82),
        weapon="baton", body=(13, 8), head=(9, 7), legs=4, arm=3,
        hat="helmet", hat_color=(40, 62, 132), tusks=True, shield=True,
    ),
    "cop": Look(
        skin=(190, 130, 94), shirt=(76, 144, 240), pants=(34, 42, 82),
        weapon="taser", hair=(52, 32, 36), long_hair=True,
        hat="cap", hat_color=(34, 52, 120),
    ),
}

# Direção da arma em cada pose, para quem olha para a direita, baixo e cima.
_AIM = {
    "side": {"idle": (1, -1), "windup": (0, -1), "strike": (1, 0)},
    "down": {"idle": (1, -1), "windup": (1, -2), "strike": (0, 1)},
    "up": {"idle": (-1, -1), "windup": (-1, -2), "strike": (0, -1)},
}
_GUNS = {"rivet", "slingshot", "rifle", "taser"}
_GUN_IDLE = {"side": (1, 0.6), "down": (-1, 0.5), "up": (1, 0.5)}


def _shade(color, factor):
    return tuple(min(255, round(c * factor)) for c in color[:3])


@lru_cache(maxsize=None)
def unit(look, facing, step=0, pose="idle"):
    """Desenho de um personagem.

    `facing` é right, left, down ou up; `step`, de 0 a 3, é o quadro da
    caminhada; `pose` é idle, windup ou strike.
    """
    if facing == "left":
        return pygame.transform.flip(unit(look, "right", step, pose), 1, 0)
    canvas = pygame.Surface((SIZE, SIZE), pygame.SRCALPHA)
    view = "side" if facing == "right" else facing
    _Figure(canvas, LOOKS[look], view, step, pose).draw()
    return outlined(canvas)


@lru_cache(maxsize=None)
def fallen(look):
    """Personagem caído, para a morte."""
    return pygame.transform.rotate(unit(look, "right"), 90)


@lru_cache(maxsize=None)
def flash(look, facing, step, pose):
    """Silhueta clara de quem acabou de levar dano."""
    mask = pygame.mask.from_surface(unit(look, facing, step, pose))
    return mask.to_surface(setcolor=(255, 240, 230, 170),
                           unsetcolor=(0, 0, 0, 0))


def outlined(surface, color=OUTLINE):
    shape = pygame.mask.from_surface(surface).to_surface(
        setcolor=color, unsetcolor=(0, 0, 0, 0)
    )
    result = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
    for offset in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        result.blit(shape, offset)
    result.blit(surface, (0, 0))
    return result


class _Figure:
    def __init__(self, canvas, look, view, step, pose):
        self.canvas = canvas
        self.look = look
        self.view = view
        self.step = step
        self.pose = pose
        lift = step % 2  # o corpo sobe no meio da passada
        self.width = look.body[0] - (2 if view == "side" else 0)
        self.left = FOOT[0] - self.width // 2
        self.hip = FOOT[1] - look.legs - lift
        self.top = self.hip - look.body[1]

    def rect(self, color, x, y, w, h):
        self.canvas.fill(color, (x, y, w, h))

    def draw(self):
        back = self.view == "up"
        if back:
            self._weapon()
            if self.look.shield:
                self._shield()
        self._legs()
        self._torso()
        self._arms()
        self._head()
        if not back:
            if self.look.shield:
                self._shield()
            self._weapon()

    def _legs(self):
        look, w = self.look, max(2, self.width // 3)
        boot = _shade(look.pants, 0.55)
        left, right = self.left, self.left + self.width - w
        ground = FOOT[1]
        if self.view == "side":
            stride = (0, 2, 0, -2)[self.step]
            middle = FOOT[0] - w // 2
            places = ((middle - stride, 0), (middle + stride, 0))
            if not stride:
                places = ((middle - 1, 0), (middle + 1, 0))
        else:
            places = ((left, self.step == 1), (right, self.step == 3))
        for i, (x, raised) in enumerate(places):
            bottom = ground - 2 * raised
            color = _shade(look.pants, 0.8) if i == 0 else look.pants
            self.rect(color, x, self.hip, w, bottom - self.hip)
            self.rect(boot, x, bottom - 1, w, 1)

    def _torso(self):
        look, h = self.look, self.look.body[1]
        x, y, w = self.left, self.top, self.width
        self.rect(look.shirt, x, y, w, h)
        self.rect(_shade(look.shirt, 1.25), x, y, w, 1)
        self.rect(_shade(look.shirt, 0.72), x + w - 2, y + 1, 2, h - 1)
        self.rect(DARK, x, y + h - 1, w, 1)
        if self.view == "down":
            if look.apron:
                self.rect(look.apron, x + 3, y + 2, w - 6, h - 1)
            if look.tie:
                self.rect(WHITE, x + w // 2 - 2, y, 5, 3)
                self.rect(look.tie, x + w // 2, y, 1, h - 2)
                self.rect(look.tie, x + w // 2 - 1, y + 3, 3, 2)
        elif self.view == "side" and look.tie:
            self.rect(look.tie, x + w - 1, y + 1, 1, h - 3)
        if look.shield or look.weapon == "taser":  # colete
            self.rect(_shade(look.shirt, 0.6), x + 1, y + 2, w - 2, 3)
            if self.view != "side":
                self.rect(WHITE, x + 2, y + 3, w - 4, 1)

    def _arms(self):
        look, w, h = self.look, self.look.arm, self.look.body[1]
        sleeve = _shade(look.shirt, 0.85)
        if self.view == "side":
            places = (FOOT[0] - w // 2,)
        else:
            places = (self.left - w, self.left + self.width)
        for x in places:
            self.rect(sleeve, x, self.top + 1, w, h // 2)
            self.rect(look.skin, x, self.top + 1 + h // 2, w, h - h // 2 - 1)

    def _head(self):
        look = self.look
        w, h = look.head
        x = FOOT[0] - w // 2 + (self.view == "side")
        y = self.top - h + 1
        self._ears(x, y, w, h)
        self.rect(look.skin, x + 1, y, w - 2, h)
        self.rect(look.skin, x, y + 1, w, h - 2)
        self.rect(_shade(look.skin, 0.8), x + 1, y + h - 1, w - 2, 1)
        if self.view != "up":
            self._face(x, y, w, h)
        self._hair(x, y, w, h)

    def _ears(self, x, y, w, h):
        look = self.look
        if not look.ears:
            return
        size = 4 if look.ears == "goblin" else 2
        rise = 1 if look.ears == "goblin" else 2
        sides = [(x - 1, -1)]
        if self.view != "side":
            sides.append((x + w, 1))
        for start, direction in sides:
            for i in range(size):
                tall = 2 if i < size - 1 else 1
                self.rect(look.skin, start + direction * i,
                          y + h // 2 - i * rise // 2, 1, tall)

    def _face(self, x, y, w, h):
        look, eye = self.look, y + h // 2
        side = self.view == "side"
        eyes = (x + w - 3,) if side else (x + 2, x + w - 3)
        if look.glasses:
            self.rect(OUTLINE, x + 1 + 2 * side, eye, w - 2 - side, 2)
        else:
            for ex in eyes:
                self.rect(WHITE, ex, eye, 1, 2)
                self.rect(OUTLINE, ex + (1 if side else 0), eye, 1, 2)
        if side:
            self.rect(look.skin, x + w, eye + 1, 1, 2)  # nariz
        if look.beard:
            start = x + w // 2 if side else x
            self.rect(look.beard, start, y + h - 1, x + w - start, 3)
            self.rect(_shade(look.beard, 0.75), start + 1, y + h + 1,
                      x + w - start - 2, 1)
        if look.tusks:
            for tx in ((x + w - 2,) if side else (x + 2, x + w - 3)):
                self.rect(WHITE, tx, y + h - 2, 1, 2)

    def _hair(self, x, y, w, h):
        look, back = self.look, self.view == "up"
        side = self.view == "side"
        if look.hair:
            depth = h - 1 if back else 2
            self.rect(look.hair, x, y - 1, w, depth + 1)
            if look.long_hair:
                fall = h + 3
                if back:
                    self.rect(look.hair, x, y, w, fall)
                else:
                    self.rect(look.hair, x, y, 2, fall)
                    if not side:
                        self.rect(look.hair, x + w - 1, y, 1, fall)
            elif side:
                self.rect(look.hair, x, y, 2, h - 2)
        if not look.hat:
            return
        color, light = look.hat_color, _shade(look.hat_color, 1.35)
        if look.hat == "bandana":
            self.rect(color, x, y + 1, w, 2)
            return
        self.rect(color, x, y, w, 3)
        self.rect(color, x + 1, y - 2, w - 2, 2)
        self.rect(light, x + 2, y - 2, w // 2 - 1, 1)
        if look.hat == "cap" and not back:
            brim = _shade(color, 0.7)
            if side:
                self.rect(brim, x + w - 1, y + 2, 4, 1)
            else:
                self.rect(brim, x, y + 2, w, 1)
        elif look.hat == "helmet":
            self.rect(_shade(color, 0.7), x - 1, y + 2, w + 2, 1)

    # --- armas ------------------------------------------------------------
    def _weapon(self):
        view, weapon = self.view, self.look.weapon
        gun = weapon in _GUNS
        aim = _AIM[view][self.pose]
        if gun:
            aim = _AIM[view]["strike"]
            if self.pose == "idle":
                aim = _GUN_IDLE[view]
        hand_y = self.top + self.look.body[1] - 2
        if view == "side":
            hand = (FOOT[0] + self.width // 2, hand_y - 1)
        elif gun:
            hand = (FOOT[0] + (2 if view == "down" else -2), hand_y - 1)
        elif view == "down":
            hand = (self.left + self.width + self.look.arm - 1, hand_y)
        else:
            hand = (self.left - self.look.arm, hand_y)
        length = max(abs(aim[0]), abs(aim[1]))
        getattr(self, "_" + weapon)(hand, (aim[0] / length, aim[1] / length))
        self.rect(self.look.skin, hand[0] - 1, hand[1] - 1, 2, 2)

    def _stick(self, hand, aim, length, color, thick=1, start=0):
        for i in range(start, length):
            x = round(hand[0] + aim[0] * i)
            y = round(hand[1] + aim[1] * i)
            self.rect(color, x, y, thick, thick)
        return round(hand[0] + aim[0] * length), round(
            hand[1] + aim[1] * length)

    def _wrench(self, hand, aim):
        x, y = self._stick(hand, aim, 7, STEEL, 2)
        self.rect(STEEL, x - 1, y - 1, 4, 4)
        self.rect((0, 0, 0, 0), round(x + 0.5 + aim[0] * 1.5),
                  round(y + 0.5 + aim[1] * 1.5), 1, 1)
        self.rect(WHITE, x - 1, y - 1, 1, 1)

    def _umbrella(self, hand, aim):
        self._stick(hand, aim, 3, (150, 100, 60))
        self._stick(hand, aim, 10, (120, 70, 190), 2, 3)
        self._stick(hand, aim, 6, (255, 214, 90), 2, 5)
        x, y = self._stick(hand, aim, 11, STEEL, 1, 10)
        self.rect(STEEL, x, y, 1, 1)

    def _briefcase(self, hand, aim):
        reach = 0 if self.pose == "idle" else 6
        x, y = round(hand[0] + aim[0] * reach), round(hand[1] + aim[1] * reach)
        self.rect(DARK, x - 1, y, 3, 1)
        self.rect((150, 92, 52), x - 4, y + 1, 9, 6)
        self.rect((190, 126, 74), x - 4, y + 1, 9, 1)
        self.rect((250, 214, 100), x, y + 3, 1, 2)

    def _baton(self, hand, aim):
        self._stick(hand, aim, 9, (92, 98, 124), 2)
        self._stick(hand, aim, 3, DARK, 2)

    def _rivet(self, hand, aim):
        self._stick(hand, aim, 6, (222, 70, 50), 3)
        x, y = self._stick(hand, aim, 9, STEEL, 2, 6)
        if self.pose == "strike":
            self.rect((255, 226, 120), x, y, 2, 2)

    def _slingshot(self, hand, aim):
        x, y = self._stick(hand, aim, 4, (170, 112, 62))
        across = (-aim[1], aim[0])
        for side in (-2, 2):
            self._stick((x + across[0] * side, y + across[1] * side), aim, 3,
                        (170, 112, 62))
        self.rect((230, 90, 70), x, y, 1, 1)

    def _rifle(self, hand, aim):
        self._stick(hand, (-aim[0], -aim[1]), 4, (112, 74, 52), 2)
        self._stick(hand, aim, 8, (70, 80, 100), 2)
        x, y = self._stick(hand, aim, 14, STEEL, 1, 8)
        if self.pose == "strike":
            self.rect((160, 255, 210), x - 1, y - 1, 3, 3)

    def _taser(self, hand, aim):
        self._stick(hand, aim, 5, (250, 214, 70), 2)
        x, y = self._stick(hand, aim, 7, DARK, 2, 5)
        if self.pose == "strike":
            self.rect((170, 230, 255), x, y, 2, 2)

    def _shield(self):
        glass, light = (112, 168, 224), (190, 224, 250)
        y = self.top
        if self.view == "side":
            x, w = FOOT[0] + self.width // 2 + 2, 3
        else:
            x, w = self.left - 4, 8
            if self.view == "up":
                x = self.left + self.width - 4
        self.rect(glass, x, y, w, 12)
        self.rect(light, x, y, w, 1)
        self.rect(light, x, y + 1, 1, 10)
        self.rect((38, 60, 130), x, y + 5, w, 3)


# --- relíquias ------------------------------------------------------------
_RELICS = {
    # Cada letra é uma cor da paleta abaixo; o ponto é transparente.
    "engine": (
        "...rr..rr...",
        "...ss..ss...",
        ".ssssssssss.",
        "ssdsdsdsdsss",
        "sddddddddddg",
        "sdooyyoodddg",
        "sddooooddssg",
        ".sddddddss..",
        "..ss....ss..",
    ),
    "radio": (
        ".........s..",
        "........s...",
        ".......s....",
        "nnnnnnnnnnnn",
        "nyyyyynddddn",
        "nydydyndwddn",
        "nyyyyynddddn",
        "nydydynnnnnn",
        "nyyyyynrnynn",
        "nnnnnnnnnnnn",
    ),
    "painting": (
        "yyyyyyyyyyy",
        "yoooooooooy",
        "yobbbbbbboy",
        "yobbwwbbboy",
        "yobwwwwbboy",
        "yogggwggboy",
        "yoggggggroy",
        "yoooooooooy",
        "yyyyyyyyyyy",
    ),
    "saint": (
        "...yyyy...",
        "..ywwwwy..",
        ".ywwffwwy.",
        ".ywwffwwy.",
        ".ywbbbbwy.",
        ".ybbffbby.",
        ".ybbbbbby.",
        ".ybbbbbby.",
        ".yyyyyyyy.",
        "..rrrrrr..",
    ),
}
_PALETTE = {
    "r": (232, 70, 66), "s": STEEL, "d": (74, 78, 100), "g": (72, 178, 104),
    "o": (244, 132, 44), "y": (252, 212, 84), "n": (156, 88, 58),
    "w": WHITE, "b": (84, 140, 236), "f": (246, 204, 170),
}


@lru_cache(maxsize=None)
def relic(name):
    rows = _RELICS[name]
    canvas = pygame.Surface((len(rows[0]) + 2, len(rows) + 2),
                            pygame.SRCALPHA)
    for y, row in enumerate(rows, 1):
        for x, char in enumerate(row, 1):
            if char != ".":
                canvas.set_at((x, y), _PALETTE[char])
    return outlined(canvas)
