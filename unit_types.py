"""Atributos de um tipo de unidade. Os tipos ficam em `factions.py`."""

from dataclasses import dataclass


@dataclass(frozen=True)
class UnitType:
    name: str
    look: str            # aparência, em `sprites.py`
    cost: int
    train_time: float    # segundos para recrutar
    hp: int
    speed: float         # px/s
    damage: int          # por ataque
    range: float         # px, entre os centros das unidades
    melee: bool = False
    cooldown: float = 0.8     # segundos entre ataques
    level_reach: int = 99     # diferença de altura que o ataque alcança
    uphill_miss: float = 0.0  # chance de errar por nível que o alvo está acima
    ranged_armor: float = 0.0  # parte do dano à distância que é bloqueada


def melee(name, look, **stats):
    # O alcance passa pouco da distância de contato (2 * UNIT_RADIUS).
    return UnitType(name, look, range=36, melee=True, level_reach=1, **stats)


def ranged(name, look, **stats):
    return UnitType(name, look, uphill_miss=0.25, **stats)
