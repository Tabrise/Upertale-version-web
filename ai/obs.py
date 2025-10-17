# ai/obs.py
import math
from config import *

def _norm(v, scale): 
    return max(-1.0, min(1.0, v / scale))

def make_observation(player, enemies):
    """
    22 features:
      2 : pos joueur (x,y) normalisées [0,1] centrées -> [-1,1]
      4 : distance aux bords (top,bottom,left,right) normalisées -> [-1,1]
      15: pour les 3 menaces les plus proches: (dx,dy,vx,vy,size) normalisés -> [-1,1]
      1 : densité (nb ennemis normalisé)
    """
    px = (player.position.x - GAME_BOX.left) / GAME_BOX.width
    py = (player.position.y - GAME_BOX.top)  / GAME_BOX.height
    pxn = px * 2 - 1
    pyn = py * 2 - 1

    d_top    = (player.position.y - GAME_BOX.top) / GAME_BOX.height
    d_bottom = (GAME_BOX.bottom - player.position.y) / GAME_BOX.height
    d_left   = (player.position.x - GAME_BOX.left) / GAME_BOX.width
    d_right  = (GAME_BOX.right - player.position.x) / GAME_BOX.width

    # ranger menaces par distance
    threats = []
    for e in enemies:
        # position relative
        dx = (e.x - player.position.x)
        dy = (e.y - player.position.y)
        # vitesse si dispo
        vx = getattr(e, "vx", 0.0)
        vy = getattr(e, "vy", 0.0)
        # "taille" approximative
        if hasattr(e, "radius"):
            size = e.radius
        elif getattr(e, "type", "") == "arrow":
            size = ARROW_HEAD_RADIUS
        elif getattr(e, "type", "") in ("block", "blockhalf", "block_half"):
            size = GAME_BOX.height * 0.25
        else:
            size = 8.0
        dist2 = dx*dx + dy*dy
        threats.append((dist2, dx, dy, vx, vy, size))
    threats.sort(key=lambda t: t[0])
    threats = threats[:3]
    # compléter si <3
    while len(threats) < 3:
        threats.append((1e9, 0, 0, 0, 0, 0))

    feats = [pxn, pyn,
             d_top*2-1, d_bottom*2-1, d_left*2-1, d_right*2-1]

    for _, dx, dy, vx, vy, size in threats:
        feats += [
            _norm(dx, GAME_BOX.width),
            _norm(dy, GAME_BOX.height),
            _norm(vx, GAME_BOX.width),   # vitesses grossièrement normalisées
            _norm(vy, GAME_BOX.height),
            _norm(size, max(GAME_BOX.width, GAME_BOX.height))
        ]

    dens = min(1.0, len(enemies) / 30.0) * 2 - 1
    feats.append(dens)
    return feats
