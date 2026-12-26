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
UNIT_SPEED = 170            # px/s
FORMATION_SPACING = 38      # distância entre vagas; deve ser > 2 * UNIT_RADIUS
STUCK_TIME = 0.8            # segundos sem progresso até desistir do destino

# Entrada
DRAG_THRESHOLD = 6    # px até um clique virar caixa de seleção
CLICK_TOLERANCE = 4   # px extras para facilitar o clique na unidade

# Cores
COLOR_BG = (38, 50, 40)
COLOR_GRID = (47, 61, 49)
COLOR_BORDER = (110, 130, 105)
COLOR_UNIT = (72, 140, 220)
COLOR_UNIT_DIR = (225, 238, 250)
COLOR_SELECTED = (120, 240, 130)
COLOR_PATH = (95, 160, 100)
COLOR_TEXT = (225, 230, 220)
