# =============================================================================
# CONFIG.PY - Tous les paramètres du bot de récolte
# =============================================================================
# Modifie ces valeurs selon tes besoins. Pas besoin de toucher aux autres fichiers !
# =============================================================================

# -----------------------------------------------------------------------------
# TOUCHES DE CONTRÔLE
# -----------------------------------------------------------------------------
# Touche pour arrêter le bot immédiatement (urgence)
TOUCHE_ARRET_URGENCE = 'q'

# Touche pour enregistrer une position (mode enregistrement)
TOUCHE_ENREGISTRER = 'e'

# Touche pour terminer l'enregistrement et sauvegarder
TOUCHE_TERMINER_ENREGISTREMENT = 's'

# -----------------------------------------------------------------------------
# DÉLAIS ENTRE LES ACTIONS (en secondes)
# -----------------------------------------------------------------------------
# Délai MINIMUM entre deux cycles de récolte (en secondes)
# Le bot attendra au moins ce temps avant de revérifier les ressources
DELAI_MINIMUM_CYCLE = 30  # 30 secondes minimum

# Délai MAXIMUM entre deux cycles de récolte (en secondes)
DELAI_MAXIMUM_CYCLE = 120  # 2 minutes maximum

# Le délai réel sera choisi aléatoirement entre ces deux valeurs (distribution gaussienne)

# -----------------------------------------------------------------------------
# HUMANISATION - MOUVEMENTS DE SOURIS
# -----------------------------------------------------------------------------
# Durée du mouvement de souris (en secondes) - plus c'est haut, plus c'est lent
DUREE_MOUVEMENT_SOURIS_MIN = 0.3  # Minimum
DUREE_MOUVEMENT_SOURIS_MAX = 0.8  # Maximum

# Nombre de points pour la courbe de Bézier (plus = plus fluide, mais plus lent)
POINTS_COURBE_BEZIER = 50

# Amplitude des tremblements de souris (en pixels)
AMPLITUDE_TREMBLEMENT = 2

# -----------------------------------------------------------------------------
# HUMANISATION - CLICS
# -----------------------------------------------------------------------------
# Offset aléatoire autour de la position de clic (en pixels)
# Le bot cliquera à ±OFFSET_CLIC pixels de la position enregistrée
OFFSET_CLIC_MIN = 1
OFFSET_CLIC_MAX = 5

# Durée entre appui et relâchement du clic (en secondes)
DUREE_CLIC_MIN = 0.05
DUREE_CLIC_MAX = 0.15

# Probabilité de "rater" un clic et de devoir corriger (0.0 à 1.0)
# 0.05 = 5% de chance de rater
PROBABILITE_ERREUR_CLIC = 0.05

# -----------------------------------------------------------------------------
# HUMANISATION - PAUSES
# -----------------------------------------------------------------------------
# Délai entre chaque clic sur une ressource (en secondes)
DELAI_ENTRE_CLICS_MIN = 0.5
DELAI_ENTRE_CLICS_MAX = 2.0

# Probabilité de faire une "pause café" longue (0.0 à 1.0)
# 0.03 = 3% de chance à chaque cycle
PROBABILITE_PAUSE_LONGUE = 0.03

# Durée des pauses longues (en secondes)
PAUSE_LONGUE_MIN = 120   # 2 minutes
PAUSE_LONGUE_MAX = 300   # 5 minutes

# -----------------------------------------------------------------------------
# SESSION - DURÉE ET PAUSES AUTOMATIQUES
# -----------------------------------------------------------------------------
# Active ou désactive les pauses automatiques de session
# True = le bot fera des pauses régulières (recommandé)
# False = le bot tourne en continu (pour la nuit par exemple)
PAUSES_SESSION_ACTIVEES = True

# Si activé : durée d'une "session" avant pause (en minutes)
DUREE_SESSION_MIN = 30   # 30 minutes minimum
DUREE_SESSION_MAX = 60   # 60 minutes maximum

# Durée de la pause entre les sessions (en minutes)
PAUSE_ENTRE_SESSIONS_MIN = 5   # 5 minutes minimum
PAUSE_ENTRE_SESSIONS_MAX = 15  # 15 minutes maximum

# -----------------------------------------------------------------------------
# DÉTECTION VISUELLE
# -----------------------------------------------------------------------------
# Taille de la zone capturée autour de chaque position (en pixels)
# Une zone de 50x50 pixels sera capturée pour comparer
TAILLE_ZONE_CAPTURE = 50

# Seuil de similarité pour considérer que la ressource est présente (0.0 à 1.0)
# Plus c'est haut, plus la correspondance doit être exacte
# 0.85 = 85% de similarité requise
SEUIL_SIMILARITE = 0.85

# Fréquence de vérification quand on attend une ressource (en secondes)
FREQUENCE_VERIFICATION = 2.0

# -----------------------------------------------------------------------------
# CAPTURE DE FENÊTRE (avancé)
# -----------------------------------------------------------------------------
# Active la capture d'une fenêtre spécifique au lieu de tout l'écran
# True = capture uniquement la fenêtre du jeu (plus fiable si pas en plein écran)
# False = capture tout l'écran (mode par défaut, plus simple)
CAPTURE_FENETRE_ACTIVE = False

# Nom de la fenêtre du jeu à capturer (utilisé si CAPTURE_FENETRE_ACTIVE = True)
# Le bot cherchera une fenêtre contenant ce texte dans son titre
# Exemples : "Dofus" ou "Dofus - " suivi du nom du personnage
NOM_FENETRE_JEU = "Dofus"

# -----------------------------------------------------------------------------
# VÉRIFICATION INTERNET
# -----------------------------------------------------------------------------
# Délai entre chaque vérification de connexion quand déconnecté (en secondes)
DELAI_VERIFICATION_INTERNET = 5

# Nombre maximum de tentatives de reconnexion avant d'arrêter le bot
MAX_TENTATIVES_RECONNEXION = 60  # 60 * 5s = 5 minutes max

# -----------------------------------------------------------------------------
# FICHIERS ET DOSSIERS
# -----------------------------------------------------------------------------
# Nom du fichier où sont sauvegardées les positions
FICHIER_POSITIONS = 'positions.json'

# Dossier où sont stockées les images de référence
DOSSIER_IMAGES = 'images'

# -----------------------------------------------------------------------------
# AFFICHAGE ET LOGS
# -----------------------------------------------------------------------------
# Active ou désactive les messages dans la console
# True = affiche ce que fait le bot (recommandé pour débugger)
# False = mode silencieux
MODE_VERBOSE = True

# =============================================================================
# FIN DE LA CONFIGURATION
# =============================================================================
# Rappel : modifie uniquement ce fichier pour ajuster le comportement du bot !
# =============================================================================
