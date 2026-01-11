# =============================================================================
# MAIN.PY - Point d'entrée du bot de récolte
# =============================================================================
# Lance ce fichier pour démarrer le bot !
# Commande : python main.py
# =============================================================================

import sys
import os

# Configure l'encodage UTF-8 pour la console Windows (supporte les emojis)
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

# Ajoute le dossier courant au path pour les imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import *
from detection import charger_positions, supprimer_toutes_positions
from recolte import (
    enregistrer_positions, capturer_images_reference,
    boucle_recolte, afficher_positions
)


def afficher_banniere():
    """
    Affiche la bannière d'accueil du bot.
    """
    print("\n")
    print("=" * 60)
    print("   BOT DE RÉCOLTE AUTOMATIQUE")
    print("   Version 1.0")
    print("=" * 60)
    print()
    print("   /!\\ AVERTISSEMENT /!\\")
    print("   L'utilisation de bots est interdite dans la plupart")
    print("   des jeux en ligne et peut entraîner un BAN PERMANENT.")
    print("   Utilise ce bot à tes propres risques !")
    print()
    print("=" * 60)
    print()


def afficher_menu():
    """
    Affiche le menu principal et retourne le choix de l'utilisateur.
    """
    positions = charger_positions()
    nb_positions = len(positions)

    print("\n" + "-" * 40)
    print("MENU PRINCIPAL")
    print("-" * 40)
    print(f"  [1] Enregistrer des positions ({nb_positions} actuellement)")
    print(f"  [2] Capturer les images de référence")
    print(f"  [3] Lancer la récolte automatique")
    print(f"  [4] Voir les positions enregistrées")
    print(f"  [5] Supprimer toutes les positions")
    print(f"  [6] Configuration rapide")
    print(f"  [0] Quitter")
    print("-" * 40)

    choix = input("Ton choix : ").strip()

    return choix


def afficher_configuration():
    """
    Affiche la configuration actuelle du bot.
    """
    print("\n" + "=" * 50)
    print("CONFIGURATION ACTUELLE")
    print("=" * 50)

    print("\n📌 TOUCHES DE CONTRÔLE")
    print(f"  • Arrêt d'urgence : '{TOUCHE_ARRET_URGENCE.upper()}'")
    print(f"  • Enregistrer position : '{TOUCHE_ENREGISTRER.upper()}'")
    print(f"  • Terminer enregistrement : '{TOUCHE_TERMINER_ENREGISTREMENT.upper()}'")

    print("\n⏱️ DÉLAIS")
    print(f"  • Entre cycles : {DELAI_MINIMUM_CYCLE}-{DELAI_MAXIMUM_CYCLE} sec")
    print(f"  • Entre clics : {DELAI_ENTRE_CLICS_MIN}-{DELAI_ENTRE_CLICS_MAX} sec")
    print(f"  • Mouvement souris : {DUREE_MOUVEMENT_SOURIS_MIN}-{DUREE_MOUVEMENT_SOURIS_MAX} sec")

    print("\n🎭 HUMANISATION")
    print(f"  • Offset de clic : ±{OFFSET_CLIC_MAX} pixels")
    print(f"  • Probabilité erreur : {PROBABILITE_ERREUR_CLIC*100:.0f}%")
    print(f"  • Probabilité pause café : {PROBABILITE_PAUSE_LONGUE*100:.0f}%")
    print(f"  • Tremblement : ±{AMPLITUDE_TREMBLEMENT} pixels")

    print("\n☕ SESSIONS")
    if PAUSES_SESSION_ACTIVEES:
        print(f"  • Pauses de session : ACTIVÉES")
        print(f"  • Durée session : {DUREE_SESSION_MIN}-{DUREE_SESSION_MAX} min")
        print(f"  • Pause entre sessions : {PAUSE_ENTRE_SESSIONS_MIN}-{PAUSE_ENTRE_SESSIONS_MAX} min")
    else:
        print(f"  • Pauses de session : DÉSACTIVÉES (mode nuit)")

    print("\n🔍 DÉTECTION")
    print(f"  • Taille zone capture : {TAILLE_ZONE_CAPTURE}x{TAILLE_ZONE_CAPTURE} pixels")
    print(f"  • Seuil similarité : {SEUIL_SIMILARITE*100:.0f}%")

    print("\n" + "=" * 50)
    print("Pour modifier ces valeurs, édite le fichier config.py")
    print("=" * 50 + "\n")

    input("Appuie sur ENTRÉE pour revenir au menu...")


def confirmer_suppression():
    """
    Demande confirmation avant de supprimer toutes les positions.
    """
    print("\n⚠️ ATTENTION !")
    print("Tu vas supprimer TOUTES les positions et images de référence.")

    confirmation = input("Es-tu sûr ? (tape 'oui' pour confirmer) : ").strip().lower()

    if confirmation == 'oui':
        supprimer_toutes_positions()
        print("✅ Toutes les positions ont été supprimées.")
    else:
        print("❌ Suppression annulée.")

    input("\nAppuie sur ENTRÉE pour continuer...")


def verifier_prerequis():
    """
    Vérifie que les bibliothèques nécessaires sont installées.
    """
    modules_manquants = []

    try:
        import pyautogui
    except ImportError:
        modules_manquants.append("pyautogui")

    try:
        import keyboard
    except ImportError:
        modules_manquants.append("keyboard")

    try:
        from PIL import Image
    except ImportError:
        modules_manquants.append("pillow")

    if modules_manquants:
        print("\n❌ ERREUR : Modules manquants !")
        print("Installe-les avec cette commande :\n")
        print(f"  pip install {' '.join(modules_manquants)}")
        print()
        return False

    return True


def main():
    """
    Fonction principale - point d'entrée du programme.
    """
    # Vérifie les prérequis
    if not verifier_prerequis():
        input("Appuie sur ENTRÉE pour quitter...")
        return

    # Affiche la bannière
    afficher_banniere()

    # Boucle du menu principal
    while True:
        choix = afficher_menu()

        if choix == '1':
            # Mode enregistrement
            enregistrer_positions()

        elif choix == '2':
            # Capture des images de référence
            capturer_images_reference()

        elif choix == '3':
            # Lance la récolte
            positions = charger_positions()
            if not positions:
                print("\n❌ Tu dois d'abord enregistrer des positions (option 1)")
                print("   puis capturer les images de référence (option 2)")
                input("\nAppuie sur ENTRÉE pour continuer...")
            else:
                print("\n⚠️ Assure-toi que le jeu est ouvert et visible !")
                confirmation = input("Prêt à lancer ? (o/n) : ").strip().lower()
                if confirmation in ['o', 'oui', 'y', 'yes']:
                    boucle_recolte()
                else:
                    print("Lancement annulé.")

        elif choix == '4':
            # Voir les positions
            afficher_positions()
            input("Appuie sur ENTRÉE pour continuer...")

        elif choix == '5':
            # Supprimer les positions
            confirmer_suppression()

        elif choix == '6':
            # Configuration
            afficher_configuration()

        elif choix == '0':
            # Quitter
            print("\n👋 À bientôt !")
            break

        else:
            print("\n❌ Choix invalide, réessaie.")


# =============================================================================
# POINT D'ENTRÉE
# =============================================================================
# Ce bloc ne s'exécute que si tu lances directement ce fichier
# (pas si tu l'importes dans un autre fichier)

if __name__ == "__main__":
    main()
