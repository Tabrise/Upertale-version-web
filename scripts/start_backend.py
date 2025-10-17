#!/usr/bin/env python3
"""
Script pour démarrer le backend Django
"""
import subprocess
import sys
import os
from pathlib import Path

def main():
    backend_dir = Path("backend")
    
    if not backend_dir.exists():
        print("Erreur: Le répertoire backend n'existe pas")
        sys.exit(1)
    
    # Aller dans le répertoire backend
    os.chdir(backend_dir)
    
    try:
        print("Démarrage du serveur Django...")
        print("Le backend sera accessible sur http://localhost:8000")
        print("Appuyez sur Ctrl+C pour arrêter le serveur")
        
        # Démarrer le serveur Django
        subprocess.run([sys.executable, "manage.py", "runserver"], check=True)
        
    except subprocess.CalledProcessError as e:
        print(f"Erreur lors du démarrage du backend: {e}")
        print("Assurez-vous que Django est installé et que les migrations sont appliquées")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\nServeur backend arrêté.")
    except Exception as e:
        print(f"Erreur: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
