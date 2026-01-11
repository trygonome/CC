# =============================================================================
# RECOLTE.PY - Logique principale de récolte automatique
# =============================================================================
# Ce fichier contient :
# - La boucle principale de récolte
# - La gestion des sessions et pauses
# - L'enregistrement des positions
# =============================================================================

import keyboard
import pyautogui
import time
import random
from config import *
from humanisation import (
    log, cliquer_humain, faire_pause_humaine,
    verifier_pause_longue, attendre, micro_mouvement_aleatoire,
    delai_gaussien
)
from detection import (
    charger_positions, sauvegarder_positions, ajouter_position,
    capturer_zone, sauvegarder_image_reference, ressource_presente,
    verifier_internet
)

# Variable globale pour contrôler l'arrêt du bot
bot_actif = True


def attendre_connexion_internet(delai_entre_verifications=None, max_tentatives=None):
    """
    Attend que la connexion internet soit rétablie.

    Comment ça marche :
    - Vérifie la connexion toutes les X secondes
    - Si pas de connexion, attend et réessaie
    - Après max_tentatives, arrête le bot (évite une boucle infinie)

    Paramètres :
    - delai_entre_verifications : secondes entre chaque test (défaut: config)
    - max_tentatives : nombre max de tentatives avant abandon (défaut: config)

    Retourne : True si connexion rétablie, False si abandon
    """
    global bot_actif

    # Utilise les valeurs de config si non spécifiées
    if delai_entre_verifications is None:
        delai_entre_verifications = DELAI_VERIFICATION_INTERNET
    if max_tentatives is None:
        max_tentatives = MAX_TENTATIVES_RECONNEXION

    tentative = 0

    while not verifier_internet() and bot_actif:
        tentative += 1

        if tentative >= max_tentatives:
            log("❌ Connexion internet non rétablie après trop de tentatives.")
            log("   Arrêt du bot par sécurité.")
            return False

        log(f"📡 Pas de connexion internet... Tentative {tentative}/{max_tentatives}")
        log(f"   Prochaine vérification dans {delai_entre_verifications}s")

        # Attend avant de réessayer
        time.sleep(delai_entre_verifications)

        # Vérifie si l'utilisateur veut arrêter
        if keyboard.is_pressed(TOUCHE_ARRET_URGENCE):
            bot_actif = False
            return False

    if bot_actif:
        log("✅ Connexion internet rétablie !")
        return True

    return False


def verifier_arret_urgence():
    """
    Vérifie si l'utilisateur a appuyé sur la touche d'arrêt d'urgence.

    Retourne True si le bot doit s'arrêter, False sinon.
    """
    global bot_actif

    if keyboard.is_pressed(TOUCHE_ARRET_URGENCE):
        log(f"🛑 ARRÊT D'URGENCE ! (touche '{TOUCHE_ARRET_URGENCE}' pressée)")
        bot_actif = False
        return True

    return False


def enregistrer_positions():
    """
    Mode enregistrement : permet à l'utilisateur d'enregistrer des positions.

    Comment ça marche :
    1. L'utilisateur place sa souris sur une ressource
    2. Il appuie sur 'E' → la position est enregistrée
    3. Il répète pour chaque ressource
    4. Il appuie sur 'S' pour sauvegarder et quitter

    Retourne : la liste des positions enregistrées
    """
    global bot_actif
    bot_actif = True

    print("\n" + "=" * 60)
    print("MODE ENREGISTREMENT DES POSITIONS")
    print("=" * 60)
    print(f"  • Place ta souris sur une ressource")
    print(f"  • Appuie sur '{TOUCHE_ENREGISTRER.upper()}' pour enregistrer la position")
    print(f"  • Appuie sur '{TOUCHE_TERMINER_ENREGISTREMENT.upper()}' pour terminer et sauvegarder")
    print(f"  • Appuie sur '{TOUCHE_ARRET_URGENCE.upper()}' pour annuler")
    print("=" * 60 + "\n")

    # Charge les positions existantes (ou liste vide)
    positions = charger_positions()

    print(f"Positions déjà enregistrées : {len(positions)}\n")

    # Boucle d'enregistrement
    while bot_actif:
        # Vérifie l'arrêt d'urgence
        if verifier_arret_urgence():
            print("\n❌ Enregistrement annulé.")
            return positions

        # Vérifie si l'utilisateur veut enregistrer une position
        if keyboard.is_pressed(TOUCHE_ENREGISTRER):
            # Récupère la position actuelle de la souris
            x, y = pyautogui.position()

            # Ajoute la position
            nom = ajouter_position(x, y, positions)

            print(f"✅ Position enregistrée : {nom} ({x}, {y})")

            # Attend que la touche soit relâchée pour éviter les doubles enregistrements
            while keyboard.is_pressed(TOUCHE_ENREGISTRER):
                time.sleep(0.1)

            # Petite pause pour éviter les enregistrements accidentels
            time.sleep(0.3)

        # Vérifie si l'utilisateur veut terminer
        if keyboard.is_pressed(TOUCHE_TERMINER_ENREGISTREMENT):
            print("\n💾 Sauvegarde des positions...")
            sauvegarder_positions(positions)
            print(f"✅ {len(positions)} position(s) sauvegardée(s) !")
            return positions

        # Petite pause pour ne pas surcharger le CPU
        time.sleep(0.05)

    return positions


