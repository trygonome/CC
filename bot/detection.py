# =============================================================================
# DETECTION.PY - Détection visuelle des ressources
# =============================================================================
# Ce fichier gère :
# - La capture d'écran d'une zone précise
# - La sauvegarde des images de référence (ressource présente)
# - La comparaison pour savoir si une ressource est réapparue
# =============================================================================

from PIL import Image, ImageGrab, ImageStat, ImageChops
import os
import json
import socket
from config import *
from humanisation import log

# Essaie d'importer pygetwindow pour la capture de fenêtre spécifique
# Si non disponible, la capture de fenêtre sera désactivée
try:
    import pygetwindow as gw
    PYGETWINDOW_DISPONIBLE = True
except ImportError:
    PYGETWINDOW_DISPONIBLE = False
    # Message affiché une seule fois au démarrage si la fonctionnalité est activée
    if CAPTURE_FENETRE_ACTIVE:
        print("⚠️ pygetwindow non installé. Capture de fenêtre désactivée.")
        print("   Pour l'activer : pip install pygetwindow")

# Crée le dossier images s'il n'existe pas
if not os.path.exists(DOSSIER_IMAGES):
    os.makedirs(DOSSIER_IMAGES)

# Variable globale pour stocker la fenêtre du jeu sélectionnée
fenetre_jeu_selectionnee = None


# =============================================================================
# GESTION DES FENÊTRES (capture de fenêtre spécifique)
# =============================================================================

def lister_fenetres_jeu():
    """
    Liste toutes les fenêtres contenant le nom du jeu dans leur titre.

    Utilise la config NOM_FENETRE_JEU pour filtrer les fenêtres.

    Retourne : liste de titres de fenêtres correspondantes

    Exemple :
    >>> fenetres = lister_fenetres_jeu()
    >>> print(fenetres)
    ['Dofus - MonPersonnage', 'Dofus - AutrePerso']
    """
    if not PYGETWINDOW_DISPONIBLE:
        log("⚠️ pygetwindow non disponible, impossible de lister les fenêtres")
        return []

    # Récupère toutes les fenêtres
    toutes_fenetres = gw.getAllTitles()

    # Filtre celles qui contiennent le nom du jeu
    fenetres_jeu = [titre for titre in toutes_fenetres
                    if NOM_FENETRE_JEU.lower() in titre.lower() and titre.strip()]

    return fenetres_jeu


def selectionner_fenetre_jeu(titre_fenetre=None):
    """
    Sélectionne la fenêtre du jeu à utiliser pour les captures.

    Paramètres :
    - titre_fenetre : titre exact de la fenêtre (optionnel)
                      Si non fourni, utilise la première fenêtre trouvée

    Retourne : True si une fenêtre a été sélectionnée, False sinon
    """
    global fenetre_jeu_selectionnee

    if not PYGETWINDOW_DISPONIBLE:
        log("⚠️ pygetwindow non disponible")
        return False

    if titre_fenetre:
        # Cherche la fenêtre avec ce titre exact
        fenetres = gw.getWindowsWithTitle(titre_fenetre)
    else:
        # Cherche les fenêtres du jeu
        fenetres_jeu = lister_fenetres_jeu()

        if not fenetres_jeu:
            log(f"⚠️ Aucune fenêtre '{NOM_FENETRE_JEU}' trouvée")
            return False

        # Prend la première fenêtre trouvée
        fenetres = gw.getWindowsWithTitle(fenetres_jeu[0])

    if not fenetres:
        log("⚠️ Fenêtre non trouvée")
        return False

    # Stocke la fenêtre sélectionnée
    fenetre_jeu_selectionnee = fenetres[0]
    log(f"✅ Fenêtre sélectionnée : {fenetre_jeu_selectionnee.title}")

    return True


