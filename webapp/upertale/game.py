# upertale/game.py
"""
Classe Game principale - Orchestrateur du jeu
"""
import os
import random
import pygame
import sys
import json

IS_WEB = (sys.platform == "emscripten")

from upertale.config import *
from upertale.player import Player
from upertale.utils import Timer, EnemySpawner, CollisionManager, WarningManager
from upertale.director import Director


class Game:
    """Classe principale du jeu"""

    def __init__(self, offscreen: bool = False):
        # Mode de contrôle
        self.control_mode = "human"   # "human" ou "ai"
        self.ai_action = (0.0, 0.0)   # dernière action de l'IA (ax, ay)

        # Mode offscreen (pour le streaming serveur)
        self.offscreen = bool(offscreen)
        if self.offscreen:
            # Pas d'affichage système
            os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

        # Init Pygame
        pygame.init()
        pygame.font.init()

        if self.offscreen:
            # Pas de fenêtre : on dessine dans un buffer
            self.screen = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        else:
            self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))

        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 22)  # police embarquée (ok pour web)

        self.director = Director()

        # Configuration de la souris (pas de grab sous web ni offscreen)
        if (not IS_WEB) and (not self.offscreen):
            pygame.event.set_grab(True)
            pygame.mouse.set_visible(False)

        # État du jeu
        self.running = True
        self.time = 0.0
        self.spawn_timer = 0.0

        # Composants du jeu
        self.player = Player()
        self.enemies = []
        self.timer = Timer()
        self.spawner = EnemySpawner(self.timer)
        self.warning_manager = WarningManager()
        self._last_hp = self.player.hp
        self.collision_manager = CollisionManager()

    def _score_endpoint(self) -> str:
        """
        Endpoint d'API pour poster le score (utilisé seulement côté web/pygbag).
        """
        if IS_WEB:
            try:
                import js  # dispo sous pygbag
                if hasattr(js, "window") and getattr(js.window, "SCORE_ENDPOINT", None):
                    return str(js.window.SCORE_ENDPOINT)
            except Exception:
                pass
        return "http://localhost:8000/api/scores/"

    def _player_name_web(self) -> str:
        """
        Lit un nom joueur côté web depuis localStorage.player_name, sinon 'webplayer'.
        """
        name = "webplayer"
        if IS_WEB:
            try:
                import js
                if js.window.localStorage.getItem("player_name"):
                    name = str(js.window.localStorage.getItem("player_name"))
            except Exception:
                pass
        return name

    def _post_score_web(self):
        """
        Post le score en JSON vers le backend (uniquement sous web via fetch).
        """
        if not IS_WEB:
            return
        try:
            import js  # fourni par pygbag
            payload = {
                "player_name": self._player_name_web(),
                "seconds": float(self.time),
            }
            js.fetch(
                self._score_endpoint(),
                {
                    "method": "POST",
                    "headers": js.Object.fromEntries([["Content-Type", "application/json"]]),
                    "body": js.JSON.stringify(payload),
                    "mode": "cors",
                    "credentials": "omit",
                }
            ).then(lambda resp: None).catch(lambda err: js.console.warn("POST score failed:", err))
        except Exception as e:
            print("POST score failed:", e)

    def set_ai_mode(self, enabled=True):
        self.control_mode = "ai" if enabled else "human"

    def set_ai_action(self, ax, ay):
        self.ai_action = (ax, ay)

    def handle_events(self):
        """Gère les événements"""
        if self.offscreen:
            # Pas d'événements OS en headless
            return
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                
                
                
    def update_spawning(self, dt):
        """Met à jour le système de spawn des ennemis avec AI Director"""
        self.spawn_timer += dt
        if self.spawn_timer >= SPAWN_INTERVAL:
            tag, mult = self.director.decide()

            if tag == "breather":
                pass  # moment de répit
            elif tag in ("dots_small", "dots", "dots_dense"):
                waves = 1 if tag != "dots_dense" else 2
                for i in range(waves):
                    side = random.choice(["left", "right", "top", "bottom"])
                    self.warning_manager.add_warning(side)
                    self.timer.schedule(
                        WARNING_TIME * (i + 1) * (0.5 if tag == "dots_dense" else 1.0),
                        self._spawn_dot_wave,
                        side
                    )

            elif tag in ("arrows_light", "arrows", "arrows_burst"):
                bursts = 1 if tag == "arrows_light" else (2 if tag == "arrows_burst" else 1)
                for _ in range(bursts):
                    self._spawn_arrow_wave()

            elif tag == "block_half":
                self.enemies.extend(self.spawner.spawn_block_half_sweeper())

            elif tag == "block_duo":
                self.enemies.extend(self.spawner.spawn_block_half_sweeper(side="top", direction_right=True))
                self.timer.schedule(
                    0.22,
                    lambda: self.enemies.extend(
                        self.spawner.spawn_block_half_sweeper(side="bottom", direction_right=False)
                    )
                )

            # reset du timer avec éventuelle extension/cooldown
            self.spawn_timer = -SPAWN_INTERVAL * (mult - 1.0)
            
    def _spawn_dot_wave(self, side):
        """Spawn une vague de dots depuis un côté"""
        new_dots = list(self.spawner.spawn_dot_wave_from_side(side))
        self.enemies.extend(new_dots)

    def _spawn_arrow_wave(self):
        """Spawn une vague de flèches"""
        new_arrows = self.spawner.spawn_arrow_wave()
        self.enemies.extend(new_arrows)

    def update_game_objects(self, dt):
        # Player
        if self.control_mode == "human":
            self.player.update(dt)
            self.player.move_with_mouse(dt)
        else:
            self.player.move_with_action(dt, *self.ai_action)
            self.player.update(dt)

        # Ennemis
        for enemy in self.enemies:
            enemy.update(dt, self.time)
        self.enemies = [e for e in self.enemies if e.is_alive()]

        # Systèmes
        self.timer.update(dt)
        self.warning_manager.update(dt)

        # Collisions -> un seul notify_hit
        prev_hp = self.player.hp
        self.collision_manager.check_enemy_collisions(self.enemies, self.player)
        if self.player.hp < prev_hp:
            self.director.notify_hit(prev_hp - self.player.hp)

        # mets à jour le cache HP pour la prochaine frame
        self._last_hp = self.player.hp

        # Mises à jour des métriques IA
        self.director.update_metrics(dt, self.player, self.enemies)

    def render(self):
        """Rendu de tous les éléments"""
        # Fond
        self.screen.fill(COLORS['background'])

        # Zone de jeu
        pygame.draw.rect(self.screen, COLORS['game_box'], GAME_BOX, 2)

        # Ennemis
        for enemy in self.enemies:
            enemy.draw(self.screen)

        # Avertissements
        self.warning_manager.draw(self.screen)

        # Joueur
        self.player.draw(self.screen, self.time)

        # Interface utilisateur
        hp_text = self.font.render(f"HP: {self.player.hp}", True, COLORS['text'])
        self.screen.blit(hp_text, (10, 10))

        # Chronomètre en haut à droite (mm:ss)
        total_seconds = int(self.time)
        minutes = total_seconds // 60
        seconds = total_seconds % 60
        timer_text = self.font.render(f"{minutes:02d}:{seconds:02d}", True, COLORS['text'])
        timer_x = WINDOW_WIDTH - timer_text.get_width() - 10
        self.screen.blit(timer_text, (timer_x, 10))

        # Sévérité
        sev = getattr(self.director, "severity", 0.0)
        if sev < SEVERITY_EASY_THR:
            sev_color = SEVERITY_COLORS["easy"]
        elif sev < SEVERITY_MED_THR:
            sev_color = SEVERITY_COLORS["medium"]
        else:
            sev_color = SEVERITY_COLORS["hard"]

        sev_text = self.font.render(f"SEV: {sev:.2f}", True, sev_color)
        # place à droite, sous le timer
        sev_x = WINDOW_WIDTH - sev_text.get_width() - 10
        self.screen.blit(sev_text, (sev_x, 10 + 4 + self.font.get_height()))

        # Barre horizontale (sous le texte) : fond + remplissage
        bar_w, bar_h = 120, 6
        bar_x = WINDOW_WIDTH - bar_w - 10
        bar_y = 10 + 4 + self.font.get_height() + 4 + self.font.get_height()  # sous "SEV:"
        pygame.draw.rect(self.screen, (60, 60, 70), (bar_x, bar_y, bar_w, bar_h), border_radius=3)
        fill_w = int(bar_w * max(0.0, min(1.0, sev)))
        pygame.draw.rect(self.screen, sev_color, (bar_x, bar_y, fill_w, bar_h), border_radius=3)

        # Pas de flip en offscreen
        if not self.offscreen:
            pygame.display.flip()

    def run(self):
        """
        Boucle principale du jeu (desktop). En offscreen/serveur, on pilote la step dans un thread externe.
        Sur Web (pygbag), la boucle asyncio est ailleurs.
        """
        while self.running:
            dt = self.clock.tick(60) / 1000.0
            self.time += dt

            self.handle_events()
            self.update_spawning(dt)
            self.update_game_objects(dt)
            self.render()

            # Game Over
            if not self.player.is_alive():
                pygame.time.wait(800)
                self.running = False

        # Envoi score (web) + quit propre
        if IS_WEB:
            self._post_score_web()
            pygame.quit()
            return
        else:
            pygame.quit()
            sys.exit()
