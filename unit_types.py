"""Tipos de unidade. Para criar outro, basta uma nova entrada aqui."""

from dataclasses import dataclass


@dataclass(frozen=True)
class UnitType:
    hp: int
    speed: float         # px/s
    damage: int          # por ataque
    cooldown: float      # segundos entre ataques
    range: float         # px, entre os centros das unidades
    shade: float = 1.0   # brilho da cor da equipe; menor = mais escuro
    stroke: int = 2      # espessura do traço do ataque


RANGED = UnitType(hp=100, speed=170, damage=10, cooldown=0.8, range=130)
# O alcance passa pouco da distância de contato (2 * UNIT_RADIUS).
MELEE = UnitType(
    hp=140, speed=190, damage=14, cooldown=0.8, range=36, shade=0.6, stroke=5
)