def obtenir_zone_fenetre():
    """
    Obtient la position et les dimensions de la fenêtre du jeu sélectionnée.

    Retourne : tuple (x, y, largeur, hauteur) ou None si pas de fenêtre
    """
    global fenetre_jeu_selectionnee

    if fenetre_jeu_selectionnee is None:
        # Essaie de sélectionner une fenêtre automatiquement
        if not selectionner_fenetre_jeu():
            return None

    try:
        # Récupère les coordonnées de la fenêtre
        x = fenetre_jeu_selectionnee.left
        y = fenetre_jeu_selectionnee.top
        largeur = fenetre_jeu_selectionnee.width
        hauteur = fenetre_jeu_selectionnee.height

        return (x, y, largeur, hauteur)
    except Exception as e:
        log(f"⚠️ Erreur lors de la récupération de la fenêtre : {e}")
        fenetre_jeu_selectionnee = None
        return None


def activer_fenetre_jeu():
    """
    Met la fenêtre du jeu au premier plan.

    Utile avant de faire des clics pour s'assurer que le jeu est actif.

    Retourne : True si succès, False sinon
    """
    global fenetre_jeu_selectionnee

    if fenetre_jeu_selectionnee is None:
        if not selectionner_fenetre_jeu():
            return False

    try:
        # Active la fenêtre (la met au premier plan)
        fenetre_jeu_selectionnee.activate()
        return True
    except Exception as e:
        log(f"⚠️ Impossible d'activer la fenêtre : {e}")
        return False


def capturer_zone(x, y, taille=TAILLE_ZONE_CAPTURE):
    """
    Capture une zone carrée de l'écran autour d'une position.

    Explication simple :
    - Imagine que tu prends une photo d'une petite partie de l'écran
    - La zone est centrée sur la position (x, y)
    - La taille par défaut est 50x50 pixels

    Si CAPTURE_FENETRE_ACTIVE est True et pygetwindow disponible :
    - Les coordonnées sont relatives à la fenêtre du jeu
    - Permet de capturer même si le jeu n'est pas en plein écran

    Paramètres :
    - x, y : le centre de la zone à capturer
    - taille : la largeur/hauteur de la zone (en pixels)

    Retourne : une image PIL (objet Image)
    """
    # Calcule les coordonnées du rectangle à capturer
    # Le rectangle va de (gauche, haut) à (droite, bas)
    demi_taille = taille // 2

    # Si la capture de fenêtre est activée, ajuste les coordonnées
    if CAPTURE_FENETRE_ACTIVE and PYGETWINDOW_DISPONIBLE:
        zone_fenetre = obtenir_zone_fenetre()
        if zone_fenetre:
            # Ajoute le décalage de la fenêtre aux coordonnées
            fenetre_x, fenetre_y, _, _ = zone_fenetre
            x_absolu = fenetre_x + x
            y_absolu = fenetre_y + y
        else:
            # Pas de fenêtre trouvée, utilise les coordonnées absolues
            x_absolu = x
            y_absolu = y
    else:
        # Mode normal : coordonnées absolues sur l'écran
        x_absolu = x
        y_absolu = y

    gauche = x_absolu - demi_taille
    haut = y_absolu - demi_taille
    droite = x_absolu + demi_taille
    bas = y_absolu + demi_taille

    # Capture la zone de l'écran
    # ImageGrab.grab() prend une "photo" de l'écran dans la zone spécifiée
    image = ImageGrab.grab(bbox=(gauche, haut, droite, bas))

    if CAPTURE_FENETRE_ACTIVE and PYGETWINDOW_DISPONIBLE:
        log(f"  📸 Zone capturée (fenêtre) : ({x}, {y}) → écran ({x_absolu}, {y_absolu})")
    else:
        log(f"  📸 Zone capturée autour de ({x}, {y})")

    return image