def capturer_images_reference():
    """
    Capture les images de référence pour toutes les positions enregistrées.

    Cette fonction doit être appelée QUAND LES RESSOURCES SONT VISIBLES.
    Le bot prendra une "photo" de chaque position pour savoir à quoi
    ressemble une ressource présente.
    """
    global bot_actif
    bot_actif = True

    print("\n" + "=" * 60)
    print("CAPTURE DES IMAGES DE RÉFÉRENCE")
    print("=" * 60)
    print("  ⚠️ IMPORTANT : Les ressources doivent être VISIBLES à l'écran !")
    print("  Le bot va capturer une image de chaque position.")
    print(f"  Appuie sur '{TOUCHE_ARRET_URGENCE.upper()}' pour annuler")
    print("=" * 60 + "\n")

    # Charge les positions
    positions = charger_positions()

    if not positions:
        print("❌ Aucune position enregistrée ! Utilise d'abord le mode enregistrement.")
        return

    print(f"📍 {len(positions)} position(s) à capturer\n")

    # Demande confirmation
    input("Appuie sur ENTRÉE quand les ressources sont visibles...")

    # Capture chaque position
    for i, pos in enumerate(positions):
        if verifier_arret_urgence():
            print("\n❌ Capture annulée.")
            return

        x, y = pos['x'], pos['y']
        nom = pos['nom']

        print(f"\n[{i+1}/{len(positions)}] Capture de {nom} ({x}, {y})...")

        # Capture la zone
        image = capturer_zone(x, y)

        # Sauvegarde l'image de référence
        sauvegarder_image_reference(image, nom)

        # Petite pause entre les captures
        time.sleep(0.5)

    print("\n✅ Toutes les images de référence ont été capturées !")
    print("Tu peux maintenant lancer la récolte automatique.")


def recolter_une_position(position):
    """
    Tente de récolter une ressource à une position donnée.

    Vérifie d'abord si la ressource est présente, puis clique dessus.

    Paramètres :
    - position : dictionnaire avec 'nom', 'x', 'y'

    Retourne : True si la ressource a été récoltée, False sinon
    """
    x, y = position['x'], position['y']
    nom = position['nom']

    log(f"🔍 Vérification de {nom}...")

    # Vérifie si la ressource est présente
    if ressource_presente(x, y, nom):
        log(f"✅ Ressource détectée à {nom} !")

        # Clique sur la ressource (de manière humaine)
        cliquer_humain(x, y)

        # Pause après le clic (comme un humain qui attend la récolte)
        faire_pause_humaine()

        return True
    else:
        log(f"⏳ Ressource absente à {nom}, on passe...")
        return False


