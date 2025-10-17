# upertale/game.py
"""
Classe Game principale - Orchestrateur du jeu
"""
import os
import random
import pygame
import sys
from typing import Optional
from PIL import Image

IS_WEB = (sys.platform == "emscripten")

from upertale.config import *
from upertale.player import Player
from upertale.utils import Timer, EnemySpawner, CollisionManager, WarningManager
from upertale.director import Director


class Game:
    """Classe principale du jeu"""

    def __init__(self, offscreen: bool = False):
        # --- Mode d'affichage ---
        self.offscreen = bool(offscreen)

        # --- Modes de contrôle ---
        self.control_mode = "human"   # "human" | "ai" | "remote"
        self.ai_action = (0.0, 0.0)   # dernière action IA (ax, ay)
        self.remote_ax = 0.0
        self.remote_ay = 0.0
        self.remote_target = None     # (x, y) en pixels du jeu

        # --- Init Pygame ---
        pygame.init()
        pygame.font.init()

        # souris seulement si PAS offscreen et PAS web
        if not self.offscreen and not IS_WEB:
            pygame.event.set_grab(True)
            pygame.mouse.set_visible(False)

        if self.offscreen:
            # Pas de fenêtre : on dessine dans une Surface mémoire
            self.screen = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
            self.clock = pygame.time.Clock()
        else:
            self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
            self.clock = pygame.time.Clock()

        self.font = pygame.font.Font(None, 22)  # police embarquée (ok web/offscreen)

        self.director = Director()

        # --- État du jeu ---
        self.running = True
        self.time = 0.0
        self.spawn_timer = 0.0

        # --- Composants du jeu ---
        self.player = Player()
        self.enemies = []
        self.timer = Timer()
        self.spawner = EnemySpawner(self.timer)
        self.warning_manager = WarningManager()
        self._last_hp = self.player.hp
        self.collision_manager = CollisionManager()

    # =========================
    # Helpers Web / Score POST
    # =========================
    def _score_endpoint(self) -> str:
        """Endpoint API pour poster le score (utilisé côté web)."""
        if IS_WEB:
            try:
                import js  # dispo sous pygbag
                if hasattr(js, "window") and getattr(js.window, "SCORE_ENDPOINT", None):
                    return str(js.window.SCORE_ENDPOINT)
            except Exception:
                pass
        # fallback dev local
        return "http://localhost:8000/api/scores/"

    def _player_name_web(self) -> str:
        """Lit un nom joueur côté web depuis localStorage.player_name."""
        name = "webplayer"
        if IS_WEB:
            try:
                import js
                val = js.window.localStorage.getItem("player_name")
                if val:
                    name = str(val)
            except Exception:
                pass
        return name

    def _post_score_web(self):
        """POST du score (web via fetch). Fire-and-forget."""
        if not IS_WEB:
            return
        try:
            import js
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

    # =========================
    # API contrôle IA / humain / remote
    # =========================
    def set_mode(self, mode: str):
        if mode in ("human", "ai", "remote"):
            self.control_mode = mode

    def set_ai_action(self, ax: float, ay: float):
        self.ai_action = (float(ax), float(ay))

    def set_remote_action(self, ax: float, ay: float):
        """Contrôle relatif (accélérations normalisées [-1, 1])."""
        self.remote_ax = max(-1.0, min(1.0, float(ax)))
        self.remote_ay = max(-1.0, min(1.0, float(ay)))

    def set_remote_target(self, x: float, y: float):
        """Contrôle absolu : cible en pixels dans la zone de jeu."""
        self.remote_target = (float(x), float(y))

    def clear_remote_target(self):
        self.remote_target = None

    # =========================
    # Boucle de jeu / systèmes
    # =========================
    def handle_events(self):
        """Gère les événements (fenêtré uniquement)."""
        if self.offscreen:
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

        elif self.control_mode == "ai":
            self.player.move_with_action(dt, *self.ai_action)
            self.player.update(dt)

        elif self.control_mode == "remote":
            if self.remote_target is not None:
                px, py = self.player.pos
                tx, ty = self.remote_target
                dx, dy = (tx - px), (ty - py)
                n = (dx*dx + dy*dy) ** 0.5
                if n > 1e-6:
                    ax, ay = dx / n, dy / n
                else:
                    ax = ay = 0.0
                self.player.move_with_action(dt, ax, ay)
            else:
                self.player.move_with_action(dt, self.remote_ax, self.remote_ay)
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

        self._last_hp = self.player.hp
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
        sev_x = WINDOW_WIDTH - sev_text.get_width() - 10
        self.screen.blit(sev_text, (sev_x, 10 + 4 + self.font.get_height()))

        # Barre horizontale
        bar_w, bar_h = 120, 6
        bar_x = WINDOW_WIDTH - bar_w - 10
        bar_y = 10 + 4 + self.font.get_height() + 4 + self.font.get_height()
        pygame.draw.rect(self.screen, (60, 60, 70), (bar_x, bar_y, bar_w, bar_h), border_radius=3)
        fill_w = int(bar_w * max(0.0, min(1.0, sev)))
        pygame.draw.rect(self.screen, sev_color, (bar_x, bar_y, fill_w, bar_h), border_radius=3)

        if not self.offscreen:
            pygame.display.flip()

    def run(self, record_gif_path: Optional[str] = None, record_fps: int = 30):
        """
        Boucle principale du jeu (desktop).
        Sur Web/streaming, la boucle est gérée ailleurs.
        """
        # Enregistrement GIF (desktop uniquement)
        do_record = bool(record_gif_path) and (not IS_WEB) and (record_fps > 0)
        frames = [] if do_record else None
        capture_interval = (1.0 / float(record_fps)) if do_record else 0.0
        capture_acc = 0.0

        while self.running:
            dt = self.clock.tick(60) / 1000.0
            self.time += dt

            self.handle_events()
            self.update_spawning(dt)
            self.update_game_objects(dt)
            self.render()

            # Capture écran pour GIF si demandé
            if do_record:
                capture_acc += dt
                if capture_acc + 1e-6 >= capture_interval:
                    capture_acc = 0.0
                    surface = self.screen
                    raw = pygame.image.tostring(surface, "RGB")
                    img = Image.frombytes("RGB", surface.get_size(), raw)
                    frames.append(img)

            # Game Over
            if not self.player.is_alive():
                pygame.time.wait(800)
                self.running = False

        # Sauvegarde GIF si nécessaire
        if do_record and frames:
            out_path = os.path.abspath(record_gif_path)
            out_dir = os.path.dirname(out_path)
            if out_dir and not os.path.isdir(out_dir):
                os.makedirs(out_dir, exist_ok=True)
            duration_ms = int(1000.0 / float(record_fps))
            try:
                if len(frames) == 1:
                    frames[0].save(out_path)
                else:
                    frames[0].save(out_path, save_all=True, append_images=frames[1:],
                                   optimize=False, duration=duration_ms, loop=0, disposal=2)
                print(f"[REC] GIF enregistré: {out_path} ({len(frames)} frames @ {record_fps} fps)")
            except Exception as e:
                print(f"[REC] Échec enregistrement GIF: {e}")

        # Envoi score (web) + quit propre
        if IS_WEB:
            self._post_score_web()
            pygame.quit()
            return
        else:
            pygame.quit()
            sys.exit()
