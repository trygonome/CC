# =============================================================================
# HUMANISATION.PY - Fonctions pour simuler un comportement humain
# =============================================================================
# Ce fichier contient toutes les fonctions qui rendent le bot "humain" :
# - Mouvements de souris en courbes (pas de lignes droites)
# - Délais aléatoires (distribution gaussienne)
# - Tremblements et erreurs simulées
# =============================================================================

import pyautogui
import random
import math
import time
from config import *

# Désactive la pause automatique de pyautogui (on gère nous-mêmes les délais)
pyautogui.PAUSE = 0

# Désactive le failsafe de pyautogui (on a notre propre système d'arrêt)
# ATTENTION : garde toujours la touche d'arrêt d'urgence active !
pyautogui.FAILSAFE = False


def log(message):
    """
    Affiche un message dans la console si le mode verbose est activé.

    C'est comme un print() mais qui respecte la config MODE_VERBOSE.
    Si MODE_VERBOSE = False, rien ne s'affiche.
    """
    if MODE_VERBOSE:
        # Ajoute l'heure pour savoir quand chaque action se produit
        heure_actuelle = time.strftime("%H:%M:%S")
        # Gère les problèmes d'encodage Windows (remplace les caractères non supportés)
        try:
            print(f"[{heure_actuelle}] {message}")
        except UnicodeEncodeError:
            # Supprime les emojis si la console ne les supporte pas
            message_safe = message.encode('ascii', 'ignore').decode('ascii')
            print(f"[{heure_actuelle}] {message_safe}")


def delai_gaussien(minimum, maximum):
    """
    Génère un délai aléatoire avec une distribution gaussienne (normale).

    Explication simple :
    - Au lieu de choisir un nombre complètement au hasard entre min et max,
    - On choisit plus souvent des valeurs proches du milieu (la moyenne)
    - C'est plus "humain" car les humains sont généralement cohérents
      avec parfois des variations

    Exemple : si min=1 et max=3, la moyenne est 2
    Le bot attendra souvent ~2 secondes, parfois 1.5 ou 2.5, rarement 1 ou 3
    """
    # Calcule la moyenne (le milieu entre min et max)
    moyenne = (minimum + maximum) / 2

    # L'écart-type détermine "l'étalement" des valeurs
    # On prend 1/6 de la plage pour que 99% des valeurs soient dans [min, max]
    ecart_type = (maximum - minimum) / 6

    # Génère une valeur aléatoire selon la distribution gaussienne
    valeur = random.gauss(moyenne, ecart_type)

    # S'assure que la valeur reste dans les bornes [min, max]
    valeur = max(minimum, min(maximum, valeur))

    return valeur


def attendre(minimum, maximum):
    """
    Attend un délai aléatoire (gaussien) entre minimum et maximum secondes.

    Utilise delai_gaussien() pour calculer le temps d'attente.
    """
    delai = delai_gaussien(minimum, maximum)
    log(f"  ⏳ Attente de {delai:.2f} secondes...")
    time.sleep(delai)


