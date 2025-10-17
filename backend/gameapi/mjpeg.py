# stream/mjpeg.py
import io, threading, time
from PIL import Image
import numpy as np
import pygame

from upertale.game import Game

class GameRunner:
    def __init__(self):
        self.game = Game(offscreen=True)
        self.lock = threading.Lock()
        self.latest_jpeg = b""
        self.running = False
        self._thread = None
        # état d'entrée (axes) envoyé par le front
        self.ax = 0.0
        self.ay = 0.0

    def start(self):
        if self.running:
            return
        self.running = True
        self._thread = threading.Thread(target=self.loop, daemon=True)
        self._thread.start()

    def stop(self):
        self.running = False

    def set_axes(self, ax: float, ay: float):
        # clamp
        ax = max(-1.0, min(1.0, ax))
        ay = max(-1.0, min(1.0, ay))
        self.ax, self.ay = ax, ay

    def loop(self):
        g = self.game
        g.set_ai_mode(True)  # on pilote via axes comme "IA"
        target_fps = 60.0
        dt_fixed = 1.0 / target_fps

        while self.running and g.running:
            # appliquer les axes reçus
            g.set_ai_action(self.ax, self.ay)

            # step
            g.time += dt_fixed
            g.update_spawning(dt_fixed)
            g.update_game_objects(dt_fixed)
            g.render()

            # convertir Surface -> JPEG
            arr = pygame.surfarray.array3d(g.screen)  # (w,h,3) en RGB, transposée x,y
            arr = np.rot90(arr, 3)[:, ::-1, :]  # corriger orientation (selon build)
            img = Image.fromarray(arr, mode="RGB")
            buf = io.BytesIO()
            img.save(buf, format="JPEG", quality=75)
            jpeg = buf.getvalue()

            with self.lock:
                self.latest_jpeg = jpeg

            # tempo
            time.sleep(dt_fixed)

        self.running = False

# Singleton global
game_runner = GameRunner()
