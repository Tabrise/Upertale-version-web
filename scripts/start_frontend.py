#!/usr/bin/env python3
"""
Script pour démarrer le frontend React
"""
import subprocess
import sys
import os
from pathlib import Path

def main():
    frontend_dir = Path("frontend")
    
    if not frontend_dir.exists():
        print("Erreur: Le répertoire frontend n'existe pas")
        sys.exit(1)
    
    # Aller dans le répertoire frontend
    os.chdir(frontend_dir)
    
    try:
        print("Démarrage du serveur de développement React...")
        print("Le frontend sera accessible sur http://localhost:5173")
        print("Appuyez sur Ctrl+C pour arrêter le serveur")
        
        # Démarrer le serveur de développement Vite
        subprocess.run([sys.executable, "-m", "npm", "run", "dev"], check=True)
        
    except subprocess.CalledProcessError as e:
        print(f"Erreur lors du démarrage du frontend: {e}")
        print("Assurez-vous que npm est installé et que les dépendances sont installées (npm install)")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\nServeur frontend arrêté.")
    except Exception as e:
        print(f"Erreur: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