def calculer_courbe_bezier(x_depart, y_depart, x_arrivee, y_arrivee):
    """
    Calcule une courbe de Bézier entre deux points.

    Explication simple :
    - Une courbe de Bézier, c'est comme dessiner une courbe en tirant sur des "poignées"
    - Au lieu d'aller en ligne droite de A à B, on passe par des points de contrôle
    - Ça crée une trajectoire naturelle, comme un mouvement de main humaine

    Retourne : une liste de points (x, y) qui forment la courbe
    """
    # Crée deux points de contrôle aléatoires pour "tordre" la courbe
    # Ces points sont quelque part entre le départ et l'arrivée, avec un décalage

    # Distance totale du mouvement
    distance = math.sqrt((x_arrivee - x_depart)**2 + (y_arrivee - y_depart)**2)

    # Décalage proportionnel à la distance (plus c'est loin, plus la courbe peut être prononcée)
    decalage_max = distance * 0.3  # 30% de la distance

    # Premier point de contrôle (à ~33% du chemin, avec un décalage aléatoire)
    ctrl1_x = x_depart + (x_arrivee - x_depart) * 0.33 + random.uniform(-decalage_max, decalage_max)
    ctrl1_y = y_depart + (y_arrivee - y_depart) * 0.33 + random.uniform(-decalage_max, decalage_max)

    # Deuxième point de contrôle (à ~66% du chemin, avec un décalage aléatoire)
    ctrl2_x = x_depart + (x_arrivee - x_depart) * 0.66 + random.uniform(-decalage_max, decalage_max)
    ctrl2_y = y_depart + (y_arrivee - y_depart) * 0.66 + random.uniform(-decalage_max, decalage_max)

    # Génère les points de la courbe
    points = []
    for i in range(POINTS_COURBE_BEZIER + 1):
        # t va de 0 à 1 (0 = départ, 1 = arrivée)
        t = i / POINTS_COURBE_BEZIER

        # Formule de Bézier cubique (avec 2 points de contrôle)
        # C'est une formule mathématique standard, pas besoin de la comprendre en détail
        x = (1-t)**3 * x_depart + \
            3 * (1-t)**2 * t * ctrl1_x + \
            3 * (1-t) * t**2 * ctrl2_x + \
            t**3 * x_arrivee

        y = (1-t)**3 * y_depart + \
            3 * (1-t)**2 * t * ctrl1_y + \
            3 * (1-t) * t**2 * ctrl2_y + \
            t**3 * y_arrivee

        points.append((int(x), int(y)))

    return points


def ajouter_tremblement(x, y):
    """
    Ajoute un petit tremblement aléatoire à une position.

    Simule le fait qu'une main humaine n'est jamais parfaitement stable.
    """
    tremb_x = random.randint(-AMPLITUDE_TREMBLEMENT, AMPLITUDE_TREMBLEMENT)
    tremb_y = random.randint(-AMPLITUDE_TREMBLEMENT, AMPLITUDE_TREMBLEMENT)
    return (x + tremb_x, y + tremb_y)


def deplacer_souris_humain(x_cible, y_cible):
    """
    Déplace la souris vers une position de manière humaine.

    - Suit une courbe de Bézier (pas de ligne droite)
    - Vitesse variable (lent au début, rapide au milieu, lent à la fin)
    - Petits tremblements aléatoires

    C'est LA fonction principale pour les mouvements de souris.
    """
    # Position actuelle de la souris
    x_actuel, y_actuel = pyautogui.position()

    # Si on est déjà à la bonne position, pas besoin de bouger
    if x_actuel == x_cible and y_actuel == y_cible:
        return

    # Calcule la courbe de Bézier
    points = calculer_courbe_bezier(x_actuel, y_actuel, x_cible, y_cible)

    # Durée totale du mouvement (aléatoire entre min et max)
    duree_totale = delai_gaussien(DUREE_MOUVEMENT_SOURIS_MIN, DUREE_MOUVEMENT_SOURIS_MAX)

    # Temps entre chaque point de la courbe
    temps_par_point = duree_totale / len(points)

    # Parcourt chaque point de la courbe
    for i, (x, y) in enumerate(points):
        # Ajoute un tremblement de temps en temps (pas à chaque point, sinon c'est trop)
        if random.random() < 0.1:  # 10% de chance
            x, y = ajouter_tremblement(x, y)

        # Déplace la souris vers ce point
        pyautogui.moveTo(x, y)

        # Vitesse variable : plus lent au début et à la fin
        # Utilise une fonction sinusoïdale pour un mouvement naturel
        progression = i / len(points)
        facteur_vitesse = math.sin(progression * math.pi)  # 0 -> 1 -> 0

        # Le délai est inversement proportionnel à la vitesse
        # Plus le facteur est haut, plus on va vite (moins de délai)
        delai = temps_par_point * (2 - facteur_vitesse)
        time.sleep(delai)

    log(f"  🖱️ Souris déplacée vers ({x_cible}, {y_cible})")


