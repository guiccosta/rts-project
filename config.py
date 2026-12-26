"""Constantes do jogo. Ajuste aqui sem mexer na lógica."""

# Janela
SCREEN_W, SCREEN_H = 1280, 720
FPS = 60
TITLE = "RTS base"

# Simulação: passo fixo, independente do FPS da tela
SIM_DT = 1 / 60
MAX_FRAME_TIME = 0.1  # evita "saltos" se a janela travar

# Mundo (em pixels)
WORLD_W, WORLD_H = 2400, 1600
GRID_SIZE = 80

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
STRIKE_DURATION = 0.1         # segundos que o ataque aparece na tela

# Busca de caminho
BLOCK_GAP = 120  # unidades mais próximas que isso formam um bloco
NAV_CELL = 40  # tamanho da célula; WORLD_W e WORLD_H devem ser múltiplos

# Entrada
DRAG_THRESHOLD = 6    # px até um clique virar caixa de seleção
CLICK_TOLERANCE = 4   # px extras para facilitar o clique na unidade

# Cores
# Do chão ao nível 3: quanto mais alto, mais escuro.
COLOR_LEVELS = ((104, 128, 98), (80, 101, 75), (57, 75, 54), (36, 49, 35))
COLOR_CLIFF = (18, 22, 16)
COLOR_GRID = (96, 119, 90)
COLOR_BORDER = (110, 130, 105)
COLOR_OBSTACLE = (112, 104, 92)
COLOR_OBSTACLE_EDGE = (150, 140, 122)
COLOR_TEAMS = ((72, 140, 220), (214, 84, 72))  # jogador, inimigo
COLOR_UNIT_DIR = (225, 238, 250)
COLOR_SELECTED = (120, 240, 130)
COLOR_PATH = (95, 160, 100)
COLOR_TARGET = (250, 110, 90)
COLOR_STRIKES = ((170, 215, 255), (255, 190, 150))
COLOR_HP = (120, 220, 110)
COLOR_HP_LOW = (235, 90, 70)
COLOR_HP_BACK = (20, 24, 20)
COLOR_TEXT = (225, 230, 220)
