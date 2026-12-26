"""Constantes do jogo. Ajuste aqui sem mexer na lógica."""

# Janela
SCREEN_W, SCREEN_H = 1280, 720
FPS = 60
TITLE = "RTS das relíquias"

# Simulação: passo fixo, independente do FPS da tela
SIM_DT = 1 / 60
MAX_FRAME_TIME = 0.1  # evita "saltos" se a janela travar

# Mundo (em pixels)
WORLD_W, WORLD_H = 2400, 1600

# Câmera
CAMERA_SPEED = 700  # px/s

# Unidades
UNIT_RADIUS = 14
FORMATION_SPACING = 38      # distância entre vagas; deve ser > 2 * UNIT_RADIUS
STUCK_TIME = 0.8            # segundos sem progresso até refazer o caminho ou desistir
MAX_REPLANS = 3             # tentativas de refazer o caminho por destino
RETURN_DELAY = 0.3          # espera antes de voltar à vaga, se empurrada
MAX_RETURNS = 3             # vezes que volta à vaga depois de cada ordem

# Relevo
MAX_CLIMB = 1  # diferença máxima de nível entre dois passos
EDGE_MARGIN = 4  # px de folga até a borda de uma subida estreita

# Combate
PLAYER_TEAM, ENEMY_TEAM = 0, 1
SIGHT_RANGE = 240           # unidade sem ordem reage a inimigos até aqui
HELP_RANGE = 120            # unidade parada ajuda aliados até aqui
CHASE_SLACK = 80            # sem ordem, quanto persegue além de onde viu o alvo
GIVE_UP_TIME = 3.0          # segundos sem reagir depois de desistir
SCAN_INTERVAL = 0.25        # segundos entre buscas por inimigos
REPATH_INTERVAL = 0.5       # segundos entre correções da perseguição
STRIKE_DURATION = 0.1       # segundos que o ataque fica disponível ao desenho

# Partida
ROUNDS_TO_WIN = 2           # melhor de três
START_MONEY = 120
INCOME = 9                  # por segundo
MAX_UNITS = 24              # por equipe, contando a fila de recrutamento
QUEUE_SIZE = 5
START_UNITS = 3             # de cada tipo, no começo da rodada
CARRY_SPEED = 0.68          # velocidade de quem carrega a relíquia
PICKUP_RANGE = 34           # px até a relíquia para pegar ou devolver
HOME_RADIUS = 60            # px até a base para entregar a relíquia
INTRO_TIME = 3.0            # segundos de apresentação antes da rodada
ROUND_PAUSE = 4.0           # segundos entre o roubo e a próxima rodada

# Busca de caminho
BLOCK_GAP = 120  # unidades mais próximas que isso formam um bloco
NAV_CELL = 40  # tamanho da célula; WORLD_W e WORLD_H devem ser múltiplos

# Entrada
DRAG_THRESHOLD = 6    # px até um clique virar caixa de seleção
CLICK_TOLERANCE = 4   # px extras para facilitar o clique na unidade

# Visual
PIXEL = 2  # cada pixel do desenho vale 2 x 2 na tela
VIEW_W, VIEW_H = SCREEN_W // PIXEL, SCREEN_H // PIXEL

# Cores
# Do asfalto ao nível 3: quanto mais alto, mais escuro.
COLOR_LEVELS = ((92, 94, 116), (92, 76, 98), (70, 58, 84), (50, 42, 66))
COLOR_SELECTED = (150, 255, 150)
COLOR_TARGET = (255, 90, 84)
COLOR_HP = (120, 230, 110)
COLOR_HP_LOW = (245, 90, 70)
COLOR_HP_BACK = (24, 18, 34)
COLOR_TEXT = (236, 236, 244)
COLOR_DIM = (160, 158, 184)
COLOR_MONEY = (255, 220, 96)
COLOR_PANEL = (28, 24, 44)
