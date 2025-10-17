#!/usr/bin/env python3
"""
Script pour servir le jeu web localement pour les tests
"""
import http.server
import socketserver
import os
import sys
from pathlib import Path

def main():
    # Vérifier que les fichiers web existent
    web_dir = Path("webapp/build/web")
    if not web_dir.exists():
        print("Erreur: Le répertoire webapp/build/web n'existe pas.")
        print("Exécutez d'abord scripts/build_web.py pour compiler le jeu.")
        sys.exit(1)
    
    # Aller dans le répertoire web
    os.chdir(web_dir)
    
    # Configuration du serveur
    PORT = 8080
    
    class MyHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
        def end_headers(self):
            # Ajouter les headers CORS pour permettre l'intégration avec React
            self.send_header('Access-Control-Allow-Origin', '*')
            self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
            self.send_header('Access-Control-Allow-Headers', 'Content-Type')
            super().end_headers()
    
    try:
        with socketserver.TCPServer(("", PORT), MyHTTPRequestHandler) as httpd:
            print(f"Serveur web démarré sur http://localhost:8080")
            print("Appuyez sur Ctrl+C pour arrêter le serveur")
            print(f"Le jeu est accessible à: http://localhost:8080/index.html")
            httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nServeur arrêté.")
    except Exception as e:
        print(f"Erreur: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
