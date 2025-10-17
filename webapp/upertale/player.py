"""
Classe Player - Gestion du joueur
"""
import pygame
from upertale.config import *


class Player:
    def __init__(self):
        self.position = pygame.Vector2(GAME_BOX.center)
        self.hp = PLAYER_HP
        self.iframes = 0.0
        self.radius = PLAYER_RADIUS
        
    def update(self, dt):
        """Met à jour le joueur (gestion des iframes)"""
        if self.iframes > 0:
            self.iframes -= dt
            
    def move_with_mouse(self, dt):
        """Déplace le joueur vers la position de la souris avec lissage"""
        mx, my = pygame.mouse.get_pos()
        
        # Contraintes dans la zone de jeu
        mx = max(GAME_BOX.left + self.radius, min(mx, GAME_BOX.right - self.radius))
        my = max(GAME_BOX.top + self.radius, min(my, GAME_BOX.bottom - self.radius))
        
        # Lissage du mouvement
        k = 1 - pow(0.5, PLAYER_SMOOTH_FACTOR * dt)
        self.position.x += (mx - self.position.x) * k
        self.position.y += (my - self.position.y) * k
        
    def move_with_action(self, dt, ax, ay):
        """ax, ay dans [-1,1] -> déplacement normalisé à PLAYER_SPEED"""
        v = pygame.Vector2(ax, ay)
        if v.length_squared() > 1:
            v = v.normalize()
        self.position += v * PLAYER_SPEED * dt
        # clamp
        self.position.x = max(GAME_BOX.left + self.radius, min(self.position.x, GAME_BOX.right - self.radius))
        self.position.y = max(GAME_BOX.top  + self.radius, min(self.position.y, GAME_BOX.bottom - self.radius))

    def take_damage(self):
        """Inflige des dégâts au joueur"""
        if self.iframes <= 0:
            self.hp -= 1
            self.iframes = PLAYER_IFRAMES
            return True
        return False
        
    def is_alive(self):
        """Vérifie si le joueur est encore en vie"""
        return self.hp > 0
        
    def is_invincible(self):
        """Vérifie si le joueur est en période d'invincibilité"""
        return self.iframes > 0
        
    def draw(self, screen, time):
        """Dessine le joueur"""
        # Couleur qui clignote pendant l'invincibilité
        if self.is_invincible() and int(time * 20) % 2 == 0:
            color = COLORS['player_invincible']
        else:
            color = COLORS['player_normal']
            
        pygame.draw.circle(screen, color, 
                          (int(self.position.x), int(self.position.y)), 
                          self.radius)
                          
    def get_rect(self):
        """Retourne un rectangle de collision"""
        return pygame.Rect(self.position.x - self.radius, 
                          self.position.y - self.radius,
                          self.radius * 2, self.radius * 2)
