# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Bot Python pour automatiser la récolte de ressources dans Dofus. Plateforme Windows avec humanisation avancée (anti-détection).

**⚠️ AVERTISSEMENT** : Toujours rappeler les risques de ban avant d'ajouter une fonctionnalité ou de modifier le code.

## Commands

```bash
# Lancer la version console
python main.py

# Lancer la version graphique (recommandée)
python gui.py

# Installer les dépendances de base
pip install pyautogui keyboard pillow

# Optionnel : capture de fenêtre spécifique
pip install pygetwindow
```

## Architecture

```
bot/
├── config.py          # Constantes et paramètres (modifier ici, pas ailleurs)
├── humanisation.py    # Anti-détection : Bézier, délais gaussiens, tremblements
├── detection.py       # Capture écran, comparaison images, détection couleur
├── recolte.py         # Logique principale : boucle, sessions, pauses, internet
├── main.py            # Interface console avec menu texte
├── gui.py             # Interface graphique tkinter (thème sombre)
├── positions.json     # Positions sauvegardées (généré automatiquement)
├── images/            # Screenshots de référence (générés automatiquement)
└── Dindo-Bot-master/  # Référence : bot Linux (~50k lignes, techniques intégrées)
```

### Key Modules

**humanisation.py** - Anti-détection :
- `calculer_courbe_bezier()` : Trajectoire souris naturelle
- `cliquer_humain()` : Clic avec offset, erreurs simulées, durée variable
- `delai_gaussien()` : Distribution normale pour timing imprévisible

**detection.py** - Détection visuelle :
- `comparer_imagechops()` : Comparaison précise (méthode Dindo-Bot)
- `ressource_presente()` : Combine 3 méthodes de comparaison
- `pourcentage_couleur()` / `couleur_dominante()` : Analyse de couleurs
- `verifier_internet()` : Test connexion Google DNS
- `lister_fenetres_jeu()` / `selectionner_fenetre_jeu()` : Capture fenêtre

**recolte.py** - Logique principale :
- `attendre_connexion_internet()` : Pause si déconnexion
- `boucle_recolte()` : Vérifie internet toutes les 10 cycles

## Development Guidelines

1. **Proposer un PLAN** avant toute modification de code
2. **Attendre confirmation** explicite ("go", "ok", "vas-y") avant d'implémenter
3. **Expliquer ligne par ligne** - l'utilisateur est débutant en Python
4. **Code commenté en français**, noms de variables explicites
5. Priorité : **Sécurité > lisibilité > performance > fonctionnalité**

## Configuration Reference

Paramètres dans `config.py` :

### Paramètres principaux
| Paramètre | Défaut | Description |
|-----------|--------|-------------|
| `PAUSES_SESSION_ACTIVEES` | `True` | Désactiver pour mode nuit |
| `DELAI_MINIMUM_CYCLE` | `30` | Secondes min entre cycles |
| `DELAI_MAXIMUM_CYCLE` | `120` | Secondes max entre cycles |
| `SEUIL_SIMILARITE` | `0.85` | Précision détection (0.0-1.0) |

### Nouveaux paramètres (v1.1)
| Paramètre | Défaut | Description |
|-----------|--------|-------------|
| `CAPTURE_FENETRE_ACTIVE` | `False` | Capturer fenêtre spécifique |
| `NOM_FENETRE_JEU` | `"Dofus"` | Nom de la fenêtre à capturer |
| `DELAI_VERIFICATION_INTERNET` | `5` | Secondes entre tests internet |
| `MAX_TENTATIVES_RECONNEXION` | `60` | Max tentatives avant arrêt |

## Techniques intégrées de Dindo-Bot

| Technique | Status | Description |
|-----------|--------|-------------|
| ImageChops | ✅ Intégré | Comparaison d'images précise |
| Détection couleur | ✅ Intégré | `pourcentage_couleur()`, `couleur_dominante()` |
| Vérification internet | ✅ Intégré | Pause auto si déconnexion |
| Capture fenêtre | ✅ Intégré | Optionnel avec `pygetwindow` |

## Hotkeys

| Touche | Action |
|--------|--------|
| `E` | Enregistrer position souris |
| `S` | Sauvegarder et terminer enregistrement |
| `Q` | **ARRÊT D'URGENCE** |

## Workflow utilisateur

1. **Enregistrer** → Placer souris sur ressource → `E` → répéter → `S`
2. **Capturer** → Prendre les photos de référence (ressources visibles !)
3. **Lancer** → Le bot récolte automatiquement (vérifie internet au démarrage)
4. **`Q`** → Arrêt d'urgence à tout moment