def cliquer_humain(x, y, bouton='left'):
    """
    Effectue un clic de manière humaine.

    - Déplace d'abord la souris avec une courbe naturelle
    - Ajoute un offset aléatoire (ne clique pas toujours au pixel exact)
    - Parfois "rate" le clic et corrige (simule une erreur humaine)
    - Durée variable entre appui et relâchement
    """
    # Ajoute un offset aléatoire à la position de clic
    offset_x = random.randint(-OFFSET_CLIC_MAX, OFFSET_CLIC_MAX)
    offset_y = random.randint(-OFFSET_CLIC_MAX, OFFSET_CLIC_MAX)

    x_final = x + offset_x
    y_final = y + offset_y

    # Simule parfois une erreur : rate le clic puis corrige
    if random.random() < PROBABILITE_ERREUR_CLIC:
        log("  ❌ Oups ! Clic raté, correction en cours...")

        # Premier clic "raté" (décalé de 10-20 pixels)
        x_rate = x_final + random.randint(10, 20) * random.choice([-1, 1])
        y_rate = y_final + random.randint(10, 20) * random.choice([-1, 1])

        # Déplace vers la mauvaise position
        deplacer_souris_humain(x_rate, y_rate)

        # Petit clic rapide (l'erreur)
        pyautogui.click()

        # Petite pause de "réalisation de l'erreur"
        time.sleep(random.uniform(0.2, 0.5))

        # Maintenant va vers la bonne position
        deplacer_souris_humain(x_final, y_final)
    else:
        # Pas d'erreur, va directement à la position
        deplacer_souris_humain(x_final, y_final)

    # Effectue le clic avec une durée variable (appui -> relâchement)
    duree_clic = delai_gaussien(DUREE_CLIC_MIN, DUREE_CLIC_MAX)

    # Appuie sur le bouton
    pyautogui.mouseDown(button=bouton)

    # Attend un peu (simule le temps qu'un humain garde le bouton enfoncé)
    time.sleep(duree_clic)

    # Relâche le bouton
    pyautogui.mouseUp(button=bouton)

    log(f"  🖱️ Clic effectué en ({x_final}, {y_final})")


def faire_pause_humaine():
    """
    Fait une pause courte entre deux actions, comme un humain qui réfléchit.
    """
    attendre(DELAI_ENTRE_CLICS_MIN, DELAI_ENTRE_CLICS_MAX)


def verifier_pause_longue():
    """
    Vérifie si c'est le moment de faire une "pause café" (pause longue aléatoire).

    Retourne True si une pause a été faite, False sinon.
    """
    if random.random() < PROBABILITE_PAUSE_LONGUE:
        duree = delai_gaussien(PAUSE_LONGUE_MIN, PAUSE_LONGUE_MAX)
        log(f"  ☕ Pause café ! ({duree/60:.1f} minutes)")
        time.sleep(duree)
        return True
    return False


def micro_mouvement_aleatoire():
    """
    Fait un petit mouvement de souris aléatoire.

    Simule le fait qu'un humain bouge parfois sa souris sans raison,
    juste pour "vérifier" ou par habitude.
    """
    x_actuel, y_actuel = pyautogui.position()

    # Petit déplacement aléatoire (10-50 pixels)
    deplacement = random.randint(10, 50)
    angle = random.uniform(0, 2 * math.pi)

    x_nouveau = int(x_actuel + deplacement * math.cos(angle))
    y_nouveau = int(y_actuel + deplacement * math.sin(angle))

    # S'assure de rester dans l'écran
    taille_ecran = pyautogui.size()
    x_nouveau = max(0, min(taille_ecran[0] - 1, x_nouveau))
    y_nouveau = max(0, min(taille_ecran[1] - 1, y_nouveau))

    deplacer_souris_humain(x_nouveau, y_nouveau)
    log("  🔄 Micro-mouvement aléatoire")


# =============================================================================
# FIN DU FICHIER HUMANISATION.PY
# =============================================================================