def sauvegarder_image_reference(image, nom_position):
    """
    Sauvegarde une image de référence pour une position donnée.

    Cette image servira de "modèle" pour comparer plus tard.
    Quand l'écran ressemblera à cette image → la ressource est là !

    Paramètres :
    - image : l'image PIL à sauvegarder
    - nom_position : un identifiant unique (ex: "position_0", "position_1")
    """
    # Construit le chemin du fichier
    chemin = os.path.join(DOSSIER_IMAGES, f"{nom_position}.png")

    # Sauvegarde l'image au format PNG (sans perte de qualité)
    image.save(chemin, "PNG")

    log(f"  💾 Image de référence sauvegardée : {chemin}")

    return chemin


def charger_image_reference(nom_position):
    """
    Charge une image de référence depuis le disque.

    Paramètres :
    - nom_position : l'identifiant de la position (ex: "position_0")

    Retourne : l'image PIL, ou None si le fichier n'existe pas
    """
    chemin = os.path.join(DOSSIER_IMAGES, f"{nom_position}.png")

    if not os.path.exists(chemin):
        log(f"  ⚠️ Image de référence non trouvée : {chemin}")
        return None

    image = Image.open(chemin)
    return image


def calculer_similarite(image1, image2):
    """
    Compare deux images et retourne un score de similarité (0.0 à 1.0).

    Explication simple :
    - On compare les couleurs moyennes des deux images
    - Si les couleurs sont très proches → score proche de 1.0
    - Si les couleurs sont très différentes → score proche de 0.0

    Cette méthode est simple mais efficace pour détecter si une ressource
    est présente ou absente (car l'absence = fond différent).

    Note : Cette méthode n'est pas parfaite et peut être améliorée avec
    OpenCV plus tard si besoin.
    """
    # S'assure que les deux images ont la même taille
    if image1.size != image2.size:
        image2 = image2.resize(image1.size)

    # Convertit en mode RGB si nécessaire (ignore la transparence)
    if image1.mode != 'RGB':
        image1 = image1.convert('RGB')
    if image2.mode != 'RGB':
        image2 = image2.convert('RGB')

    # Méthode 1 : Compare les statistiques de couleur
    stats1 = ImageStat.Stat(image1)
    stats2 = ImageStat.Stat(image2)

    # Calcule la différence moyenne pour chaque canal (R, G, B)
    differences = []
    for i in range(3):  # Pour R, G, B
        # Moyenne des couleurs dans chaque image
        moyenne1 = stats1.mean[i]
        moyenne2 = stats2.mean[i]

        # Écart-type (mesure de la variation des couleurs)
        ecart1 = stats1.stddev[i]
        ecart2 = stats2.stddev[i]

        # Différence normalisée (0 = identique, 255 = complètement différent)
        diff_moyenne = abs(moyenne1 - moyenne2)
        diff_ecart = abs(ecart1 - ecart2)

        # Combine les deux différences
        diff_totale = (diff_moyenne + diff_ecart) / 2
        differences.append(diff_totale)

    # Moyenne des différences sur les 3 canaux
    difference_moyenne = sum(differences) / len(differences)

    # Convertit en score de similarité (0 = différent, 1 = identique)
    # On considère qu'une différence de 50 = 0% de similarité
    similarite = max(0, 1 - (difference_moyenne / 50))

    return similarite


def comparer_pixel_par_pixel(image1, image2):
    """
    Compare deux images pixel par pixel (méthode plus précise mais plus lente).

    Retourne un score de similarité (0.0 à 1.0).
    """
    # S'assure que les deux images ont la même taille
    if image1.size != image2.size:
        image2 = image2.resize(image1.size)

    # Convertit en mode RGB
    if image1.mode != 'RGB':
        image1 = image1.convert('RGB')
    if image2.mode != 'RGB':
        image2 = image2.convert('RGB')

    # Récupère les pixels des deux images
    pixels1 = list(image1.getdata())
    pixels2 = list(image2.getdata())

    # Compare chaque pixel
    total_difference = 0
    for p1, p2 in zip(pixels1, pixels2):
        # Calcule la différence pour chaque canal (R, G, B)
        diff = sum(abs(c1 - c2) for c1, c2 in zip(p1, p2))
        # Normalise (max diff par pixel = 255 * 3 = 765)
        total_difference += diff / 765

    # Moyenne des différences
    difference_moyenne = total_difference / len(pixels1)

    # Convertit en similarité
    similarite = 1 - difference_moyenne

    return similarite


