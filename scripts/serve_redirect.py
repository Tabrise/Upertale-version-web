#!/usr/bin/env python3
"""
Script pour servir un serveur de redirection sur le port 8000
"""
import http.server
import socketserver
import urllib.request
import urllib.parse
import os
from pathlib import Path

class RedirectHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        # Si la requête est pour un fichier .whl ou autre ressource Pygame
        if self.path.startswith('/archives/'):
            # Rediriger vers le CDN Pygame
            cdn_url = f"https://pygame-web.github.io{self.path}"
            print(f"Redirection: {self.path} -> {cdn_url}")
            
            try:
                # Télécharger depuis le CDN
                with urllib.request.urlopen(cdn_url) as response:
                    content = response.read()
                    content_type = response.headers.get('Content-Type', 'application/octet-stream')
                
                # Envoyer la réponse
                self.send_response(200)
                self.send_header('Content-Type', content_type)
                self.send_header('Content-Length', str(len(content)))
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(content)
                
            except Exception as e:
                print(f"Erreur lors du téléchargement de {cdn_url}: {e}")
                self.send_error(404, f"Resource not found: {self.path}")
        else:
            # Pour les autres requêtes, servir normalement
            super().do_GET()

def main():
    PORT = 8000
    
    print(f"Serveur de redirection demarre sur http://localhost:{PORT}")
    print("Ce serveur redirige les requetes Pygame vers le CDN officiel")
    print("Appuyez sur Ctrl+C pour arreter le serveur")
    
    try:
        with socketserver.TCPServer(("", PORT), RedirectHandler) as httpd:
            httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nServeur arrete.")
    except Exception as e:
        print(f"Erreur: {e}")

if __name__ == "__main__":
    main()
