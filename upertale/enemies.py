# upertale/enemies.py
"""
Classes pour les ennemis du jeu
"""

import math
import random
import pygame
from upertale.config import *


class Enemy:
    """Classe de base pour tous les ennemis"""

    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.alive = True

    def update(self, dt, time):
        """Met à jour l'ennemi"""
        pass

    def draw(self, screen):
        """Dessine l'ennemi"""
        pass

    def is_alive(self):
        """Vérifie si l'ennemi est encore actif"""
        return self.alive

    def kill(self):
        """Tue l'ennemi"""
        self.alive = False


class Dot(Enemy):
    """Ennemi de type point qui se déplace en ligne droite avec mouvement sinusoïdal"""

    def __init__(self, x, y, vx, vy):
        super().__init__(x, y)
        self.vx = vx
        self.vy = vy
        self.radius = DOT_RADIUS
        # Paramètres pour le mouvement sinusoïdal
        self.sin_phase = random.uniform(0, math.tau)
        self.sin_amplitude = random.uniform(18, 36)
        self.sin_frequency = random.uniform(40, 80)

    def update(self, dt, time):
        """Met à jour la position du dot"""
        # Mouvement de base
        self.x += self.vx * dt
        self.y += self.vy * dt

        # Mouvement sinusoïdal perpendiculaire
        phase, amp, freq = self.sin_phase, self.sin_amplitude, self.sin_frequency
        if self.vx != 0:  # Se déplace horizontalement
            self.y += math.sin(time * 2 * math.pi / freq + phase) * dt * amp
        else:  # Se déplace verticalement
            self.x += math.sin(time * 2 * math.pi / freq + phase) * dt * amp

        # Suppression si trop loin de l'écran
        if not (-60 < self.x < WINDOW_WIDTH + 60 and -60 < self.y < WINDOW_HEIGHT + 60):
            self.kill()

    def draw(self, screen):
        """Dessine le dot"""
        pygame.draw.circle(
            screen, COLORS["dot"], (int(self.x), int(self.y)), self.radius
        )

    def check_collision(self, player_pos, player_radius):
        """Vérifie la collision avec le joueur"""
        dx = self.x - player_pos.x
        dy = self.y - player_pos.y
        distance = math.sqrt(dx * dx + dy * dy)
        return distance <= (self.radius + player_radius)


class Arrow(Enemy):
    """Ennemi de type flèche qui vise et traverse l'écran"""

    def __init__(self, x, y, direction, ttl):
        super().__init__(x, y)
        self.direction = direction
        self.state = "windup"  # "windup" ou "flying"
        self.timer = ARROW_WINDUP_TIME
        self.ttl = ttl  # Time to live
        self.vx = 0.0
        self.vy = 0.0

    def update(self, dt, time):
        """Met à jour la flèche"""
        if self.state == "windup":
            self.timer -= dt
            if self.timer <= 0:
                self.state = "flying"
                self.vx = self.direction.x * ARROW_SPEED
                self.vy = self.direction.y * ARROW_SPEED
        else:  # flying
            self.x += self.vx * dt
            self.y += self.vy * dt
            self.ttl -= dt

        # Suppression après traversée complète
        if self.ttl <= 0:
            self.kill()

    def draw(self, screen):
        """Dessine la flèche"""
        # Calcul de l'angle de rotation
        angle = math.atan2(self.direction.y, self.direction.x)
        ca, sa = math.cos(angle), math.sin(angle)

        # Points du triangle de la flèche
        half_w = ARROW_WIDTH * 0.5
        L = ARROW_LENGTH
        p1 = (L * 0.5, 0)  # pointe
        p2 = (-L * 0.5, -half_w)
        p3 = (-L * 0.5, half_w)

        # Rotation des points
        def rotate_point(px, py):
            return (self.x + px * ca - py * sa, self.y + px * sa + py * ca)

        points = [rotate_point(*p1), rotate_point(*p2), rotate_point(*p3)]

        if self.state == "windup":
            # Télégraphe : triangle clignotant
            alpha = 200 if int(pygame.time.get_ticks() / 70) % 2 == 0 else 80
            pygame.draw.polygon(screen, COLORS["arrow_windup"], points)

            # Ligne de visée
            tail = (self.x - self.direction.x * 10, self.y - self.direction.y * 10)
            head = (self.x + self.direction.x * 18, self.y + self.direction.y * 18)
            pygame.draw.line(screen, COLORS["warning_line"], tail, head, 2)
        else:
            # Flèche en vol
            pygame.draw.polygon(screen, COLORS["arrow_flying"], points)

    def check_collision(self, player_pos, player_radius):
        """Vérifie la collision avec le joueur (seulement la pointe)"""
        if self.state == "windup":
            return False  # Pas de collision pendant le windup

        # Position de la pointe de la flèche
        vx, vy = self.vx, self.vy
        n = 1.0 / max(1e-6, math.hypot(vx, vy))
        tip_x = self.x + vx * n * (ARROW_LENGTH * 0.5)
        tip_y = self.y + vy * n * (ARROW_LENGTH * 0.5)

        # Collision avec la pointe
        dx = tip_x - player_pos.x
        dy = tip_y - player_pos.y
        distance = math.sqrt(dx * dx + dy * dy)
        return distance <= (ARROW_HEAD_RADIUS + player_radius)


def circle_rect_collision(cx, cy, r, rect):
    nx = max(rect.left, min(cx, rect.right))
    ny = max(rect.top, min(cy, rect.bottom))
    dx, dy = cx - nx, cy - ny
    return dx * dx + dy * dy <= r * r


class BlockHalf(Enemy):
    """
    Grand rectangle qui occupe la moitié de la GAME_BOX en hauteur,
    collé en haut ("top") ou en bas ("bottom"), qui traverse gauche<->droite.
    - x est le centre du bloc
    - orientation in {"top","bottom"}
    - width: largeur horizontale du bloc
    """

    def __init__(self, x, orientation, vx, width=None, margin=None):
        # y sera recalculé à chaque draw/update d'après GAME_BOX + orientation
        super().__init__(x, 0)
        self.orientation = orientation  # "top" ou "bottom"
        self.vx = vx
        self.width = width if width is not None else BLOCK_HALF_WIDTH
        self.margin = margin if margin is not None else BLOCK_MARGIN
        # hauteur = 50% de la zone de jeu
        self.height = int(GAME_BOX.height * 0.5)

    def _current_rect(self):
        # construit le rect en fonction de l'orientation
        if self.orientation == "top":
            top = GAME_BOX.top
        else:
            top = GAME_BOX.bottom - self.height
        left = int(self.x - self.width * 0.5)
        return pygame.Rect(left, top, self.width, self.height)

    def update(self, dt, time):
        self.x += self.vx * dt
        # kill quand il est largement hors viewport (fenêtre)
        r = self._current_rect()
        if (r.right < -self.margin) or (r.left > WINDOW_WIDTH + self.margin):
            self.kill()

    def draw(self, screen):
        r = self._current_rect()
        pygame.draw.rect(screen, COLORS.get('block_half', (140, 170, 230)), r)

    def check_collision(self, player_pos, player_radius):
        r = self._current_rect()
        return circle_rect_collision(player_pos.x, player_pos.y, player_radius, r)
        
class Warning:
    """Avertissement visuel avant l'apparition d'ennemis"""

    def __init__(self, rect):
        self.rect = rect
        self.time = WARNING_TIME

    def update(self, dt):
        """Met à jour le warning"""
        self.time -= dt
        return self.time > 0

    def draw(self, screen):
        """Dessine le warning"""
        pygame.draw.rect(screen, COLORS["warning"], self.rect)