def boucle_recolte():
    """
    Boucle principale de récolte automatique.

    Le bot va :
    1. Parcourir toutes les positions enregistrées
    2. Vérifier si chaque ressource est présente
    3. Cliquer dessus si oui
    4. Attendre un délai aléatoire entre les cycles
    5. Faire des pauses "humaines" de temps en temps
    """
    global bot_actif
    bot_actif = True

    print("\n" + "=" * 60)
    print("DÉMARRAGE DE LA RÉCOLTE AUTOMATIQUE")
    print("=" * 60)
    print(f"  • Appuie sur '{TOUCHE_ARRET_URGENCE.upper()}' à tout moment pour arrêter")
    print(f"  • Délai entre cycles : {DELAI_MINIMUM_CYCLE}-{DELAI_MAXIMUM_CYCLE} secondes")
    if PAUSES_SESSION_ACTIVEES:
        print(f"  • Pauses de session : activées ({DUREE_SESSION_MIN}-{DUREE_SESSION_MAX} min)")
    else:
        print(f"  • Pauses de session : désactivées (mode nuit)")
    print("=" * 60 + "\n")

    # Vérifie la connexion internet avant de démarrer
    print("📡 Vérification de la connexion internet...")
    if not verifier_internet():
        print("⚠️ Pas de connexion internet détectée !")
        print("   En attente de reconnexion...")
        if not attendre_connexion_internet():
            print("❌ Impossible de se connecter. Arrêt du bot.")
            return
    print("✅ Connexion internet OK\n")

    # Charge les positions
    positions = charger_positions()

    if not positions:
        print("❌ Aucune position enregistrée ! Utilise d'abord le mode enregistrement.")
        return

    print(f"📍 {len(positions)} position(s) à surveiller\n")

    # Compteurs pour les statistiques
    cycles_total = 0
    ressources_recoltees = 0

    # Timer pour les pauses de session
    debut_session = time.time()
    duree_session_actuelle = delai_gaussien(DUREE_SESSION_MIN * 60, DUREE_SESSION_MAX * 60)

    # Boucle principale
    while bot_actif:
        # Vérifie l'arrêt d'urgence
        if verifier_arret_urgence():
            break

        cycles_total += 1
        log(f"\n{'='*40}")
        log(f"CYCLE #{cycles_total}")
        log(f"{'='*40}")

        # Parcourt toutes les positions
        for position in positions:
            if verifier_arret_urgence():
                break

            # Tente de récolter
            if recolter_une_position(position):
                ressources_recoltees += 1

            # Petite pause entre les positions
            faire_pause_humaine()

            # Parfois fait un micro-mouvement aléatoire (10% de chance)
            if random.random() < 0.1:
                micro_mouvement_aleatoire()

        # Vérifie si on doit faire une pause longue (café)
        verifier_pause_longue()

        # Vérifie la connexion internet toutes les 10 cycles
        if cycles_total % 10 == 0:
            if not verifier_internet():
                log("📡 Connexion internet perdue ! Pause en attente...")
                if not attendre_connexion_internet():
                    log("❌ Connexion non rétablie. Arrêt du bot.")
                    break

        # Vérifie les pauses de session (si activées)
        if PAUSES_SESSION_ACTIVEES:
            temps_session = time.time() - debut_session

            if temps_session >= duree_session_actuelle:
                # Temps de faire une pause de session !
                duree_pause = delai_gaussien(
                    PAUSE_ENTRE_SESSIONS_MIN * 60,
                    PAUSE_ENTRE_SESSIONS_MAX * 60
                )

                log(f"\n☕ PAUSE DE SESSION ({duree_pause/60:.1f} minutes)")
                log(f"   Ressources récoltées cette session : {ressources_recoltees}")

                time.sleep(duree_pause)

                # Reset le timer de session
                debut_session = time.time()
                duree_session_actuelle = delai_gaussien(
                    DUREE_SESSION_MIN * 60,
                    DUREE_SESSION_MAX * 60
                )

                log("🔄 Reprise de la récolte...")

        # Attend avant le prochain cycle
        log(f"\n⏳ Attente avant le prochain cycle...")
        attendre(DELAI_MINIMUM_CYCLE, DELAI_MAXIMUM_CYCLE)

        # Affiche les statistiques
        log(f"📊 Stats : {cycles_total} cycles, {ressources_recoltees} ressources récoltées")

    # Fin de la boucle
    print("\n" + "=" * 60)
    print("ARRÊT DE LA RÉCOLTE")
    print("=" * 60)
    print(f"  • Cycles effectués : {cycles_total}")
    print(f"  • Ressources récoltées : {ressources_recoltees}")
    print("=" * 60 + "\n")


def afficher_positions():
    """
    Affiche la liste des positions enregistrées.
    """
    positions = charger_positions()

    if not positions:
        print("\n❌ Aucune position enregistrée.")
        return

    print("\n" + "=" * 40)
    print("POSITIONS ENREGISTRÉES")
    print("=" * 40)

    for i, pos in enumerate(positions):
        print(f"  [{i}] {pos['nom']} : ({pos['x']}, {pos['y']})")

    print("=" * 40 + "\n")


# =============================================================================
# FIN DU FICHIER RECOLTE.PY
# =============================================================================
