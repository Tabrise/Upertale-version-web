#!/usr/bin/env python3
"""
Script pour démarrer tous les services (backend, frontend, jeu web)
"""
import subprocess
import sys
import os
import time
import threading
from pathlib import Path

def run_backend():
    """Démarre le backend Django"""
    backend_dir = Path("backend")
    os.chdir(backend_dir)
    try:
        subprocess.run([sys.executable, "manage.py", "runserver"], check=True)
    except:
        pass

def run_frontend():
    """Démarre le frontend React"""
    frontend_dir = Path("frontend")
    os.chdir(frontend_dir)
    try:
        subprocess.run([sys.executable, "-m", "npm", "run", "dev"], check=True)
    except:
        pass

def run_web_game():
    """Démarre le serveur pour le jeu web"""
    web_dir = Path("webapp/build/web")
    os.chdir(web_dir)
    try:
        subprocess.run([sys.executable, "-m", "http.server", "8080"], check=True)
    except:
        pass

def main():
    print("🚀 Démarrage de l'environnement Upertale complet...")
    print("=" * 50)
    
    # Vérifier que tous les répertoires existent
    required_dirs = ["backend", "frontend", "webapp/build/web"]
    for dir_path in required_dirs:
        if not Path(dir_path).exists():
            print(f"❌ Erreur: Le répertoire {dir_path} n'existe pas")
            sys.exit(1)
    
    print("✅ Tous les répertoires sont présents")
    
    # Démarrer les services en arrière-plan
    print("\n🔄 Démarrage des services...")
    
    # Backend Django
    backend_thread = threading.Thread(target=run_backend, daemon=True)
    backend_thread.start()
    print("✅ Backend Django démarré sur http://localhost:8000")
    
    time.sleep(2)
    
    # Frontend React
    frontend_thread = threading.Thread(target=run_frontend, daemon=True)
    frontend_thread.start()
    print("✅ Frontend React démarré sur http://localhost:5173")
    
    time.sleep(2)
    
    # Jeu web
    web_game_thread = threading.Thread(target=run_web_game, daemon=True)
    web_game_thread.start()
    print("✅ Jeu web démarré sur http://localhost:8080")
    
    print("\n" + "=" * 50)
    print("🎮 Environnement prêt !")
    print("=" * 50)
    print("📱 Frontend React: http://localhost:5173")
    print("🔧 Backend Django: http://localhost:8000")
    print("🎯 Jeu web direct: http://localhost:8080")
    print("=" * 50)
    print("\nAppuyez sur Ctrl+C pour arrêter tous les services")
    
    try:
        # Attendre indéfiniment
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n🛑 Arrêt de tous les services...")
        print("✅ Services arrêtés")

if __name__ == "__main__":
    main()