def comparer_imagechops(image1, image2):
    """
    Compare deux images avec ImageChops (méthode Dindo-Bot).

    Explication simple :
    - ImageChops.difference() calcule la différence pixel par pixel
    - On convertit le résultat en noir/blanc (niveaux de gris)
    - On somme l'histogramme pour obtenir un "score de différence"
    - On compare ce score au pire cas possible (noir vs blanc)

    C'est la méthode la plus précise pour comparer des images !

    Retourne : un score de similarité (0.0 à 1.0)
    """
    # S'assure que les deux images ont la même taille
    if image1.size != image2.size:
        image2 = image2.resize(image1.size)

    # Convertit en mode RGB si nécessaire
    if image1.mode != 'RGB':
        image1 = image1.convert('RGB')
    if image2.mode != 'RGB':
        image2 = image2.convert('RGB')

    # Calcule la différence entre les deux images
    # ImageChops.difference() retourne une image où chaque pixel
    # représente la différence de couleur entre les deux images
    diff = ImageChops.difference(image1, image2)

    # Convertit en niveaux de gris (une seule valeur par pixel)
    diff = diff.convert('L')

    # Calcule le "score de différence" en sommant l'histogramme
    # L'histogramme compte combien de pixels ont chaque valeur (0-255)
    # On pondère par la valeur : un pixel très différent (255) compte plus
    histogram = diff.histogram()
    score_difference = sum(i * n for i, n in enumerate(histogram))

    # Calcule le pire cas possible (image noire vs image blanche)
    # C'est notre référence pour calculer le pourcentage
    noir = Image.new('RGB', image1.size, (0, 0, 0))
    blanc = Image.new('RGB', image1.size, (255, 255, 255))
    diff_pire = ImageChops.difference(noir, blanc).convert('L')
    score_pire = sum(i * n for i, n in enumerate(diff_pire.histogram()))

    # Calcule le pourcentage de différence (0% = identique, 100% = opposé)
    if score_pire == 0:
        pourcentage_diff = 0
    else:
        pourcentage_diff = (score_difference / score_pire) * 100

    # Convertit en similarité (100% = identique, 0% = opposé)
    similarite = (100 - pourcentage_diff) / 100

    return similarite


# =============================================================================
# DÉTECTION DE COULEUR (fonctions utilitaires)
# =============================================================================

def couleur_correspond(couleur, couleur_attendue, tolerance=10):
    """
    Vérifie si une couleur correspond à une couleur attendue.

    Paramètres :
    - couleur : tuple (R, G, B) de la couleur à vérifier
    - couleur_attendue : tuple (R, G, B) de la couleur recherchée
    - tolerance : écart maximum accepté pour chaque canal (défaut: 10)

    Retourne : True si les couleurs correspondent, False sinon

    Exemple :
    >>> couleur_correspond((255, 100, 50), (250, 105, 45), tolerance=10)
    True  # Les couleurs sont proches (écart < 10 sur chaque canal)
    """
    r, g, b = couleur
    r_attendu, g_attendu, b_attendu = couleur_attendue

    # Vérifie que chaque canal est dans la tolérance
    return (abs(r - r_attendu) <= tolerance and
            abs(g - g_attendu) <= tolerance and
            abs(b - b_attendu) <= tolerance)


