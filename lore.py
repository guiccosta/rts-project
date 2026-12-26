"""Entenda a Lore: a metrópole, as facções e as relíquias."""

import math

import pygame

import config as cfg
import pixel_font as font
import stage
from factions import COBERTURA, FACTIONS, FERRO_VELHO, GALERIA, POLICIA
from slides import Slide, Slideshow

FLOOR = stage.STREET


def slideshow():
    return Slideshow(SLIDES, "FIM", "SAIR")


# --- cenas ----------------------------------------------------------------
def _city(canvas, t):
    stage.street(canvas, t)


def passersby(canvas, t):
    """Gente de todas as raças cruzando a calçada."""
    looks = [k.look for f in FACTIONS for k in f.kinds]
    order = (0, 5, 2, 7, 4, 1, 6, 3)
    people = []
    for i, index in enumerate(order):
        speed = 26 + i * 5 % 17
        way = 1 if i % 2 else -1
        x = (i * 91 + way * t * speed) % (cfg.VIEW_W + 60) - 30
        people.append((FLOOR + i * 7 % 20 - 6, x, looks[index], way))
    for y, x, look, way in sorted(people):
        stage.actor(canvas, look, (x, y), "right" if way > 0 else "left",
                    True, t)


def _peoples(canvas, t):
    stage.street(canvas, t, rain=True)
    passersby(canvas, t)


def _relics(canvas, t):
    stage.street(canvas, t)
    canvas.fill((70, 60, 100), special_flags=pygame.BLEND_RGB_MULT)
    for i, faction in enumerate(FACTIONS):
        if t > 0.4 + i * 0.5:  # surgem uma a uma
            stage.relic(canvas, faction.relic, (110 + i * 140, 116), t + i,
                        3, faction.color)


def _auction(canvas, t):
    """O leilão: a luz apaga, olhos piscam no escuro e tudo some."""
    t %= 11
    dark = 3.5 < t < 7.5
    canvas.fill((86, 46, 62))
    for x in range(0, cfg.VIEW_W, 32):
        canvas.fill((74, 38, 54), (x, 0, 16, 150))
    canvas.fill((52, 34, 48), (0, 150, cfg.VIEW_W, 90))
    canvas.fill((120, 82, 66), (0, 148, cfg.VIEW_W, 3))
    for x in (90, 320, 550):  # lustres
        canvas.fill((250, 214, 110), (x - 12, 26, 24, 4))
        canvas.fill((200, 160, 80), (x - 1, 0, 2, 26))
    for i, faction in enumerate(FACTIONS):
        x = 140 + i * 120
        canvas.fill((206, 200, 214), (x - 13, 118, 26, 5))
        canvas.fill((150, 144, 166), (x - 10, 123, 20, 26))
        if t < 3.5:
            stage.relic(canvas, faction.relic, (x, 108), t + i)
    guests = ("elf", "orc", "goblin", "cop", "troll", "dwarf", "slinger",
              "ogre")
    for i, look in enumerate(guests):
        spot = 75 + i * 70, 206 + i % 2 * 10
        if t >= 7.5:  # luz de volta: todos se acusam
            facing = ("left", "right")[(i + int(t * 2)) % 2]
        else:
            facing = "up"
        stage.actor(canvas, look, spot, facing)
    if dark:
        canvas.fill((10, 8, 22))
        for i in range(8):
            if (int(t * 5) + i * 3) % 7:
                x = 75 + i * 70 + round(math.sin(t * 4 + i) * 12)
                y = 184 + i % 2 * 10
                canvas.fill((250, 240, 160), (x - 3, y, 2, 2))
                canvas.fill((250, 240, 160), (x + 2, y, 2, 2))
    elif 3.2 < t < 3.5 and int(t * 30) % 2:
        canvas.fill((60, 50, 80), special_flags=pygame.BLEND_RGB_MULT)


def _faction(faction):
    def scene(canvas, t):
        stage.street(canvas, t, faction.color)
        stage.sign(canvas, faction.name, cfg.VIEW_W // 2, 40,
                   faction.color, t)
        for i, kind in enumerate(faction.kinds):
            side = -1 if i == 0 else 1
            goal = cfg.VIEW_W // 2 + side * 110
            start = cfg.VIEW_W // 2 + side * 400
            pos, facing, walking = stage.along(
                t, [(0, (start, FLOOR + 8)), (1.6, (goal, FLOOR + 8))])
            pose = "idle"
            if not walking:
                facing = "down"
                beat = (t + i) % 2.4
                if beat < 0.9:  # mostra a arma
                    facing = "right" if side > 0 else "left"
                    pose = "strike" if beat < 0.5 else "windup"
            stage.actor(canvas, kind.look, pos, facing, walking, t, pose,
                        faction.color, scale=3)
            if not walking:
                font.draw(canvas, kind.name, (goal, FLOOR + 22),
                                cfg.COLOR_TEXT, "center")
    return scene


