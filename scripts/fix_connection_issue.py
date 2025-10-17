#!/usr/bin/env python3
"""
Script pour corriger le problème de connexion localhost:8000
"""
import os
import re
from pathlib import Path

def fix_connection_issue(html_path):
    """Corrige le problème de connexion dans le fichier HTML"""
    
    if not html_path.exists():
        print(f"Erreur: Le fichier {html_path} n'existe pas")
        return False
    
    # Lire le contenu
    with open(html_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Corrections à appliquer
    fixes = [
        # 1. Forcer l'utilisation du CDN au lieu de localhost
        (r'http://localhost:8000', 'https://pygame-web.github.io/archives/0.9/'),
        
        # 2. Corriger la configuration pour éviter les téléchargements locaux
        (r'"archive" : "webapp"', '"archive" : "webapp"'),
        
        # 3. Ajouter une configuration pour forcer l'utilisation du CDN
        (r'config = \{', '''config = {
    // Force l'utilisation du CDN
    force_cdn: true,
    local_packages: false,''')
    ]
    
    # Appliquer les corrections
    for pattern, replacement in fixes:
        content = re.sub(pattern, replacement, content)
    
    # Ajouter du code JavaScript pour corriger les URLs dynamiquement
    js_fix = '''
    // Fix pour les URLs de téléchargement
    if (typeof window !== 'undefined' && window.Module) {
        const original_fetch = window.fetch;
        window.fetch = function(url, options) {
            if (typeof url === 'string' && url.includes('localhost:8000')) {
                url = url.replace('localhost:8000', 'https://pygame-web.github.io/archives/0.9');
                console.log('URL corrigée:', url);
            }
            return original_fetch.call(this, url, options);
        };
    }
    '''
    
    # Insérer le fix JavaScript avant la fermeture du script
    content = content.replace('</script>', js_fix + '\n</script>')
    
    # Sauvegarder le fichier corrigé
    with open(html_path, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"Fichier {html_path} corrige avec succes!")
    return True

def main():
    print("Correction du probleme de connexion localhost:8000")
    print("=" * 50)
    
    # Chemins des fichiers HTML à corriger
    html_files = [
        Path("webapp/build/web/index.html"),
        Path("frontend/public/game/index.html")
    ]
    
    success_count = 0
    for html_path in html_files:
        if html_path.exists():
            if fix_connection_issue(html_path):
                success_count += 1
        else:
            print(f"Fichier {html_path} non trouve, ignore.")
    
    if success_count > 0:
        print(f"\n{success_count} fichier(s) HTML corrige(s) avec succes!")
        print("Le probleme de connexion devrait maintenant etre resolu.")
        print("Rechargez la page dans votre navigateur pour voir les changements.")
    else:
        print("Aucun fichier HTML trouve a corriger.")

if __name__ == "__main__":
    main()