def pourcentage_couleur(image, couleur_recherchee, tolerance=10):
    """
    Calcule le pourcentage d'une couleur dans une image.

    Paramètres :
    - image : image PIL à analyser
    - couleur_recherchee : tuple (R, G, B) de la couleur à chercher
    - tolerance : écart maximum accepté (défaut: 10)

    Retourne : le pourcentage de pixels correspondants (0.0 à 100.0)

    Exemple d'utilisation :
    >>> image = capturer_zone(100, 200)
    >>> pourcent = pourcentage_couleur(image, (0, 255, 0))  # Vert pur
    >>> if pourcent > 50:
    ...     print("Plus de 50% de l'image est verte !")
    """
    # Récupère les dimensions
    largeur, hauteur = image.size

    # Convertit en RGB
    image = image.convert('RGB')

    # Récupère toutes les couleurs de l'image avec leur nombre d'occurrences
    # getcolors() retourne une liste de (count, color)
    couleurs = image.getcolors(largeur * hauteur)

    if couleurs is None:
        # Trop de couleurs différentes, on compte manuellement
        pixels = list(image.getdata())
        total_correspondant = sum(1 for p in pixels
                                   if couleur_correspond(p, couleur_recherchee, tolerance))
        total_pixels = len(pixels)
    else:
        # Compte les pixels qui correspondent à la couleur recherchée
        total_correspondant = 0
        for count, couleur in couleurs:
            if couleur_correspond(couleur, couleur_recherchee, tolerance):
                total_correspondant += count
        total_pixels = largeur * hauteur

    # Évite la division par zéro
    if total_pixels == 0:
        return 0.0

    # Calcule le pourcentage
    pourcentage = (total_correspondant / total_pixels) * 100

    return round(pourcentage, 2)


def couleur_dominante(image):
    """
    Trouve la couleur dominante dans une image.

    Paramètres :
    - image : image PIL à analyser

    Retourne : tuple (couleur, pourcentage)
    - couleur : tuple (R, G, B) de la couleur la plus présente
    - pourcentage : pourcentage de cette couleur dans l'image

    Exemple :
    >>> couleur, pourcent = couleur_dominante(image)
    >>> print(f"Couleur dominante : RGB{couleur} ({pourcent}%)")
    """
    # Récupère les dimensions
    largeur, hauteur = image.size

    # Convertit en RGB
    image = image.convert('RGB')

    # Récupère toutes les couleurs
    couleurs = image.getcolors(largeur * hauteur)

    if couleurs is None:
        # Trop de couleurs, on réduit l'image pour simplifier
        image_reduite = image.resize((50, 50))
        couleurs = image_reduite.getcolors(2500)
        largeur, hauteur = 50, 50

    # Trouve la couleur avec le plus d'occurrences
    count_max, couleur_max = max(couleurs, key=lambda c: c[0])

    # Calcule le pourcentage
    total_pixels = largeur * hauteur
    if total_pixels == 0:
        return (couleur_max, 0.0)

    pourcentage = (count_max / total_pixels) * 100

    return (couleur_max, round(pourcentage, 2))


# =============================================================================
# VÉRIFICATION CONNEXION INTERNET
# =============================================================================

def verifier_internet(host='8.8.8.8', port=53, timeout=3):
    """
    Vérifie si la connexion internet est active.

    Comment ça marche :
    - Tente de se connecter au serveur DNS de Google (8.8.8.8)
    - Si la connexion réussit → internet OK
    - Si timeout → pas d'internet

    Paramètres :
    - host : adresse IP à tester (défaut: DNS Google)
    - port : port à utiliser (défaut: 53 = DNS)
    - timeout : délai max en secondes (défaut: 3)

    Retourne : True si internet OK, False sinon
    """
    try:
        # Configure le timeout
        socket.setdefaulttimeout(timeout)

        # Tente de se connecter
        connexion = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        connexion.connect((host, port))
        connexion.close()

        return True
    except (socket.timeout, socket.error, OSError):
        return False


