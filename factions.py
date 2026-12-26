"""As quatro facções. Para mudar o equilíbrio do jogo, comece por aqui."""

from dataclasses import dataclass

from unit_types import UnitType, melee, ranged


@dataclass(frozen=True)
class Faction:
    key: str
    name: str
    color: tuple
    motto: str
    style: str           # resumo de como se joga
    relic: str           # aparência, em `sprites.py`
    relic_name: str
    signs: tuple         # letreiros da base
    melee: UnitType
    ranged: UnitType

    @property
    def kinds(self):
        return self.melee, self.ranged


FERRO_VELHO = Faction(
    key="ferro_velho",
    name="Ferro-Velho",
    color=(244, 132, 44),
    motto="Peça original, dono nem tanto.",
    style="Resistentes e lentos",
    relic="engine",
    relic_name="Motor que nunca apaga",
    signs=("DESMANCHE", "PEÇAS"),
    melee=melee("Orc mecânico", "orc", cost=60, train_time=4.0,
                hp=175, speed=155, damage=15),
    ranged=ranged("Anão rebiteiro", "dwarf", cost=60, train_time=4.0,
                  hp=125, speed=155, damage=11, range=125),
)

GALERIA = Faction(
    key="galeria",
    name="Galeria",
    color=(244, 84, 168),
    motto="Garantia só até a esquina.",
    style="Baratos, rápidos e frágeis",
    relic="radio",
    relic_name="Radinho de pilha",
    signs=("GALERIA", "IMPORTADOS"),
    melee=melee("Goblin camelô", "goblin", cost=35, train_time=2.5,
                hp=105, speed=220, damage=12),
    ranged=ranged("Humano do estilingue", "slinger", cost=35, train_time=2.5,
                  hp=76, speed=200, damage=9, range=130),
)

COBERTURA = Faction(
    key="cobertura",
    name="Cobertura",
    color=(64, 214, 150),
    motto="Seu bairro, nosso portfólio.",
    style="Caros, com longo alcance",
    relic="painting",
    relic_name="Quadro que muda de dono",
    signs=("COBERTURA", "PRIVATE"),
    melee=melee("Troll segurança", "troll", cost=90, train_time=5.0,
                hp=220, speed=165, damage=19),
    ranged=ranged("Elfa atiradora", "elf", cost=85, train_time=5.0,
                  hp=92, speed=165, damage=14, range=190),
)

POLICIA = Faction(
    key="policia",
    name="Polícia",
    color=(76, 148, 250),
    motto="Servir, proteger e apreender.",
    style="Escudo contra tiros",
    relic="saint",
    relic_name="Santinho apreendido",
    signs=("DELEGACIA", "DEPÓSITO"),
    melee=melee("Ogro de escudo", "ogre", cost=65, train_time=4.0,
                hp=162, speed=165, damage=13, ranged_armor=0.3),
    ranged=ranged("Policial de choque", "cop", cost=55, train_time=4.0,
                  hp=100, speed=170, damage=11, range=130),
)

FACTIONS = (FERRO_VELHO, GALERIA, COBERTURA, POLICIA)
