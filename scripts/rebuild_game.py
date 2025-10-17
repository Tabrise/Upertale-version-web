#!/usr/bin/env python3
"""
Script pour recompiler le jeu avec tous les fichiers nécessaires
"""
import os
import sys
import shutil
import subprocess
from pathlib import Path

def copy_upertale_to_webapp():
    """Copie le module upertale dans webapp pour la compilation"""
    print("Copie du module upertale vers webapp...")
    
    # Créer le répertoire upertale dans webapp
    webapp_upertale = Path("webapp/upertale")
    webapp_upertale.mkdir(exist_ok=True)
    
    # Copier tous les fichiers du module upertale
    source_upertale = Path("upertale")
    for file_path in source_upertale.iterdir():
        if file_path.is_file() and file_path.suffix == '.py':
            shutil.copy2(file_path, webapp_upertale / file_path.name)
            print(f"  Copie: {file_path.name}")
    
    # Créer __init__.py
    init_file = webapp_upertale / "__init__.py"
    init_file.write_text("# Module upertale pour webapp\n")
    print("  Cree: __init__.py")

def clean_build():
    """Nettoie le build précédent"""
    print("Nettoyage du build precedent...")
    if Path("webapp/build").exists():
        shutil.rmtree("webapp/build")
        print("  Build nettoye")

def compile_with_pygbag():
    """Compile le jeu avec pygbag"""
    print("Compilation avec pygbag...")
    
    # Aller dans le répertoire webapp
    os.chdir("webapp")
    
    try:
        # Commande de compilation (arguments corrigés pour pygbag 0.9.2)
        cmd = [
            sys.executable, "-m", "pygbag",
            "--title", "Upertale Game",
            "--width", "480", 
            "--height", "360",
            "--archive",
            "--cdn", "https://pygame-web.github.io/archives/0.9/",
            "--ume_block", "1",
            "--can_close", "0", 
            "--PYBUILD", "3.12",
            "main.py"
        ]
        
        print(f"  Execution: {' '.join(cmd)}")
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        print("  Compilation reussie!")
        
        if result.stdout:
            print("  Sortie:", result.stdout[:500] + "..." if len(result.stdout) > 500 else result.stdout)
            
    except subprocess.CalledProcessError as e:
        print(f"  Erreur de compilation: {e}")
        if e.stderr:
            print(f"  Erreur: {e.stderr}")
        return False
    finally:
        # Retourner au répertoire racine
        os.chdir("..")
    
    return True

def copy_to_frontend():
    """Copie les fichiers compilés vers le frontend"""
    print("Copie vers le frontend...")
    
    web_files = Path("webapp/build/web")
    frontend_game = Path("frontend/public/game")
    
    if not web_files.exists():
        print("  Repertoire webapp/build/web non trouve")
        return False
    
    # Créer le répertoire de destination
    frontend_game.mkdir(parents=True, exist_ok=True)
    
    # Copier tous les fichiers
    for file_path in web_files.iterdir():
        if file_path.is_file():
            shutil.copy2(file_path, frontend_game / file_path.name)
            print(f"  Copie: {file_path.name}")
    
    return True

def main():
    print("Reconstruction complete du jeu Upertale")
    print("=" * 50)
    
    # Vérifier que nous sommes dans le bon répertoire
    if not Path("upertale").exists():
        print("Erreur: Ce script doit etre execute depuis la racine du projet")
        sys.exit(1)
    
    try:
        # Étapes de reconstruction
        copy_upertale_to_webapp()
        clean_build()
        
        if compile_with_pygbag():
            if copy_to_frontend():
                print("\n" + "=" * 50)
                print("Reconstruction terminee avec succes!")
                print("=" * 50)
                print("Le jeu est maintenant disponible dans frontend/public/game/")
                print("Vous pouvez maintenant demarrer le serveur avec:")
                print("   python scripts/serve_web.py")
            else:
                print("Erreur lors de la copie vers le frontend")
        else:
            print("Erreur lors de la compilation")
            
    except Exception as e:
        print(f"Erreur: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
