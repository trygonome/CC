"""
main.py - Point d'entrée de l'application Pastebin Local

Ce script lance l'application graphique Pastebin.
Il peut être exécuté directement ou configuré pour démarrer avec Windows.

Usage:
    python main.py
    pythonw main.py  (sans console, recommandé pour le démarrage auto)
"""

import sys
import os

# Ajouter le dossier de l'application au path Python
# Ceci permet d'importer les modules même si le script est lancé depuis ailleurs
app_dir = os.path.dirname(os.path.abspath(__file__))
if app_dir not in sys.path:
    sys.path.insert(0, app_dir)


def check_dependencies():
    """
    Vérifie que les dépendances optionnelles sont installées.
    Affiche un message si des fonctionnalités sont réduites.
    """
    missing = []

    # Vérifier Pygments (coloration syntaxique)
    try:
        import pygments
    except ImportError:
        missing.append("pygments (coloration syntaxique)")

    # Vérifier pyperclip (copie presse-papier améliorée)
    try:
        import pyperclip
    except ImportError:
        missing.append("pyperclip (copie presse-papier)")

    if missing:
        print("=" * 50)
        print("DÉPENDANCES OPTIONNELLES MANQUANTES")
        print("=" * 50)
        print("\nL'application fonctionnera, mais certaines")
        print("fonctionnalités seront limitées.\n")
        print("Pour une expérience complète, installez:")
        print()
        for dep in missing:
            print(f"  - {dep}")
        print()
        print("Commande: pip install pygments pyperclip")
        print("=" * 50)
        print()


def main():
    """
    Fonction principale qui lance l'application.
    """
    # Vérifier les dépendances (uniquement si lancé avec console)
    if sys.stdout is not None:
        check_dependencies()

    # Importer et lancer l'interface graphique
    try:
        from gui import run_app
        run_app()
    except Exception as e:
        # En cas d'erreur, afficher un message
        import tkinter as tk
        from tkinter import messagebox

        root = tk.Tk()
        root.withdraw()
        messagebox.showerror(
            "Erreur",
            f"Impossible de lancer l'application:\n\n{str(e)}"
        )
        root.destroy()
        sys.exit(1)


if __name__ == "__main__":
    main()
