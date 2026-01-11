"""
utils.py - Fonctions utilitaires pour l'application Pastebin

Ce module contient des fonctions helper réutilisables :
- Copie dans le presse-papier
- Formatage des dates
- Gestion du démarrage automatique Windows
"""

import os
import sys
import winreg
from datetime import datetime
from typing import Optional


def copy_to_clipboard(text: str) -> bool:
    """
    Copie du texte dans le presse-papier Windows.

    Utilise pyperclip si disponible, sinon utilise tkinter comme fallback.

    Args:
        text: Le texte à copier

    Returns:
        bool: True si la copie a réussi
    """
    try:
        # Essayer d'abord avec pyperclip (plus fiable)
        import pyperclip
        pyperclip.copy(text)
        return True
    except ImportError:
        # Fallback avec tkinter
        try:
            import tkinter as tk
            root = tk.Tk()
            root.withdraw()  # Cache la fenêtre
            root.clipboard_clear()
            root.clipboard_append(text)
            root.update()  # Nécessaire pour que le clipboard persiste
            root.destroy()
            return True
        except Exception:
            return False


def format_date(iso_date: str, short: bool = False) -> str:
    """
    Formate une date ISO en format lisible.

    Args:
        iso_date: Date au format ISO (ex: "2024-01-15T14:30:00")
        short: Si True, retourne un format court

    Returns:
        str: Date formatée (ex: "15 jan. 2024 à 14:30" ou "15/01/24")
    """
    try:
        dt = datetime.fromisoformat(iso_date)

        if short:
            return dt.strftime("%d/%m/%y")
        else:
            # Format français lisible
            mois = [
                "jan.", "fév.", "mars", "avr.", "mai", "juin",
                "juil.", "août", "sept.", "oct.", "nov.", "déc."
            ]
            return f"{dt.day} {mois[dt.month - 1]} {dt.year} à {dt.strftime('%H:%M')}"
    except (ValueError, AttributeError):
        return "Date inconnue"


def format_relative_date(iso_date: str) -> str:
    """
    Retourne une date relative (ex: "il y a 2 heures", "hier").

    Args:
        iso_date: Date au format ISO

    Returns:
        str: Date relative lisible
    """
    try:
        dt = datetime.fromisoformat(iso_date)
        now = datetime.now()
        diff = now - dt

        seconds = diff.total_seconds()
        minutes = seconds / 60
        hours = minutes / 60
        days = diff.days

        if seconds < 60:
            return "À l'instant"
        elif minutes < 60:
            m = int(minutes)
            return f"Il y a {m} min"
        elif hours < 24:
            h = int(hours)
            return f"Il y a {h}h"
        elif days == 1:
            return "Hier"
        elif days < 7:
            return f"Il y a {days} jours"
        elif days < 30:
            w = days // 7
            return f"Il y a {w} sem."
        else:
            return format_date(iso_date, short=True)

    except (ValueError, AttributeError):
        return "?"


def get_expiration_text(expires_at: Optional[str]) -> str:
    """
    Retourne un texte décrivant l'expiration.

    Args:
        expires_at: Date d'expiration ISO ou None

    Returns:
        str: Description de l'expiration
    """
    if not expires_at:
        return "N'expire jamais"

    try:
        dt = datetime.fromisoformat(expires_at)
        now = datetime.now()
        diff = dt - now

        if diff.total_seconds() < 0:
            return "Expiré"

        days = diff.days

        if days == 0:
            hours = int(diff.total_seconds() / 3600)
            if hours == 0:
                return "Expire dans moins d'1h"
            return f"Expire dans {hours}h"
        elif days == 1:
            return "Expire demain"
        else:
            return f"Expire dans {days} jours"

    except (ValueError, AttributeError):
        return "?"


def truncate_text(text: str, max_length: int = 50) -> str:
    """
    Tronque un texte s'il dépasse la longueur max.

    Args:
        text: Texte à tronquer
        max_length: Longueur maximale

    Returns:
        str: Texte tronqué avec "..." si nécessaire
    """
    if len(text) <= max_length:
        return text
    return text[:max_length - 3] + "..."


# =============================================================================
# GESTION DU DÉMARRAGE AUTOMATIQUE WINDOWS
# =============================================================================

def get_startup_registry_key():
    """
    Retourne la clé de registre pour le démarrage automatique.

    Returns:
        tuple: (clé de registre, nom de la valeur)
    """
    return (
        r"Software\Microsoft\Windows\CurrentVersion\Run",
        "PastebinLocal"
    )


def is_startup_enabled() -> bool:
    """
    Vérifie si l'application est configurée pour démarrer avec Windows.

    Returns:
        bool: True si le démarrage auto est activé
    """
    key_path, value_name = get_startup_registry_key()

    try:
        key = winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            key_path,
            0,
            winreg.KEY_READ
        )
        winreg.QueryValueEx(key, value_name)
        winreg.CloseKey(key)
        return True
    except WindowsError:
        return False


def enable_startup() -> bool:
    """
    Active le démarrage automatique de l'application avec Windows.

    Ajoute une entrée dans le registre Windows pointant vers main.py.

    Returns:
        bool: True si l'activation a réussi
    """
    key_path, value_name = get_startup_registry_key()

    # Chemin vers le script principal
    # On utilise pythonw.exe pour éviter la console
    python_exe = sys.executable.replace("python.exe", "pythonw.exe")
    script_path = os.path.join(os.path.dirname(__file__), "main.py")

    # Commande complète
    command = f'"{python_exe}" "{script_path}"'

    try:
        key = winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            key_path,
            0,
            winreg.KEY_SET_VALUE
        )
        winreg.SetValueEx(key, value_name, 0, winreg.REG_SZ, command)
        winreg.CloseKey(key)
        return True
    except WindowsError:
        return False


def disable_startup() -> bool:
    """
    Désactive le démarrage automatique de l'application.

    Supprime l'entrée du registre Windows.

    Returns:
        bool: True si la désactivation a réussi
    """
    key_path, value_name = get_startup_registry_key()

    try:
        key = winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            key_path,
            0,
            winreg.KEY_SET_VALUE
        )
        winreg.DeleteValue(key, value_name)
        winreg.CloseKey(key)
        return True
    except WindowsError:
        return False


def toggle_startup() -> bool:
    """
    Bascule le démarrage automatique (active/désactive).

    Returns:
        bool: Nouveau statut (True = activé)
    """
    if is_startup_enabled():
        disable_startup()
        return False
    else:
        enable_startup()
        return True
