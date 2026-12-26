"""O que o jogo lembra entre uma execução e outra."""

from pathlib import Path

import pygame


def _file():
    return Path(pygame.system.get_pref_path("rts-project", "rts-reliquias"),
                "tutorial_visto")


def tutorial_seen():
    try:
        return _file().exists()
    except (OSError, pygame.error):
        return False


def mark_tutorial_seen():
    try:
        _file().touch()
    except (OSError, pygame.error):
        pass  # sem onde gravar: o tutorial só aparece de novo