def _relic(faction):
    def scene(canvas, t):
        canvas.fill([18 + c // 14 for c in faction.color])
        for i in range(40):  # poeira
            x = (i * 131 + t * (4 + i % 5)) % cfg.VIEW_W
            y = (i * 67 - t * (6 + i % 7)) % 240
            canvas.fill([c * 0.5 for c in faction.color], (x, y, 2, 2))
        stage.relic(canvas, faction.relic, (cfg.VIEW_W // 2, 112), t, 7,
                    faction.color)
    return scene


def _standoff(canvas, t):
    stage.street(canvas, t, rain=True)
    for i, faction in enumerate(FACTIONS):
        side = -1 if i < 2 else 1
        for j, kind in enumerate(faction.kinds):
            x = cfg.VIEW_W // 2 + side * (70 + (i % 2) * 110 + j * 48)
            pos, facing, walking = stage.along(
                t, [(0, (x + side * 340, FLOOR + 4 + j * 12)),
                    (2.6, (x, FLOOR + 4 + j * 12))])
            stage.actor(canvas, kind.look, pos, facing, walking, t,
                        color=faction.color, scale=2)


# --- textos ---------------------------------------------------------------
_STORIES = {
    FERRO_VELHO: (
        "Na periferia, tudo que quebra acaba no desmanche. Quem manda ali é "
        "uma orc mecânica que nunca perguntou de onde veio um carro. Orcs "
        "resolvem na chave de roda, anões resolvem no rebite, e o freguês "
        "resolve não reclamar. São lentos e difíceis de derrubar.",
        "Foi arrancado de um ônibus que rodou vinte anos sem abastecer. "
        "Dizem que faz qualquer máquina andar. O preço: ele não desliga. "
        "Quem dorme perto acorda cansado, como se tivesse trabalhado a noite "
        "inteira. No Ferro-Velho ninguém notou a diferença.",
    ),
    GALERIA: (
        "No centro, três andares de lojinhas vendem o que você precisa e o "
        "que você acabou de perder. O chefe é um goblin que começou com uma "
        "lona e um guarda-chuva. Os goblins cercam, os humanos acertam de "
        "estilingue, e todos correm quando alguém grita: olha o rapa!",
        "Pega todas as rádios, até as que ainda não existem. Encostando o "
        "ouvido, dá para escutar quem se aproxima. O preço: o rádio também "
        "transmite, e a cidade inteira fica sabendo onde você está. Já veio "
        "com pilha, o que é o verdadeiro milagre.",
    ),
    COBERTURA: (
        "Do alto dos arranha-céus, uma elfa empresária compra bairros como "
        "quem compra pão. Tem quatrocentos anos e nunca pegou um ônibus. "
        "Trolls de terno cuidam da porta, elfas cuidam da mira. São poucos e "
        "caros, e mandam a conta para o vizinho de baixo.",
        "Toda manhã a tela mostra um rosto diferente: o do próximo dono. "
        "Quem a possui consegue qualquer assinatura em qualquer contrato. O "
        "preço: um dia o rosto muda, e ela sempre acerta. A Cobertura a "
        "guarda em um cofre e troca a senha de hora em hora.",
    ),
    POLICIA: (
        "Metade da tropa quer pôr ordem na cidade. A outra metade quer saber "
        "quanto vale a ordem. Ogros seguram o escudo, a linha de trás usa o "
        "choque, e o relatório sai na semana que vem. Tudo que é apreendido "
        "vai para o depósito, e nem tudo sai de lá pela porta.",
        "Viveu trinta anos no painel de um táxi que nunca bateu. Protege de "
        "qualquer golpe quem o carrega. O preço: a dor não some, só espera, "
        "e volta depois. Foi apreendido como prova. Desde então, o depósito "
        "é o lugar mais seguro e mais dolorido da cidade.",
    ),
}

SLIDES = (
    Slide("A METRÓPOLE",
          "Doze milhões de pessoas, um trânsito que não anda e um céu que "
          "ninguém tem tempo de olhar. É uma cidade como qualquer outra. Ou "
          "quase.", _city),
    Slide("OS VIZINHOS",
          "Orcs, goblins, elfos, anões, trolls e ogros nunca chegaram: sempre "
          "estiveram aqui. O orc se espreme no metrô das sete, o goblin vende "
          "guarda-chuva assim que chove, e a elfa reclama do condomínio há "
          "três séculos.", _peoples),
    Slide("AS RELÍQUIAS",
          "A magia não acabou, só ficou presa em objetos antigos que "
          "ninguém sabe mais fabricar. Parecem coisas comuns, perdidas em "
          "gavetas e painéis de táxi. Cada uma tem um poder, e todo uso cobra "
          "um preço.", _relics),
    Slide("O LEILÃO",
          "Um leilão clandestino reuniu a maior coleção de relíquias já "
          "vista. Então alguém apagou a luz. Dez minutos depois, elas estavam "
          "espalhadas pela cidade, e cada facção culpava a outra. A trégua "
          "acabou ali. Quem apagou a luz, ninguém sabe.", _auction),
    *(
        slide for faction, (story, relic) in _STORIES.items() for slide in (
            Slide(faction.name, story, _faction(faction), faction.color),
            Slide(f"RELÍQUIA: {faction.relic_name}", relic, _relic(faction),
                  faction.color),
        )
    ),
    Slide("A GUERRA",
          "Agora cada facção guarda a sua relíquia e quer a dos outros. O "
          "quarteirão é pequeno, a noite é longa, e ninguém viu nada. De que "
          "lado você está?", _standoff),
)