def ressource_presente(x, y, nom_position):
    """
    Vérifie si une ressource est présente à une position donnée.

    Compare l'écran actuel avec l'image de référence en utilisant 3 méthodes :
    1. ImageChops (méthode Dindo-Bot, la plus précise)
    2. Statistiques de couleur (rapide)
    3. Pixel par pixel (exhaustive)

    Paramètres :
    - x, y : la position à vérifier
    - nom_position : l'identifiant de la position (pour charger l'image de référence)

    Retourne : True si la ressource est présente, False sinon
    """
    # Charge l'image de référence
    image_reference = charger_image_reference(nom_position)

    if image_reference is None:
        log(f"  ⚠️ Pas d'image de référence pour {nom_position}, considéré comme présent")
        return True

    # Capture l'écran actuel à cette position
    image_actuelle = capturer_zone(x, y)

    # Compare avec les 3 méthodes pour plus de fiabilité
    # ImageChops est la méthode principale (pondération plus élevée)
    similarite_chops = comparer_imagechops(image_reference, image_actuelle)
    similarite_stats = calculer_similarite(image_reference, image_actuelle)
    similarite_pixels = comparer_pixel_par_pixel(image_reference, image_actuelle)

    # Moyenne pondérée : ImageChops compte double car plus précise
    # (2 * chops + stats + pixels) / 4
    similarite_finale = (2 * similarite_chops + similarite_stats + similarite_pixels) / 4

    log(f"  🔍 Similarité pour {nom_position}: {similarite_finale:.2%} "
        f"(chops:{similarite_chops:.0%} stats:{similarite_stats:.0%} px:{similarite_pixels:.0%})")

    # La ressource est présente si la similarité dépasse le seuil
    return similarite_finale >= SEUIL_SIMILARITE


# =============================================================================
# GESTION DES POSITIONS (sauvegarde/chargement)
# =============================================================================

def charger_positions():
    """
    Charge les positions sauvegardées depuis le fichier JSON.

    Retourne : une liste de dictionnaires avec les positions
    Exemple : [{"nom": "position_0", "x": 100, "y": 200}, ...]
    """
    if not os.path.exists(FICHIER_POSITIONS):
        log("  ℹ️ Aucun fichier de positions trouvé, liste vide")
        return []

    with open(FICHIER_POSITIONS, 'r', encoding='utf-8') as fichier:
        positions = json.load(fichier)

    log(f"  📂 {len(positions)} position(s) chargée(s)")

    return positions


def sauvegarder_positions(positions):
    """
    Sauvegarde les positions dans le fichier JSON.

    Paramètres :
    - positions : liste de dictionnaires avec les positions
    """
    with open(FICHIER_POSITIONS, 'w', encoding='utf-8') as fichier:
        json.dump(positions, fichier, indent=2, ensure_ascii=False)

    log(f"  💾 {len(positions)} position(s) sauvegardée(s)")


def ajouter_position(x, y, positions):
    """
    Ajoute une nouvelle position à la liste.

    Paramètres :
    - x, y : les coordonnées de la nouvelle position
    - positions : la liste actuelle des positions

    Retourne : le nom de la nouvelle position
    """
    # Génère un nom unique basé sur l'index
    index = len(positions)
    nom = f"position_{index}"

    # Crée le dictionnaire de la position
    nouvelle_position = {
        "nom": nom,
        "x": x,
        "y": y
    }

    # Ajoute à la liste
    positions.append(nouvelle_position)

    log(f"  ➕ Position ajoutée : {nom} ({x}, {y})")

    return nom


def supprimer_toutes_positions():
    """
    Supprime toutes les positions et les images de référence.

    Utile pour recommencer à zéro.
    """
    # Supprime le fichier de positions
    if os.path.exists(FICHIER_POSITIONS):
        os.remove(FICHIER_POSITIONS)
        log("  🗑️ Fichier de positions supprimé")

    # Supprime toutes les images de référence
    for fichier in os.listdir(DOSSIER_IMAGES):
        if fichier.endswith('.png'):
            os.remove(os.path.join(DOSSIER_IMAGES, fichier))
            log(f"  🗑️ Image supprimée : {fichier}")

    log("  ✅ Toutes les positions ont été supprimées")


# =============================================================================
# FIN DU FICHIER DETECTION.PY
# =============================================================================
