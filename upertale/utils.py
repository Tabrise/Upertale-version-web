# upertale/utils.py
"""
Classes utilitaires pour le jeu
"""
import math
import random
import pygame
from upertale.config import *
from upertale.enemies import Warning, Dot, Arrow,BlockHalf


class Timer:
    """Gestionnaire de tâches programmées"""
    
    def __init__(self):
        self.tasks = []
        
    def schedule(self, delay, function, *args):
        """Programme une tâche à exécuter après un délai"""
        self.tasks.append({
            "time": delay,
            "function": function,
            "args": args
        })
        
    def update(self, dt):
        """Met à jour les tâches programmées"""
        i = 0
        while i < len(self.tasks):
            task = self.tasks[i]
            task["time"] -= dt
            
            if task["time"] <= 0:
                task["function"](*task["args"])
                self.tasks.pop(i)
            else:
                i += 1


class EnemySpawner:
    """Générateur d'ennemis"""
    
    def __init__(self, timer):
        self.timer = timer
        
    def spawn_dot_wave_from_side(self, side):
        """Génère une vague de dots depuis un côté"""
        count = random.randint(DOT_SPAWN_COUNT_MIN, DOT_SPAWN_COUNT_MAX)
        
        if side in ("left", "right"):
            for i in range(count):
                y = GAME_BOX.top + 12 + i * (GAME_BOX.height - 24) / (count - 1)
                x = GAME_BOX.left - 10 if side == "left" else GAME_BOX.right + 10
                vx = DOT_SPEED if side == "left" else -DOT_SPEED
                yield Dot(x, y, vx, 0)
        else:  # top, bottom
            for i in range(count):
                x = GAME_BOX.left + 12 + i * (GAME_BOX.width - 24) / (count - 1)
                y = GAME_BOX.top - 10 if side == "top" else GAME_BOX.bottom + 10
                vy = DOT_SPEED if side == "top" else -DOT_SPEED
                yield Dot(x, y, 0, vy)
                
    def spawn_arrow_outside(self):
        """Génère une flèche depuis l'extérieur de l'écran"""
        side = random.choice(["left", "right", "top", "bottom"])
        
        # Position de spawn
        if side == "left":
            x = GAME_BOX.left - ARROW_MARGIN
            y = random.uniform(GAME_BOX.top, GAME_BOX.bottom)
        elif side == "right":
            x = GAME_BOX.right + ARROW_MARGIN
            y = random.uniform(GAME_BOX.top, GAME_BOX.bottom)
        elif side == "top":
            x = random.uniform(GAME_BOX.left, GAME_BOX.right)
            y = GAME_BOX.top - ARROW_MARGIN
        else:  # bottom
            x = random.uniform(GAME_BOX.left, GAME_BOX.right)
            y = GAME_BOX.bottom + ARROW_MARGIN
            
        # Cible avec un peu de variation
        jitter = pygame.Vector2(
            random.uniform(-GAME_BOX.width * 0.2, GAME_BOX.width * 0.2),
            random.uniform(-GAME_BOX.height * 0.2, GAME_BOX.height * 0.2)
        )
        target = pygame.Vector2(GAME_BOX.center) + jitter
        
        # Direction vers la cible
        direction = target - pygame.Vector2(x, y)
        if direction.length_squared() == 0:
            direction = pygame.Vector2(1, 0)
        direction = direction.normalize()
        
        # Calcul du temps de vol nécessaire
        ttl = self._calculate_arrow_ttl(x, y, direction)
        
        return Arrow(x, y, direction, ttl)
        
    def _calculate_arrow_ttl(self, x, y, direction):
        """Calcule le temps de vie nécessaire pour traverser l'écran"""
        # Distance approximative pour traverser l'écran
        max_distance = max(WINDOW_WIDTH, WINDOW_HEIGHT) * 1.5
        return max_distance / ARROW_SPEED + 0.1
        
    def spawn_arrow_wave(self):
        """Génère une vague de flèches"""
        count = random.randint(1, 5)
        arrows = []
        for _ in range(count):
            arrows.append(self.spawn_arrow_outside())
        return arrows

    def spawn_block_half_sweeper(self, side=None, direction_right=None, width=None):
        """
        Crée un ou plusieurs blocs demi-hauteur qui entrent depuis l'extérieur et balayent horizontalement.
        - side: "top" ou "bottom" (None => aléatoire)
        - direction_right: True pour gauche->droite, False pour droite->gauche, None => aléatoire
        - width: largeur du bloc (px). Par défaut dérivée de GAME_BOX.width.
        Retourne [BlockHalf]
        """
        if side not in ("top", "bottom"):
            side = "top" if random.random() < 0.5 else "bottom"
        if direction_right is None:
            direction_right = random.random() < 0.5

        block_width = width if width is not None else int(GAME_BOX.width * BLOCK_HALF_WIDTH_RATIO)

        # position x initiale: juste hors de la GAME_BOX, pour qu'on le voie arriver
        if direction_right:  # il vient de gauche, va vers la droite
            x = GAME_BOX.left - BLOCK_MARGIN - block_width * 0.5
            vx = BLOCK_SPEED
        else:                # il vient de droite, va vers la gauche
            x = GAME_BOX.right + BLOCK_MARGIN + block_width * 0.5
            vx = -BLOCK_SPEED

        return [BlockHalf(x, side, vx, width=block_width, margin=BLOCK_MARGIN)]

class CollisionManager:
    """Gestionnaire de collisions"""
    
    @staticmethod
    def check_enemy_collisions(enemies, player):
        """Vérifie les collisions entre les ennemis et le joueur"""
        for enemy in enemies:
            if enemy.check_collision(player.position, player.radius):
                if player.take_damage():
                    return True  # Collision détectée
        return False


class WarningManager:
    """Gestionnaire des avertissements visuels"""
    
    def __init__(self):
        self.warnings = []
        
    def add_warning(self, side):
        """Ajoute un avertissement sur un côté"""
        if side in ("left", "right"):
            x = GAME_BOX.left - 6 if side == "left" else GAME_BOX.right + 2
            rect = pygame.Rect(x, GAME_BOX.top, 4, GAME_BOX.height)
        else:  # top, bottom
            y = GAME_BOX.top - 6 if side == "top" else GAME_BOX.bottom + 2
            rect = pygame.Rect(GAME_BOX.left, y, GAME_BOX.width, 4)
            
        self.warnings.append(Warning(rect))
        
    def update(self, dt):
        """Met à jour les avertissements"""
        self.warnings = [w for w in self.warnings if w.update(dt)]
        
    def draw(self, screen):
        """Dessine tous les avertissements"""
        for warning in self.warnings:
            warning.draw(screen)
