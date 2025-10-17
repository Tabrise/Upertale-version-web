#!/usr/bin/env python3
"""
Script pour compiler le jeu Upertale pour le web avec pygbag
"""
import os
import sys
import subprocess
import shutil
from pathlib import Path

def main():
    # Vérifier que nous sommes dans le bon répertoire
    if not os.path.exists("webapp/main.py"):
        print("Erreur: Ce script doit être exécuté depuis la racine du projet")
        sys.exit(1)
    
    # Nettoyer le build précédent
    if os.path.exists("webapp/build"):
        print("Nettoyage du build précédent...")
        shutil.rmtree("webapp/build")
    
    # Aller dans le répertoire webapp
    os.chdir("webapp")
    
    try:
        # Compiler avec pygbag
        print("Compilation avec pygbag...")
        cmd = [
            sys.executable, "-m", "pygbag", 
            "--title", "Upertale Game",
            "--width", "480",
            "--height", "360", 
            "--archive", "webapp",
            "--cdn", "https://pygame-web.github.io/archives/0.9/",
            "--ume_block", "1",
            "--can_close", "0",
            "--gui_debug", "0",
            "--user_canvas", "0",
            "--user_canvas_managed", "0",
            "--_sdl2", "canvas",
            "--xtermjs", "0",
            "--PYBUILD", "3.12",
            "main.py"
        ]
        
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        print("Compilation réussie!")
        print(result.stdout)
        
        # Copier les fichiers vers le frontend
        print("Copie des fichiers vers le frontend...")
        web_files = Path("build/web")
        frontend_game = Path("../frontend/public/game")
        
        # Créer le répertoire de destination
        frontend_game.mkdir(parents=True, exist_ok=True)
        
        # Copier tous les fichiers
        for file_path in web_files.iterdir():
            if file_path.is_file():
                shutil.copy2(file_path, frontend_game / file_path.name)
        
        print("Fichiers copiés vers frontend/public/game/")
        print("Le jeu est maintenant prêt à être servi par le frontend React!")
        
    except subprocess.CalledProcessError as e:
        print(f"Erreur lors de la compilation: {e}")
        print(f"Sortie d'erreur: {e.stderr}")
        sys.exit(1)
    except Exception as e:
        print(f"Erreur: {e}")
        sys.exit(1)
    finally:
        # Retourner au répertoire racine
        os.chdir("..")

if __name__ == "__main__":
    main()
