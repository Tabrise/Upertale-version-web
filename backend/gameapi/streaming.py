# backend/gameapi/streaming.py
import threading, time, io
from PIL import Image
import pygame
from upertale.game import Game

class GameRunner:
    def __init__(self):
        self.game = None
        self.running = False
        self.thread = None
        
        self.lock = threading.Lock()
        self.state_lock = threading.Lock()
        self.last_state = {"running": False, "time": 0.0, "hp": 0}
         
        self.mode = "remote"
        self.ax = 0.0
        self.ay = 0.0
        self.target = None

    def start(self):
        if self.running:
            return
        self.running = True
        self.thread = threading.Thread(target=self._loop, name="GameRunner", daemon=True)
        self.thread.start()

    def stop(self):
        self.running = False
        if self.game:
            self.game.running = False

    def get_state(self):
        if self.game:
            return {"running": bool(self.running and self.game.running),
                    "time": float(self.game.time),
                    "hp": int(self.game.player.hp)}
        return {"running": False, "time": 0.0, "hp": 0}

    # --- contrôle ---
    def set_mode(self, mode: str):
        with self.lock:
            self.mode = mode

    def set_ai(self, ax: float, ay: float):
        with self.lock:
            self.ax, self.ay = float(ax), float(ay)
            self.target = None

    def set_target(self, x: float, y: float):
        with self.lock:
            self.target = (float(x), float(y))

    def clear_target(self):
        with self.lock:
            self.target = None

    def _apply_controls(self):
        with self.lock:
            mode = self.mode
            ax, ay = self.ax, self.ay
            target = self.target

        self.game.set_mode(mode)
        if mode == "ai":
            self.game.set_ai_action(ax, ay)
        elif mode == "remote":
            if target is not None:
                self.game.set_remote_target(*target)
            else:
                self.game.clear_remote_target()
                self.game.set_remote_action(ax, ay)
    
    def _update_state(self):
        with self.state_lock:
            self.last_state = {
                "running": bool(self.running and self.game and self.game.running),
                "time": float(self.game.time if self.game else 0.0),
                "hp": int(self.game.player.hp if self.game and self.game.player else 0),
            }

    def get_state(self):
        with self.state_lock:
            return dict(self.last_state)

    def _loop(self):
        pygame.init()
        self.game = Game(offscreen=True)
        self.game.set_mode("remote")
        clock = pygame.time.Clock()

        while self.running and self.game and self.game.running:
            dt = clock.tick(60) / 1000.0
            self.game.time += dt

            self._apply_controls()
            self.game.handle_events()
            self.game.update_spawning(dt)
            self.game.update_game_objects(dt)
             # Stop auto si mort
            if self.game.player.hp <= 0:
                self.game.running = False
                self.running = False
                
            self.game.render()
            self._update_state()
            
        self._update_state()
        pygame.quit()

    def mjpeg_generator(self):
        boundary = b"--frame"
        # petit délai pour laisser le jeu faire un 1er rendu
        time.sleep(0.03)
        while self.running and self.game:
            surf = self.game.screen
            width, height = surf.get_size()

            # Surface -> JPEG
            data = pygame.image.tostring(surf, "RGB")
            img = Image.frombytes("RGB", (width, height), data)
            buf = io.BytesIO()
            img.save(buf, format="JPEG", quality=80, optimize=True)
            frame = buf.getvalue()

            # une part multipart
            yield boundary + b"\r\n"
            yield b"Content-Type: image/jpeg\r\n"
            yield b"Content-Length: " + str(len(frame)).encode() + b"\r\n\r\n"
            yield frame + b"\r\n"

            # un poil de souffle pour ne pas saturer
            time.sleep(0.005)
