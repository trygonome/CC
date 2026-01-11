# =============================================================================
# GUI.PY - Interface graphique du bot de récolte
# =============================================================================
# Lance ce fichier pour démarrer le bot avec interface graphique !
# Commande : python gui.py
# =============================================================================

import sys
import os
import threading
import time
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import json

# Configure l'encodage UTF-8 pour Windows
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

# Ajoute le dossier courant au path pour les imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Import des modules du bot
import config
from detection import (
    charger_positions, sauvegarder_positions, ajouter_position,
    capturer_zone, sauvegarder_image_reference, ressource_presente,
    supprimer_toutes_positions
)

# =============================================================================
# CLASSE PRINCIPALE DE L'APPLICATION
# =============================================================================

class BotRecolteGUI:
    """
    Interface graphique principale du bot de récolte.

    Cette classe gère :
    - La fenêtre principale et tous les widgets
    - Les événements (clics, touches)
    - La communication avec les fonctions du bot
    """

    def __init__(self):
        """
        Initialise l'interface graphique.
        """
        # Crée la fenêtre principale
        self.fenetre = tk.Tk()
        self.fenetre.title("Bot de Récolte v1.0")
        self.fenetre.geometry("800x700")
        self.fenetre.configure(bg='#2b2b2b')

        # Variables d'état
        self.bot_actif = False
        self.mode_enregistrement = False
        self.thread_bot = None
        self.positions = []

        # Charge les positions existantes
        self.positions = charger_positions()

        # Configure le style
        self.configurer_style()

        # Crée les widgets
        self.creer_widgets()

        # Charge la configuration dans l'interface
        self.charger_config_dans_interface()

        # Met à jour la liste des positions
        self.actualiser_liste_positions()

        # Affiche l'avertissement
        self.log_message("========================================", "info")
        self.log_message("   BOT DE RÉCOLTE AUTOMATIQUE v1.0", "info")
        self.log_message("========================================", "info")
        self.log_message("", "info")
        self.log_message("⚠️ AVERTISSEMENT :", "warning")
        self.log_message("L'utilisation de bots est interdite", "warning")
        self.log_message("dans la plupart des jeux en ligne.", "warning")
        self.log_message("Risque de BAN PERMANENT !", "warning")
        self.log_message("", "info")
        self.log_message("Prêt. En attente d'instructions...", "info")

    def configurer_style(self):
        """
        Configure le style visuel de l'application (thème sombre).
        """
        style = ttk.Style()

        # Thème sombre
        self.couleurs = {
            'bg': '#2b2b2b',           # Fond principal
            'bg_clair': '#3c3c3c',     # Fond des cadres
            'bg_input': '#1e1e1e',     # Fond des champs
            'texte': '#ffffff',         # Texte principal
            'texte_dim': '#888888',    # Texte secondaire
            'accent': '#4a9eff',       # Couleur d'accent (bleu)
            'succes': '#4caf50',       # Vert
            'warning': '#ff9800',      # Orange
            'erreur': '#f44336',       # Rouge
            'bouton': '#0d47a1',       # Bouton principal
            'bouton_hover': '#1565c0'  # Bouton survol
        }

        # Configure les styles ttk
        style.configure('TFrame', background=self.couleurs['bg'])
        style.configure('TLabel', background=self.couleurs['bg'], foreground=self.couleurs['texte'])
        style.configure('TButton', padding=10)
        style.configure('TCheckbutton', background=self.couleurs['bg'], foreground=self.couleurs['texte'])
        style.configure('Header.TLabel', font=('Segoe UI', 14, 'bold'))
        style.configure('Status.TLabel', font=('Segoe UI', 10))

    def creer_widgets(self):
        """
        Crée tous les widgets de l'interface.
        """
        # Frame principal avec padding
        self.frame_principal = ttk.Frame(self.fenetre, padding=10)
        self.frame_principal.pack(fill=tk.BOTH, expand=True)

        # =====================================================================
        # HEADER - Titre et statut
        # =====================================================================
        self.creer_header()

        # =====================================================================
        # ZONE CENTRALE - Configuration et Positions
        # =====================================================================
        self.frame_central = ttk.Frame(self.frame_principal)
        self.frame_central.pack(fill=tk.BOTH, expand=True, pady=10)

        # Colonne gauche : Configuration
        self.creer_zone_configuration()

        # Colonne droite : Positions
        self.creer_zone_positions()

        # =====================================================================
        # ZONE DE LOG
        # =====================================================================
        self.creer_zone_log()

        # =====================================================================
        # BOUTONS D'ACTION
        # =====================================================================
        self.creer_boutons_action()

    def creer_header(self):
        """
        Crée l'en-tête avec le titre et l'indicateur de statut.
        """
        frame_header = ttk.Frame(self.frame_principal)
        frame_header.pack(fill=tk.X, pady=(0, 10))

        # Titre
        titre = ttk.Label(
            frame_header,
            text="🤖 Bot de Récolte Automatique",
            style='Header.TLabel'
        )
        titre.pack(side=tk.LEFT)

        # Statut
        self.label_statut = tk.Label(
            frame_header,
            text="● ARRÊTÉ",
            font=('Segoe UI', 10, 'bold'),
            fg=self.couleurs['erreur'],
            bg=self.couleurs['bg']
        )
        self.label_statut.pack(side=tk.RIGHT, padx=10)

    def creer_zone_configuration(self):
        """
        Crée la zone de configuration avec les options.
        """
        # Frame de configuration (gauche)
        frame_config = tk.LabelFrame(
            self.frame_central,
            text=" ⚙️ Configuration ",
            font=('Segoe UI', 10, 'bold'),
            fg=self.couleurs['accent'],
            bg=self.couleurs['bg_clair'],
            padx=10,
            pady=10
        )
        frame_config.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))

        # Variables pour les checkboxes
        self.var_pauses_session = tk.BooleanVar(value=config.PAUSES_SESSION_ACTIVEES)
        self.var_mode_verbose = tk.BooleanVar(value=config.MODE_VERBOSE)

        # Variables pour les sliders
        self.var_delai_min = tk.IntVar(value=config.DELAI_MINIMUM_CYCLE)
        self.var_delai_max = tk.IntVar(value=config.DELAI_MAXIMUM_CYCLE)
        self.var_seuil_similarite = tk.DoubleVar(value=config.SEUIL_SIMILARITE * 100)

        # Checkbox : Pauses de session
        cb_pauses = tk.Checkbutton(
            frame_config,
            text="Pauses de session (anti-détection)",
            variable=self.var_pauses_session,
            font=('Segoe UI', 9),
            fg=self.couleurs['texte'],
            bg=self.couleurs['bg_clair'],
            selectcolor=self.couleurs['bg_input'],
            activebackground=self.couleurs['bg_clair'],
            activeforeground=self.couleurs['texte'],
            command=self.on_config_change
        )
        cb_pauses.pack(anchor=tk.W, pady=2)

        # Checkbox : Mode verbose
        cb_verbose = tk.Checkbutton(
            frame_config,
            text="Afficher les logs détaillés",
            variable=self.var_mode_verbose,
            font=('Segoe UI', 9),
            fg=self.couleurs['texte'],
            bg=self.couleurs['bg_clair'],
            selectcolor=self.couleurs['bg_input'],
            activebackground=self.couleurs['bg_clair'],
            activeforeground=self.couleurs['texte'],
            command=self.on_config_change
        )
        cb_verbose.pack(anchor=tk.W, pady=2)

        # Séparateur
        ttk.Separator(frame_config, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=10)

        # Slider : Délai minimum entre cycles
        tk.Label(
            frame_config,
            text="Délai min entre cycles (sec) :",
            font=('Segoe UI', 9),
            fg=self.couleurs['texte'],
            bg=self.couleurs['bg_clair']
        ).pack(anchor=tk.W)

        frame_delai_min = tk.Frame(frame_config, bg=self.couleurs['bg_clair'])
        frame_delai_min.pack(fill=tk.X, pady=2)

        self.slider_delai_min = tk.Scale(
            frame_delai_min,
            from_=5, to=300,
            orient=tk.HORIZONTAL,
            variable=self.var_delai_min,
            font=('Segoe UI', 8),
            fg=self.couleurs['texte'],
            bg=self.couleurs['bg_clair'],
            troughcolor=self.couleurs['bg_input'],
            highlightthickness=0,
            command=lambda x: self.on_config_change()
        )
        self.slider_delai_min.pack(fill=tk.X)

        # Slider : Délai maximum entre cycles
        tk.Label(
            frame_config,
            text="Délai max entre cycles (sec) :",
            font=('Segoe UI', 9),
            fg=self.couleurs['texte'],
            bg=self.couleurs['bg_clair']
        ).pack(anchor=tk.W, pady=(10, 0))

        self.slider_delai_max = tk.Scale(
            frame_config,
            from_=10, to=600,
            orient=tk.HORIZONTAL,
            variable=self.var_delai_max,
            font=('Segoe UI', 8),
            fg=self.couleurs['texte'],
            bg=self.couleurs['bg_clair'],
            troughcolor=self.couleurs['bg_input'],
            highlightthickness=0,
            command=lambda x: self.on_config_change()
        )
        self.slider_delai_max.pack(fill=tk.X)

        # Slider : Seuil de similarité
        tk.Label(
            frame_config,
            text="Seuil de détection (%) :",
            font=('Segoe UI', 9),
            fg=self.couleurs['texte'],
            bg=self.couleurs['bg_clair']
        ).pack(anchor=tk.W, pady=(10, 0))

        self.slider_seuil = tk.Scale(
            frame_config,
            from_=50, to=100,
            orient=tk.HORIZONTAL,
            variable=self.var_seuil_similarite,
            font=('Segoe UI', 8),
            fg=self.couleurs['texte'],
            bg=self.couleurs['bg_clair'],
            troughcolor=self.couleurs['bg_input'],
            highlightthickness=0,
            command=lambda x: self.on_config_change()
        )
        self.slider_seuil.pack(fill=tk.X)

        # Info sur les touches
        ttk.Separator(frame_config, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=10)

        tk.Label(
            frame_config,
            text="📌 Raccourcis clavier :",
            font=('Segoe UI', 9, 'bold'),
            fg=self.couleurs['accent'],
            bg=self.couleurs['bg_clair']
        ).pack(anchor=tk.W)

        tk.Label(
            frame_config,
            text=f"  {config.TOUCHE_ENREGISTRER.upper()} = Enregistrer position",
            font=('Segoe UI', 9),
            fg=self.couleurs['texte_dim'],
            bg=self.couleurs['bg_clair']
        ).pack(anchor=tk.W)

        tk.Label(
            frame_config,
            text=f"  {config.TOUCHE_TERMINER_ENREGISTREMENT.upper()} = Terminer enregistrement",
            font=('Segoe UI', 9),
            fg=self.couleurs['texte_dim'],
            bg=self.couleurs['bg_clair']
        ).pack(anchor=tk.W)

        tk.Label(
            frame_config,
            text=f"  {config.TOUCHE_ARRET_URGENCE.upper()} = ARRÊT D'URGENCE",
            font=('Segoe UI', 9),
            fg=self.couleurs['erreur'],
            bg=self.couleurs['bg_clair']
        ).pack(anchor=tk.W)

    def creer_zone_positions(self):
        """
        Crée la zone d'affichage des positions enregistrées.
        """
        # Frame des positions (droite)
        frame_positions = tk.LabelFrame(
            self.frame_central,
            text=" 📍 Positions enregistrées ",
            font=('Segoe UI', 10, 'bold'),
            fg=self.couleurs['accent'],
            bg=self.couleurs['bg_clair'],
            padx=10,
            pady=10
        )
        frame_positions.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(5, 0))

        # Liste des positions
        self.liste_positions = tk.Listbox(
            frame_positions,
            font=('Consolas', 10),
            fg=self.couleurs['texte'],
            bg=self.couleurs['bg_input'],
            selectbackground=self.couleurs['accent'],
            selectforeground='white',
            height=10,
            activestyle='none'
        )
        self.liste_positions.pack(fill=tk.BOTH, expand=True)

        # Scrollbar pour la liste
        scrollbar = ttk.Scrollbar(self.liste_positions, orient=tk.VERTICAL)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.liste_positions.config(yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.liste_positions.yview)

        # Boutons pour gérer les positions
        frame_btn_positions = tk.Frame(frame_positions, bg=self.couleurs['bg_clair'])
        frame_btn_positions.pack(fill=tk.X, pady=(10, 0))

        btn_supprimer = tk.Button(
            frame_btn_positions,
            text="🗑️ Supprimer tout",
            font=('Segoe UI', 9),
            fg='white',
            bg=self.couleurs['erreur'],
            activebackground='#d32f2f',
            activeforeground='white',
            relief=tk.FLAT,
            padx=10,
            pady=5,
            command=self.supprimer_positions
        )
        btn_supprimer.pack(side=tk.LEFT)

        # Label compteur
        self.label_compteur = tk.Label(
            frame_btn_positions,
            text="0 position(s)",
            font=('Segoe UI', 9),
            fg=self.couleurs['texte_dim'],
            bg=self.couleurs['bg_clair']
        )
        self.label_compteur.pack(side=tk.RIGHT)

    def creer_zone_log(self):
        """
        Crée la zone d'affichage des logs.
        """
        frame_log = tk.LabelFrame(
            self.frame_principal,
            text=" 📋 Journal d'activité ",
            font=('Segoe UI', 10, 'bold'),
            fg=self.couleurs['accent'],
            bg=self.couleurs['bg_clair'],
            padx=10,
            pady=10
        )
        frame_log.pack(fill=tk.BOTH, expand=True, pady=10)

        # Zone de texte avec scrollbar
        self.zone_log = scrolledtext.ScrolledText(
            frame_log,
            font=('Consolas', 9),
            fg=self.couleurs['texte'],
            bg=self.couleurs['bg_input'],
            height=8,
            state=tk.DISABLED,
            wrap=tk.WORD
        )
        self.zone_log.pack(fill=tk.BOTH, expand=True)

        # Tags pour les couleurs
        self.zone_log.tag_config('info', foreground=self.couleurs['texte'])
        self.zone_log.tag_config('succes', foreground=self.couleurs['succes'])
        self.zone_log.tag_config('warning', foreground=self.couleurs['warning'])
        self.zone_log.tag_config('erreur', foreground=self.couleurs['erreur'])

    def creer_boutons_action(self):
        """
        Crée les boutons d'action principaux.
        """
        frame_boutons = tk.Frame(self.frame_principal, bg=self.couleurs['bg'])
        frame_boutons.pack(fill=tk.X)

        # Style commun des boutons
        btn_style = {
            'font': ('Segoe UI', 10, 'bold'),
            'fg': 'white',
            'relief': tk.FLAT,
            'padx': 20,
            'pady': 10,
            'cursor': 'hand2'
        }

        # Bouton : Enregistrer positions
        self.btn_enregistrer = tk.Button(
            frame_boutons,
            text="📍 Enregistrer",
            bg='#1976d2',
            activebackground='#1565c0',
            activeforeground='white',
            command=self.demarrer_enregistrement,
            **btn_style
        )
        self.btn_enregistrer.pack(side=tk.LEFT, padx=5)

        # Bouton : Capturer images
        self.btn_capturer = tk.Button(
            frame_boutons,
            text="📸 Capturer",
            bg='#7b1fa2',
            activebackground='#6a1b9a',
            activeforeground='white',
            command=self.capturer_images,
            **btn_style
        )
        self.btn_capturer.pack(side=tk.LEFT, padx=5)

        # Bouton : Lancer récolte
        self.btn_lancer = tk.Button(
            frame_boutons,
            text="▶️ Lancer",
            bg=self.couleurs['succes'],
            activebackground='#388e3c',
            activeforeground='white',
            command=self.lancer_recolte,
            **btn_style
        )
        self.btn_lancer.pack(side=tk.LEFT, padx=5)

        # Bouton : Arrêter
        self.btn_arreter = tk.Button(
            frame_boutons,
            text="⏹️ Arrêter",
            bg=self.couleurs['erreur'],
            activebackground='#d32f2f',
            activeforeground='white',
            command=self.arreter_bot,
            state=tk.DISABLED,
            **btn_style
        )
        self.btn_arreter.pack(side=tk.LEFT, padx=5)

        # Bouton : Quitter
        btn_quitter = tk.Button(
            frame_boutons,
            text="✖️ Quitter",
            bg='#424242',
            activebackground='#616161',
            activeforeground='white',
            command=self.quitter,
            **btn_style
        )
        btn_quitter.pack(side=tk.RIGHT, padx=5)

    # =========================================================================
    # FONCTIONS UTILITAIRES
    # =========================================================================

    def log_message(self, message, niveau='info'):
        """
        Ajoute un message dans la zone de log.

        Paramètres :
        - message : le texte à afficher
        - niveau : 'info', 'succes', 'warning', 'erreur'
        """
        self.zone_log.config(state=tk.NORMAL)

        # Ajoute l'heure
        heure = time.strftime("%H:%M:%S")
        texte = f"[{heure}] {message}\n"

        self.zone_log.insert(tk.END, texte, niveau)
        self.zone_log.see(tk.END)  # Scroll vers le bas

        self.zone_log.config(state=tk.DISABLED)

    def actualiser_liste_positions(self):
        """
        Met à jour l'affichage de la liste des positions.
        """
        self.liste_positions.delete(0, tk.END)

        for pos in self.positions:
            texte = f"{pos['nom']} : ({pos['x']}, {pos['y']})"
            self.liste_positions.insert(tk.END, texte)

        self.label_compteur.config(text=f"{len(self.positions)} position(s)")

    def charger_config_dans_interface(self):
        """
        Charge les valeurs de config.py dans l'interface.
        """
        self.var_pauses_session.set(config.PAUSES_SESSION_ACTIVEES)
        self.var_mode_verbose.set(config.MODE_VERBOSE)
        self.var_delai_min.set(config.DELAI_MINIMUM_CYCLE)
        self.var_delai_max.set(config.DELAI_MAXIMUM_CYCLE)
        self.var_seuil_similarite.set(config.SEUIL_SIMILARITE * 100)

    def on_config_change(self):
        """
        Appelé quand une option de configuration change.
        Met à jour les valeurs dans le module config.
        """
        config.PAUSES_SESSION_ACTIVEES = self.var_pauses_session.get()
        config.MODE_VERBOSE = self.var_mode_verbose.get()
        config.DELAI_MINIMUM_CYCLE = self.var_delai_min.get()
        config.DELAI_MAXIMUM_CYCLE = self.var_delai_max.get()
        config.SEUIL_SIMILARITE = self.var_seuil_similarite.get() / 100

    def mettre_a_jour_statut(self, texte, couleur):
        """
        Met à jour l'indicateur de statut.
        """
        self.label_statut.config(text=texte, fg=couleur)

    # =========================================================================
    # ACTIONS PRINCIPALES
    # =========================================================================

    def demarrer_enregistrement(self):
        """
        Démarre le mode enregistrement des positions.
        """
        if self.bot_actif:
            messagebox.showwarning("Attention", "Arrête d'abord le bot avant d'enregistrer !")
            return

        self.mode_enregistrement = True
        self.mettre_a_jour_statut("● ENREGISTREMENT", self.couleurs['warning'])

        self.log_message("", "info")
        self.log_message("=== MODE ENREGISTREMENT ===", "warning")
        self.log_message(f"Appuie sur '{config.TOUCHE_ENREGISTRER.upper()}' pour enregistrer une position", "info")
        self.log_message(f"Appuie sur '{config.TOUCHE_TERMINER_ENREGISTREMENT.upper()}' pour terminer", "info")

        # Désactive les boutons
        self.btn_enregistrer.config(state=tk.DISABLED)
        self.btn_capturer.config(state=tk.DISABLED)
        self.btn_lancer.config(state=tk.DISABLED)

        # Lance le thread d'enregistrement
        self.thread_bot = threading.Thread(target=self.thread_enregistrement, daemon=True)
        self.thread_bot.start()

    def thread_enregistrement(self):
        """
        Thread pour l'enregistrement des positions.
        """
        import keyboard
        import pyautogui

        while self.mode_enregistrement:
            # Vérifie l'arrêt
            if keyboard.is_pressed(config.TOUCHE_ARRET_URGENCE):
                self.fenetre.after(0, lambda: self.log_message("Enregistrement annulé !", "erreur"))
                break

            # Enregistre une position
            if keyboard.is_pressed(config.TOUCHE_ENREGISTRER):
                x, y = pyautogui.position()
                nom = ajouter_position(x, y, self.positions)

                self.fenetre.after(0, lambda n=nom, px=x, py=y: self.log_message(
                    f"✅ Position enregistrée : {n} ({px}, {py})", "succes"
                ))
                self.fenetre.after(0, self.actualiser_liste_positions)

                # Attend que la touche soit relâchée
                while keyboard.is_pressed(config.TOUCHE_ENREGISTRER):
                    time.sleep(0.1)
                time.sleep(0.3)

            # Termine l'enregistrement
            if keyboard.is_pressed(config.TOUCHE_TERMINER_ENREGISTREMENT):
                sauvegarder_positions(self.positions)
                self.fenetre.after(0, lambda: self.log_message(
                    f"💾 {len(self.positions)} position(s) sauvegardée(s) !", "succes"
                ))
                break

            time.sleep(0.05)

        # Fin de l'enregistrement
        self.mode_enregistrement = False
        self.fenetre.after(0, self.fin_enregistrement)

    def fin_enregistrement(self):
        """
        Appelé à la fin de l'enregistrement.
        """
        self.mettre_a_jour_statut("● ARRÊTÉ", self.couleurs['erreur'])
        self.btn_enregistrer.config(state=tk.NORMAL)
        self.btn_capturer.config(state=tk.NORMAL)
        self.btn_lancer.config(state=tk.NORMAL)
        self.log_message("=== FIN ENREGISTREMENT ===", "info")

    def capturer_images(self):
        """
        Capture les images de référence pour toutes les positions.
        """
        if not self.positions:
            messagebox.showwarning("Attention", "Aucune position enregistrée !")
            return

        reponse = messagebox.askyesno(
            "Capture des images",
            "Les ressources sont-elles VISIBLES à l'écran ?\n\n"
            "Le bot va capturer une image de chaque position.\n"
            "Assure-toi que les ressources sont présentes !"
        )

        if not reponse:
            return

        self.log_message("", "info")
        self.log_message("=== CAPTURE DES IMAGES ===", "warning")

        for i, pos in enumerate(self.positions):
            x, y = pos['x'], pos['y']
            nom = pos['nom']

            self.log_message(f"[{i+1}/{len(self.positions)}] Capture de {nom}...", "info")

            image = capturer_zone(x, y)
            sauvegarder_image_reference(image, nom)

            time.sleep(0.3)

        self.log_message("✅ Toutes les images ont été capturées !", "succes")
        messagebox.showinfo("Succès", "Images de référence capturées !\nTu peux maintenant lancer la récolte.")

    def lancer_recolte(self):
        """
        Lance la boucle de récolte automatique.
        """
        if not self.positions:
            messagebox.showwarning("Attention", "Aucune position enregistrée !")
            return

        reponse = messagebox.askyesno(
            "Lancer la récolte",
            "⚠️ RAPPEL : L'automatisation peut entraîner un BAN !\n\n"
            "Es-tu sûr de vouloir lancer le bot ?"
        )

        if not reponse:
            return

        self.bot_actif = True
        self.mettre_a_jour_statut("● EN COURS", self.couleurs['succes'])

        # Active/désactive les boutons
        self.btn_enregistrer.config(state=tk.DISABLED)
        self.btn_capturer.config(state=tk.DISABLED)
        self.btn_lancer.config(state=tk.DISABLED)
        self.btn_arreter.config(state=tk.NORMAL)

        self.log_message("", "info")
        self.log_message("=== DÉMARRAGE DE LA RÉCOLTE ===", "succes")
        self.log_message(f"Appuie sur '{config.TOUCHE_ARRET_URGENCE.upper()}' pour arrêter", "warning")

        # Lance le thread de récolte
        self.thread_bot = threading.Thread(target=self.thread_recolte, daemon=True)
        self.thread_bot.start()

    def thread_recolte(self):
        """
        Thread principal de récolte automatique.
        """
        import keyboard
        import random
        from humanisation import (
            cliquer_humain, faire_pause_humaine, verifier_pause_longue,
            attendre, micro_mouvement_aleatoire, delai_gaussien
        )

        cycles = 0
        ressources = 0

        while self.bot_actif:
            # Vérifie l'arrêt d'urgence
            if keyboard.is_pressed(config.TOUCHE_ARRET_URGENCE):
                self.fenetre.after(0, lambda: self.log_message("🛑 ARRÊT D'URGENCE !", "erreur"))
                break

            cycles += 1
            self.fenetre.after(0, lambda c=cycles: self.log_message(f"--- Cycle #{c} ---", "info"))

            # Parcourt les positions
            for pos in self.positions:
                if not self.bot_actif:
                    break

                x, y = pos['x'], pos['y']
                nom = pos['nom']

                # Vérifie si la ressource est présente
                if ressource_presente(x, y, nom):
                    self.fenetre.after(0, lambda n=nom: self.log_message(f"✅ Ressource détectée : {n}", "succes"))

                    cliquer_humain(x, y)
                    ressources += 1
                    faire_pause_humaine()
                else:
                    self.fenetre.after(0, lambda n=nom: self.log_message(f"⏳ Absent : {n}", "info"))

                # Micro-mouvement aléatoire
                if random.random() < 0.1:
                    micro_mouvement_aleatoire()

                faire_pause_humaine()

            # Pause café ?
            if verifier_pause_longue():
                self.fenetre.after(0, lambda: self.log_message("☕ Pause café...", "warning"))

            # Stats
            self.fenetre.after(0, lambda c=cycles, r=ressources: self.log_message(
                f"📊 {c} cycles, {r} ressources récoltées", "info"
            ))

            # Attente avant prochain cycle
            delai = delai_gaussien(config.DELAI_MINIMUM_CYCLE, config.DELAI_MAXIMUM_CYCLE)
            self.fenetre.after(0, lambda d=delai: self.log_message(f"⏳ Attente {d:.0f}s...", "info"))

            # Attente interruptible
            debut = time.time()
            while time.time() - debut < delai and self.bot_actif:
                if keyboard.is_pressed(config.TOUCHE_ARRET_URGENCE):
                    self.bot_actif = False
                    break
                time.sleep(0.5)

        # Fin de la récolte
        self.fenetre.after(0, lambda c=cycles, r=ressources: self.fin_recolte(c, r))

    def fin_recolte(self, cycles, ressources):
        """
        Appelé à la fin de la récolte.
        """
        self.bot_actif = False
        self.mettre_a_jour_statut("● ARRÊTÉ", self.couleurs['erreur'])

        self.btn_enregistrer.config(state=tk.NORMAL)
        self.btn_capturer.config(state=tk.NORMAL)
        self.btn_lancer.config(state=tk.NORMAL)
        self.btn_arreter.config(state=tk.DISABLED)

        self.log_message("=== RÉCOLTE TERMINÉE ===", "warning")
        self.log_message(f"Cycles : {cycles} | Ressources : {ressources}", "info")

    def arreter_bot(self):
        """
        Arrête le bot en cours d'exécution.
        """
        self.bot_actif = False
        self.mode_enregistrement = False
        self.log_message("Arrêt demandé...", "warning")

    def supprimer_positions(self):
        """
        Supprime toutes les positions après confirmation.
        """
        if not self.positions:
            messagebox.showinfo("Info", "Aucune position à supprimer.")
            return

        reponse = messagebox.askyesno(
            "Confirmation",
            f"Supprimer les {len(self.positions)} position(s) ?\n\n"
            "Cette action est irréversible !"
        )

        if reponse:
            supprimer_toutes_positions()
            self.positions = []
            self.actualiser_liste_positions()
            self.log_message("🗑️ Toutes les positions ont été supprimées", "warning")

    def quitter(self):
        """
        Ferme l'application proprement.
        """
        if self.bot_actif:
            reponse = messagebox.askyesno(
                "Quitter",
                "Le bot est en cours d'exécution !\nVeux-tu vraiment quitter ?"
            )
            if not reponse:
                return
            self.bot_actif = False

        self.fenetre.destroy()

    def lancer(self):
        """
        Lance la boucle principale de l'interface.
        """
        # Gère la fermeture de la fenêtre
        self.fenetre.protocol("WM_DELETE_WINDOW", self.quitter)

        # Lance la boucle tkinter
        self.fenetre.mainloop()


# =============================================================================
# POINT D'ENTRÉE
# =============================================================================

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
        messagebox.showerror(
            "Modules manquants",
            f"Installe les modules suivants :\n\n"
            f"pip install {' '.join(modules_manquants)}"
        )
        return False

    return True


if __name__ == "__main__":
    if verifier_prerequis():
        app = BotRecolteGUI()
        app.lancer()
