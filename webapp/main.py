import sys
import asyncio
import os

# Ajouter le répertoire parent au path pour importer upertale
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from upertale.game import Game

IS_WEB = (sys.platform == "emscripten")

async def web_loop(mode="human"):
    g = Game()
    if mode == "ai":
        g.set_ai_mode(True)
    g.running = True
    
    # Attendre un peu pour que le canvas soit prêt
    await asyncio.sleep(0.1)
    
    while g.running:
        dt = g.clock.tick(60) / 1000.0
        g.time += dt
        g.handle_events()
        g.update_spawning(dt)
        g.update_game_objects(dt)
        g.render()
        await asyncio.sleep(0)

def desktop_main():
    g = Game()
    g.run()

if __name__ == "__main__":
    mode = "human"
    # lire argv passé par l’URL : index.html?argv=ai ou ?argv=play
    if len(sys.argv) > 1:
        mode = sys.argv[1]
    if IS_WEB:
        asyncio.run(web_loop(mode))
    else:
        desktop_main()