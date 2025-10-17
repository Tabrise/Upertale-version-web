# Upertale - Jeu Web avec IA

Ce projet est un jeu Python "Upertale" avec une IA intégrée, compilé pour le web avec pygbag et intégré dans une interface React.

## 🎮 Fonctionnalités

- **Jeu principal** : Jeu d'évitement avec ennemis (dots, flèches, blocs)
- **Mode IA** : Intelligence artificielle qui joue automatiquement
- **Mode humain** : Contrôle à la souris
- **Interface web** : Intégration React avec leaderboard
- **Backend API** : Sauvegarde des scores avec Django

## 🚀 Démarrage rapide

### Option 1 : Démarrage automatique (recommandé)
```bash
python scripts/start_all.py
```

### Option 2 : Démarrage manuel

1. **Backend Django** :
```bash
python scripts/start_backend.py
```

2. **Frontend React** :
```bash
python scripts/start_frontend.py
```

3. **Jeu web** :
```bash
python scripts/serve_web.py
```

## 🔧 Résolution du problème "jeu noir"

Si le jeu apparaît noir après "Ready to start", exécutez :
```bash
python scripts/fix_black_screen.py
```

Ce script corrige automatiquement :
- La résolution du canvas (480x360)
- Le fond transparent qui cause le problème
- La configuration pygbag

## 📁 Structure du projet

```
├── upertale/           # Code du jeu principal
├── webapp/             # Version web compilée avec pygbag
├── frontend/           # Interface React
├── backend/            # API Django
├── scripts/            # Scripts utilitaires
└── ai/                 # Code de l'IA
```

## 🎯 URLs d'accès

- **Interface complète** : http://localhost:5173
- **Jeu direct** : http://localhost:8080
- **API backend** : http://localhost:8000

## 🛠️ Développement

### Recompiler le jeu pour le web
```bash
python scripts/build_web.py
```

### Tester le jeu localement
```bash
python scripts/serve_web.py
```

## 🐛 Problèmes courants

1. **Jeu noir** : Exécuter `python scripts/fix_black_screen.py`
2. **Erreur pygbag** : Vérifier que pygbag est installé (`pip install pygbag`)
3. **Erreur React** : Vérifier que npm est installé et faire `npm install` dans frontend/

## 📝 Notes techniques

- Le jeu utilise pygame et est compilé avec pygbag pour le web
- L'IA utilise NEAT (NeuroEvolution of Augmenting Topologies)
- L'interface React communique avec le backend Django via API REST
- Les scores sont sauvegardés en base de données SQLite
