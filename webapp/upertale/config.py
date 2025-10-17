"""
Configuration centralisée du jeu
"""
import pygame

# --- Dimensions ---
WINDOW_WIDTH = 480
WINDOW_HEIGHT = 360
GAME_BOX = pygame.Rect(80, 60, WINDOW_WIDTH-160, WINDOW_HEIGHT-120)

# --- Joueur ---
PLAYER_RADIUS = 8
PLAYER_HP = 5
PLAYER_IFRAMES = 0.8
PLAYER_SMOOTH_FACTOR = 12.0
PLAYER_SPEED = 220             # px/s pour le contrôle IA

# --- Ennemis Dots ---
DOT_SPEED = 120
DOT_RADIUS = 5
DOT_SPAWN_COUNT_MIN = 5
DOT_SPAWN_COUNT_MAX = 9

# --- Ennemis Flèches ---
ARROW_SPEED = 280
ARROW_LENGTH = 28
ARROW_WIDTH = 10
ARROW_HEAD_RADIUS = 7
ARROW_WINDUP_TIME = 0.6
ARROW_MARGIN = 14
#--- Ennemis Carrés ---
BLOCK_HALF_WIDTH_RATIO = 0.22   # 22% de la largeur de GAME_BOX par défaut pour calculer BLOCK_HALF_WIDTH = int(GAME_BOX.width * BLOCK_HALF_WIDTH_RATIO) 
BLOCK_SPEED            = 220
BLOCK_MARGIN           = 18
BLOCK_HALF_WIDTH = int(GAME_BOX.width * BLOCK_HALF_WIDTH_RATIO) 
# --- Timing ---
SPAWN_INTERVAL = 0.9
WARNING_TIME = 0.35
#--IA---
AI_MAX_PRESSURE       = 24      # au-dessus, on considère la salle surchargée
AI_PRESSURE_SOFTCAP   = 10
AI_HIT_COOLDOWN       = 2     # s pendant lesquelles on relâche un peu après un hit
AI_INTERVAL_MULT_MAX  = 1.6     # on n’étire jamais l’intervalle au-delà de x1.6
AI_SEVERITY_MIN        = 0.05
AI_SEVERITY_MAX        = 1.00
AI_SEVERITY_GROWTH_S   = 0.08   # vitesse de montée par seconde
AI_SEVERITY_HIT_DROP   = 0.35   # chute à chaque hit
AI_PRESSURE_DAMP_START = 14
AI_PRESSURE_DAMP_MAX   = 0.6

# --- UI/Couleurs ---
COLORS = {
    'background': (16, 16, 20),
    'game_box': (80, 80, 100),
    'player_normal': (180, 240, 255),
    'player_invincible': (60, 90, 100),
    'dot': (230, 200, 90),
    'arrow_windup': (200, 80, 80),
    'arrow_flying': (200, 230, 255),
    'warning': (220, 60, 60),
    'warning_line': (220, 90, 90),
    'text': (230, 230, 230)
}

SEVERITY_EASY_THR   = 0.30   # vert
SEVERITY_MED_THR    = 0.60   # jaune
SEVERITY_COLORS = {
    "easy":   (80, 220, 120),
    "medium": (230, 210, 90),
    "hard":   (230, 80, 80),
}

# --- Probabilités ---
DOT_WAVE_PROBABILITY = 0.4
ARROW_WAVE_PROBABILITY = 0.4
BLOCK_SWEEP_PROBABILITY = 0.2
