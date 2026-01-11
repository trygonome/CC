"""
config.py - Configuration centrale de l'application Pastebin

Ce fichier contient toutes les constantes et chemins utilisés
dans l'application. Modifier ici pour personnaliser le comportement.
"""

import os

# =============================================================================
# CHEMINS DE L'APPLICATION
# =============================================================================

# Dossier racine de l'application (là où se trouve ce fichier)
APP_DIR = os.path.dirname(os.path.abspath(__file__))

# Chemin vers la base de données SQLite
DATABASE_PATH = os.path.join(APP_DIR, "pastebin.db")

# =============================================================================
# CONFIGURATION DE L'INTERFACE
# =============================================================================

# Titre de la fenêtre principale
APP_TITLE = "Pastebin Local"

# Dimensions de la fenêtre (largeur x hauteur)
WINDOW_WIDTH = 1000
WINDOW_HEIGHT = 700

# Couleurs de l'interface (thème sombre)
COLORS = {
    "bg_dark": "#1e1e1e",       # Fond principal
    "bg_medium": "#252526",      # Fond secondaire
    "bg_light": "#333333",       # Fond des zones de texte
    "text": "#d4d4d4",           # Texte principal
    "text_dim": "#808080",       # Texte secondaire
    "accent": "#007acc",         # Couleur d'accent (bleu VS Code)
    "accent_hover": "#1e90ff",   # Accent au survol
    "success": "#4ec9b0",        # Vert pour succès
    "warning": "#dcdcaa",        # Jaune pour avertissement
    "error": "#f14c4c",          # Rouge pour erreur
    "favorite": "#ffd700",       # Or pour favoris
}

# Police de caractères
FONT_FAMILY = "Consolas"  # Police monospace pour le code
FONT_SIZE = 11
FONT_SIZE_TITLE = 14

# =============================================================================
# CATEGORIES PAR DEFAUT
# =============================================================================

# Liste des catégories disponibles pour organiser les pastes
DEFAULT_CATEGORIES = [
    "Général",
    "Python",
    "JavaScript",
    "HTML/CSS",
    "SQL",
    "Config",
    "Notes",
    "Autre",
]

# =============================================================================
# LANGAGES SUPPORTES POUR LA COLORATION SYNTAXIQUE
# =============================================================================

# Mapping entre les catégories et les lexers Pygments
SYNTAX_LANGUAGES = {
    "Général": "text",
    "Python": "python",
    "JavaScript": "javascript",
    "HTML/CSS": "html",
    "SQL": "sql",
    "Config": "ini",
    "Notes": "text",
    "Autre": "text",
}

# =============================================================================
# CONFIGURATION DE L'EXPIRATION
# =============================================================================

# Options d'expiration disponibles (en jours, 0 = jamais)
EXPIRATION_OPTIONS = {
    "Jamais": 0,
    "1 jour": 1,
    "7 jours": 7,
    "30 jours": 30,
    "90 jours": 90,
}

# =============================================================================
# MESSAGES DE L'APPLICATION
# =============================================================================

MESSAGES = {
    "paste_created": "Paste créé avec succès !",
    "paste_updated": "Paste mis à jour !",
    "paste_deleted": "Paste supprimé.",
    "paste_copied": "Contenu copié dans le presse-papier !",
    "confirm_delete": "Voulez-vous vraiment supprimer ce paste ?",
    "no_title": "Veuillez entrer un titre.",
    "no_content": "Veuillez entrer du contenu.",
}
