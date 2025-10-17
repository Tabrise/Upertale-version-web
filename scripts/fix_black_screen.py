#!/usr/bin/env python3
"""
Script pour corriger le problème du jeu noir dans le fichier HTML existant
"""
import os
import re
from pathlib import Path

def fix_html_file(html_path):
    """Corrige le fichier HTML pour éviter le fond noir"""
    
    if not html_path.exists():
        print(f"Erreur: Le fichier {html_path} n'existe pas")
        return False
    
    # Lire le contenu
    with open(html_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Corrections à appliquer
    fixes = [
        # 1. Corriger la résolution
        (r'WIDTH=1024\s*#.*', 'WIDTH=480  # Largeur du jeu'),
        (r'HEIGHT=600\s*#.*', 'HEIGHT=360  # Hauteur du jeu'),
        
        # 2. Supprimer le colorkey transparent
        (r'screen\.set_colorkey\(\s*\(0,0,0,0\)\s*,\s*pygame\.RLEACCEL\s*\)', ''),
        
        # 3. Remplacer les fonds transparents par la couleur du jeu
        (r'screen\.fill\(\s*\(0,0,0,0\)\s*\)', 'screen.fill( (16,16,20) )  # Couleur de fond du jeu'),
        
        # 4. Corriger le CSS du canvas
        (r'background-color:\s*transparent;', 'background-color: #101014;'),
        
        # 5. Corriger la fonction compose pour éviter le chromakey
        (r'window\.chromakey\(None,\s*\*screen\.get_colorkey\(\),\s*40\)', 'window.chromakey(None, 0, 0, 0, 0)'),
    ]
    
    # Appliquer les corrections
    for pattern, replacement in fixes:
        content = re.sub(pattern, replacement, content)
    
    # Sauvegarder le fichier corrigé
    with open(html_path, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"Fichier {html_path} corrigé avec succès!")
    return True

def main():
    # Chemins des fichiers HTML à corriger
    html_files = [
        Path("webapp/build/web/index.html"),
        Path("frontend/public/game/index.html")
    ]
    
    success_count = 0
    for html_path in html_files:
        if html_path.exists():
            if fix_html_file(html_path):
                success_count += 1
        else:
            print(f"Fichier {html_path} non trouvé, ignoré.")
    
    if success_count > 0:
        print(f"\n{success_count} fichier(s) HTML corrigé(s) avec succès!")
        print("Le problème du jeu noir devrait maintenant être résolu.")
    else:
        print("Aucun fichier HTML trouvé à corriger.")

if __name__ == "__main__":
    main()
