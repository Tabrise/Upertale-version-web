#!/usr/bin/env python3
"""
Script pour démarrer les serveurs nécessaires
"""
import subprocess
import sys
import os
import time
import threading
from pathlib import Path

def run_redirect_server():
    """Démarre le serveur de redirection sur le port 8000"""
    try:
        subprocess.run([sys.executable, "scripts/serve_redirect.py"], check=True)
    except:
        pass

def run_web_game():
    """Démarre le serveur pour le jeu web sur le port 8080"""
    try:
        subprocess.run([sys.executable, "scripts/serve_web.py"], check=True)
    except:
        pass

def main():
    print("Demarrage des serveurs pour Upertale")
    print("=" * 50)
    
    # Vérifier que les fichiers existent
    if not Path("webapp/build/web").exists():
        print("Erreur: Le jeu n'est pas compile. Executez d'abord:")
        print("python scripts/rebuild_game.py")
        sys.exit(1)
    
    print("Demarrage des services...")
    
    # Serveur de redirection (port 8000)
    redirect_thread = threading.Thread(target=run_redirect_server, daemon=True)
    redirect_thread.start()
    print("Serveur de redirection demarre sur http://localhost:8000")
    
    time.sleep(2)
    
    # Serveur du jeu (port 8080)
    web_game_thread = threading.Thread(target=run_web_game, daemon=True)
    web_game_thread.start()
    print("Serveur du jeu demarre sur http://localhost:8080")
    
    print("\n" + "=" * 50)
    print("Serveurs prets !")
    print("=" * 50)
    print("Jeu web: http://localhost:8080")
    print("Redirection Pygame: http://localhost:8000")
    print("=" * 50)
    print("\nAppuyez sur Ctrl+C pour arreter tous les serveurs")
    
    try:
        # Attendre indéfiniment
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nArret de tous les serveurs...")
        print("Serveurs arretes")

if __name__ == "__main__":
    main()
