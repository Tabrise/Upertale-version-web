# upertale/director.py
import random
from collections import deque
from upertale.config import *

class EMA:
    def __init__(self, alpha=0.2):
        self.a = alpha
        self.v = None
    def add(self, x):
        self.v = x if self.v is None else (1 - self.a) * self.v + self.a * x
        return self.v if self.v is not None else 0.0
    def value(self, default=0.0):
        return default if self.v is None else self.v

class Director:
    def __init__(self):
        # métriques gardées si tu veux les réutiliser ailleurs
        self.movement_ema = EMA(0.15)
        self.pressure_ema = EMA(0.2)

        # horloge “depuis la dernière baffe” (pour espacer un peu)
        self.time_since_hit = 999.0

        # NOUVEAU: sévérité comme état interne
        self.severity = AI_SEVERITY_MIN

        self.recent = deque(maxlen=4)
        self._prev_player_pos = None

    def notify_hit(self, dmg=1):
        # baisse brutale de la sévérité puis clamp
        drop = AI_SEVERITY_HIT_DROP * max(1, dmg)
        self.severity = max(AI_SEVERITY_MIN, self.severity - drop)
        self.time_since_hit = 0.0

    def _get_player_xy(self, player):
        if hasattr(player, "position"):
            p = player.position
            try: return float(p.x), float(p.y)
            except AttributeError: return float(p[0]), float(p[1])
        if hasattr(player, "pos"):
            p = player.pos
            try: return float(p.x), float(p.y)
            except AttributeError: return float(p[0]), float(p[1])
        return float(getattr(player, "x")), float(getattr(player, "y"))

    def update_metrics(self, dt, player, enemies):
        self.time_since_hit += dt

        # vitesse (si tu veux un jour l’utiliser)
        px, py = self._get_player_xy(player)
        speed = 0.0
        if self._prev_player_pos is not None and dt > 0:
            dx = px - self._prev_player_pos[0]; dy = py - self._prev_player_pos[1]
            speed = (dx*dx + dy*dy) ** 0.5 / dt
        self._prev_player_pos = (px, py)
        norm_speed = min(1.0, (speed / max(1.0, GAME_BOX.width)) * 3.0)
        self.movement_ema.add(norm_speed)

        # pression (utile pour freiner la croissance si c’est déjà blindé)
        near = 0
        near_r2 = (min(GAME_BOX.width, GAME_BOX.height) * 0.33) ** 2
        for e in enemies:
            dx = e.x - px; dy = e.y - py
            if dx*dx + dy*dy <= near_r2: near += 1
        pressure = 0.5 * len(enemies) + 0.8 * near
        self.pressure_ema.add(pressure)

        # NOUVEAU: croissance de sévérité par seconde
        damp = 1.0
        if pressure > AI_PRESSURE_DAMP_START:
            # freine la croissance quand c'est déjà chargé, linéairement jusqu'à AI_PRESSURE_DAMP_MAX
            span = max(1.0, AI_MAX_PRESSURE - AI_PRESSURE_DAMP_START)
            x = min(1.0, (pressure - AI_PRESSURE_DAMP_START) / span)
            damp = 1.0 - x * AI_PRESSURE_DAMP_MAX

        self.severity += AI_SEVERITY_GROWTH_S * damp * dt
        self.severity = max(AI_SEVERITY_MIN, min(AI_SEVERITY_MAX, self.severity))

    def decide(self):
        sev = self.severity
        press = self.pressure_ema.value(0.0)

        # sélection de pattern selon des paliers de sévérité
        if sev < 0.30:
            tag_pool = ["breather", "dots_small", "arrows_light"]
        elif sev < 0.60:
            tag_pool = ["dots", "arrows", "block_half"]
        else:
            tag_pool = ["dots_dense", "arrows_burst", "block_duo"]

        # éviter la répétition bête
        candidates = [t for t in tag_pool if t not in self.recent] or tag_pool
        tag = random.choice(candidates)
        self.recent.append(tag)

        # espacement: un petit souffle juste après un hit
        hit_cool = 1.0 + max(0.0, (AI_HIT_COOLDOWN - min(AI_HIT_COOLDOWN, self.time_since_hit))) / AI_HIT_COOLDOWN * 0.45
        # si pression élevée, espace un poil (mais n’écrase pas tout)
        pressure_cool = 1.0 + max(0.0, (press - AI_PRESSURE_SOFTCAP) / max(1.0, AI_MAX_PRESSURE)) * 0.25

        interval_mult = min(AI_INTERVAL_MULT_MAX, hit_cool * pressure_cool)
        return tag, interval_mult
