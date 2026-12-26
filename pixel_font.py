"""Fonte de pixels 5x7, só com maiúsculas; acentos são desenhados à parte."""

import unicodedata

import pygame

# Cada letra tem 7 linhas de 5 pixels, em binário.
_ROWS = {
    "A": "0E 11 11 1F 11 11 11", "B": "1E 11 11 1E 11 11 1E",
    "C": "0E 11 10 10 10 11 0E", "D": "1E 11 11 11 11 11 1E",
    "E": "1F 10 10 1E 10 10 1F", "F": "1F 10 10 1E 10 10 10",
    "G": "0E 11 10 17 11 11 0F", "H": "11 11 11 1F 11 11 11",
    "I": "0E 04 04 04 04 04 0E", "J": "07 02 02 02 02 12 0C",
    "K": "11 12 14 18 14 12 11", "L": "10 10 10 10 10 10 1F",
    "M": "11 1B 15 15 11 11 11", "N": "11 19 15 13 11 11 11",
    "O": "0E 11 11 11 11 11 0E", "P": "1E 11 11 1E 10 10 10",
    "Q": "0E 11 11 11 15 12 0D", "R": "1E 11 11 1E 14 12 11",
    "S": "0F 10 10 0E 01 01 1E", "T": "1F 04 04 04 04 04 04",
    "U": "11 11 11 11 11 11 0E", "V": "11 11 11 11 11 0A 04",
    "W": "11 11 11 15 15 1B 11", "X": "11 11 0A 04 0A 11 11",
    "Y": "11 11 0A 04 04 04 04", "Z": "1F 01 02 04 08 10 1F",
    "0": "0E 11 13 15 19 11 0E", "1": "04 0C 04 04 04 04 0E",
    "2": "0E 11 01 06 08 10 1F", "3": "1F 02 04 02 01 11 0E",
    "4": "02 06 0A 12 1F 02 02", "5": "1F 10 1E 01 01 11 0E",
    "6": "06 08 10 1E 11 11 0E", "7": "1F 01 02 04 08 08 08",
    "8": "0E 11 11 0E 11 11 0E", "9": "0E 11 11 0F 01 02 0C",
    ".": "00 00 00 00 00 00 04", ",": "00 00 00 00 00 04 08",
    ":": "00 04 00 00 00 04 00", "!": "04 04 04 04 04 00 04",
    "?": "0E 11 01 06 04 00 04", "-": "00 00 00 0E 00 00 00",
    "+": "00 04 04 1F 04 04 00", "/": "01 01 02 04 08 10 10",
    "(": "02 04 08 08 08 04 02", ")": "08 04 02 02 02 04 08",
    "$": "04 0F 14 0E 05 1E 04", "%": "18 19 02 04 08 13 03",
    "=": "00 00 1F 00 1F 00 00", ">": "08 04 02 01 02 04 08",
}
_GLYPHS = {
    char: [int(row, 16) for row in rows.split()]
    for char, rows in _ROWS.items()
}
# Pixels acima da letra (x, y), ou abaixo dela no caso da cedilha.
_ACCENTS = {
    "\u0301": ((3, -3), (2, -2)),             # agudo
    "\u0300": ((1, -3), (2, -2)),             # grave
    "\u0302": ((2, -3), (1, -2), (3, -2)),    # circunflexo
    "\u0303": ((1, -2), (2, -3), (3, -2), (4, -3)),  # til
    "\u0327": ((2, 7), (1, 8)),               # cedilha
}
_TOP = 3
HEIGHT = 7
_cache = {}


def width(text):
    return max(0, len(text) * 6 - 1)


def render(text, color):
    """Superfície com o texto; a linha 0 da letra fica em y = 3."""
    key = (text, tuple(color))
    if key in _cache:
        return _cache[key]
    surface = pygame.Surface((max(1, width(text)), 12), pygame.SRCALPHA)
    for i, char in enumerate(text.upper()):
        base, *marks = unicodedata.normalize("NFD", char)
        for y, row in enumerate(_GLYPHS.get(base, ())):
            for x in range(5):
                if row >> (4 - x) & 1:
                    surface.set_at((i * 6 + x, y + _TOP), color)
        for mark in marks:
            for x, y in _ACCENTS.get(mark, ()):
                surface.set_at((i * 6 + x, y + _TOP), color)
    if len(_cache) > 500:
        _cache.clear()
    _cache[key] = surface
    return surface


def draw(target, text, pos, color=(236, 236, 244), align="left",
         shadow=(16, 14, 28)):
    """Escreve `text` com o topo das letras em `pos`."""
    x, y = pos
    if align == "center":
        x -= width(text) // 2
    elif align == "right":
        x -= width(text)
    if shadow:
        target.blit(render(text, shadow), (x + 1, y - _TOP + 1))
    target.blit(render(text, color), (x, y - _TOP))
