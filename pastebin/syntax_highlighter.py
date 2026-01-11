"""
syntax_highlighter.py - Coloration syntaxique pour l'éditeur de texte

Ce module utilise Pygments pour appliquer une coloration syntaxique
au contenu des pastes selon leur catégorie/langage.
"""

import tkinter as tk
from typing import Optional

# Essayer d'importer Pygments (optionnel)
try:
    from pygments import lex
    from pygments.lexers import get_lexer_by_name, TextLexer
    from pygments.token import Token
    PYGMENTS_AVAILABLE = True
except ImportError:
    PYGMENTS_AVAILABLE = False


# Mapping des types de tokens Pygments vers des tags Tkinter
# Chaque tag aura une couleur associée
TOKEN_TAGS = {
    Token.Keyword: "keyword",
    Token.Keyword.Constant: "keyword",
    Token.Keyword.Declaration: "keyword",
    Token.Keyword.Namespace: "keyword",
    Token.Keyword.Pseudo: "keyword",
    Token.Keyword.Reserved: "keyword",
    Token.Keyword.Type: "keyword_type",

    Token.Name.Builtin: "builtin",
    Token.Name.Builtin.Pseudo: "builtin",
    Token.Name.Function: "function",
    Token.Name.Class: "class",
    Token.Name.Decorator: "decorator",

    Token.String: "string",
    Token.String.Doc: "docstring",
    Token.String.Single: "string",
    Token.String.Double: "string",
    Token.String.Backtick: "string",
    Token.String.Interpol: "string",

    Token.Number: "number",
    Token.Number.Integer: "number",
    Token.Number.Float: "number",

    Token.Comment: "comment",
    Token.Comment.Single: "comment",
    Token.Comment.Multiline: "comment",
    Token.Comment.Hashbang: "comment",

    Token.Operator: "operator",
    Token.Punctuation: "punctuation",

    Token.Name.Tag: "tag",
    Token.Name.Attribute: "attribute",
}

# Couleurs pour le thème sombre (style VS Code)
TAG_COLORS = {
    "keyword": "#569cd6",       # Bleu - mots-clés (if, for, def...)
    "keyword_type": "#4ec9b0",  # Cyan - types (int, str, bool...)
    "builtin": "#dcdcaa",       # Jaune - fonctions built-in
    "function": "#dcdcaa",      # Jaune - noms de fonctions
    "class": "#4ec9b0",         # Cyan - noms de classes
    "decorator": "#d7ba7d",     # Or - décorateurs (@)
    "string": "#ce9178",        # Orange - chaînes de caractères
    "docstring": "#608b4e",     # Vert foncé - docstrings
    "number": "#b5cea8",        # Vert clair - nombres
    "comment": "#6a9955",       # Vert - commentaires
    "operator": "#d4d4d4",      # Gris clair - opérateurs
    "punctuation": "#d4d4d4",   # Gris clair - ponctuation
    "tag": "#569cd6",           # Bleu - tags HTML
    "attribute": "#9cdcfe",     # Bleu clair - attributs HTML
}


def setup_text_tags(text_widget: tk.Text):
    """
    Configure les tags de couleur sur un widget Text de Tkinter.

    Cette fonction doit être appelée une fois après la création du widget
    pour définir les couleurs associées à chaque type de token.

    Args:
        text_widget: Le widget tk.Text à configurer
    """
    for tag_name, color in TAG_COLORS.items():
        text_widget.tag_configure(tag_name, foreground=color)


def get_lexer_for_language(language: str):
    """
    Retourne le lexer Pygments approprié pour un langage.

    Args:
        language: Nom du langage (python, javascript, html, sql, etc.)

    Returns:
        Lexer Pygments ou None si Pygments n'est pas disponible
    """
    if not PYGMENTS_AVAILABLE:
        return None

    # Mapping des noms de langages vers les lexers Pygments
    language_map = {
        "text": "text",
        "python": "python",
        "javascript": "javascript",
        "js": "javascript",
        "html": "html",
        "css": "css",
        "sql": "sql",
        "json": "json",
        "ini": "ini",
        "config": "ini",
        "bash": "bash",
        "shell": "bash",
        "markdown": "markdown",
        "md": "markdown",
    }

    lexer_name = language_map.get(language.lower(), "text")

    try:
        return get_lexer_by_name(lexer_name)
    except Exception:
        return TextLexer()


def apply_syntax_highlighting(
    text_widget: tk.Text,
    content: str,
    language: str = "text"
):
    """
    Applique la coloration syntaxique au contenu d'un widget Text.

    Cette fonction analyse le code avec Pygments et applique les tags
    de couleur appropriés à chaque portion du texte.

    Args:
        text_widget: Le widget tk.Text contenant le code
        content: Le contenu textuel à colorier
        language: Le langage de programmation
    """
    # Si Pygments n'est pas disponible, on ne fait rien
    if not PYGMENTS_AVAILABLE:
        return

    # Si c'est du texte simple, pas de coloration
    if language.lower() == "text":
        return

    # Récupérer le lexer approprié
    lexer = get_lexer_for_language(language)
    if not lexer:
        return

    # Supprimer tous les tags existants
    for tag_name in TAG_COLORS.keys():
        text_widget.tag_remove(tag_name, "1.0", "end")

    # Analyser le code et appliquer les tags
    try:
        tokens = lex(content, lexer)

        # Position courante dans le texte (ligne.colonne)
        current_line = 1
        current_col = 0

        for token_type, token_value in tokens:
            # Trouver le tag correspondant au type de token
            tag_name = None
            for token_key, tag in TOKEN_TAGS.items():
                if token_type in token_key or token_type == token_key:
                    tag_name = tag
                    break

            # Calculer les positions de début et fin
            start_pos = f"{current_line}.{current_col}"

            # Compter les lignes et colonnes dans la valeur du token
            lines = token_value.split('\n')
            if len(lines) > 1:
                current_line += len(lines) - 1
                current_col = len(lines[-1])
            else:
                current_col += len(token_value)

            end_pos = f"{current_line}.{current_col}"

            # Appliquer le tag si on en a trouvé un
            if tag_name:
                text_widget.tag_add(tag_name, start_pos, end_pos)

    except Exception:
        # En cas d'erreur, on ignore silencieusement
        pass


def highlight_on_change(
    text_widget: tk.Text,
    language: str = "text",
    delay_ms: int = 300
):
    """
    Configure la coloration automatique lors de la frappe.

    Cette fonction retourne un callback à lier à l'événement de modification
    du texte. La coloration est retardée pour éviter de surcharger le CPU.

    Args:
        text_widget: Le widget tk.Text à surveiller
        language: Le langage de programmation
        delay_ms: Délai en millisecondes avant d'appliquer la coloration

    Returns:
        Callback à utiliser avec text_widget.bind()
    """
    # Variable pour stocker l'ID du timer
    timer_id = [None]

    def on_text_change(event=None):
        # Annuler le timer précédent s'il existe
        if timer_id[0]:
            text_widget.after_cancel(timer_id[0])

        # Programmer la coloration après le délai
        def do_highlight():
            content = text_widget.get("1.0", "end-1c")
            apply_syntax_highlighting(text_widget, content, language)
            timer_id[0] = None

        timer_id[0] = text_widget.after(delay_ms, do_highlight)

    return on_text_change


def is_pygments_available() -> bool:
    """
    Vérifie si Pygments est installé et disponible.

    Returns:
        bool: True si Pygments est disponible
    """
    return PYGMENTS_AVAILABLE
