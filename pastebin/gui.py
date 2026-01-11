"""
gui.py - Interface graphique principale de l'application Pastebin

Ce module contient toute l'interface utilisateur construite avec Tkinter.
L'interface est divisée en deux panneaux :
- Gauche : Liste des pastes avec filtres
- Droite : Éditeur/visualiseur de paste
"""

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from typing import Optional, Callable

from config import (
    APP_TITLE, WINDOW_WIDTH, WINDOW_HEIGHT, COLORS,
    FONT_FAMILY, FONT_SIZE, FONT_SIZE_TITLE,
    DEFAULT_CATEGORIES, SYNTAX_LANGUAGES, EXPIRATION_OPTIONS, MESSAGES
)
from database import (
    init_database, create_paste, get_paste, get_all_pastes,
    update_paste, delete_paste, toggle_favorite
)
from utils import (
    copy_to_clipboard, format_relative_date, get_expiration_text,
    truncate_text, is_startup_enabled, toggle_startup
)
from syntax_highlighter import (
    setup_text_tags, apply_syntax_highlighting, is_pygments_available
)


class PastebinApp:
    """
    Classe principale de l'application Pastebin.

    Gère la fenêtre principale, les événements et l'état de l'application.
    """

    def __init__(self, root: tk.Tk):
        """
        Initialise l'application.

        Args:
            root: La fenêtre Tkinter principale
        """
        self.root = root
        self.current_paste_id: Optional[int] = None  # ID du paste en cours d'édition
        self.is_editing = False  # Mode édition ou création

        # Configurer la fenêtre principale
        self._setup_window()

        # Initialiser la base de données
        init_database()

        # Créer l'interface
        self._create_widgets()

        # Charger les pastes
        self.refresh_paste_list()

    def _setup_window(self):
        """Configure la fenêtre principale."""
        self.root.title(APP_TITLE)
        self.root.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
        self.root.minsize(800, 500)

        # Couleur de fond
        self.root.configure(bg=COLORS["bg_dark"])

        # Centrer la fenêtre
        self.root.update_idletasks()
        x = (self.root.winfo_screenwidth() - WINDOW_WIDTH) // 2
        y = (self.root.winfo_screenheight() - WINDOW_HEIGHT) // 2
        self.root.geometry(f"+{x}+{y}")

    def _create_widgets(self):
        """Crée tous les widgets de l'interface."""
        # Frame principal avec deux colonnes
        self.main_frame = tk.Frame(self.root, bg=COLORS["bg_dark"])
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Configurer le grid
        self.main_frame.columnconfigure(0, weight=1, minsize=300)
        self.main_frame.columnconfigure(1, weight=2, minsize=400)
        self.main_frame.rowconfigure(0, weight=1)

        # Panneau gauche (liste des pastes)
        self._create_left_panel()

        # Panneau droit (éditeur)
        self._create_right_panel()

    def _create_left_panel(self):
        """Crée le panneau gauche avec la liste des pastes."""
        left_frame = tk.Frame(self.main_frame, bg=COLORS["bg_medium"])
        left_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 5))

        # En-tête avec bouton nouveau
        header = tk.Frame(left_frame, bg=COLORS["bg_medium"])
        header.pack(fill=tk.X, padx=10, pady=10)

        title = tk.Label(
            header,
            text="Mes Pastes",
            font=(FONT_FAMILY, FONT_SIZE_TITLE, "bold"),
            fg=COLORS["text"],
            bg=COLORS["bg_medium"]
        )
        title.pack(side=tk.LEFT)

        # Bouton nouveau paste
        self.btn_new = tk.Button(
            header,
            text="+ Nouveau",
            font=(FONT_FAMILY, FONT_SIZE),
            fg=COLORS["text"],
            bg=COLORS["accent"],
            activebackground=COLORS["accent_hover"],
            activeforeground=COLORS["text"],
            relief=tk.FLAT,
            cursor="hand2",
            command=self.new_paste
        )
        self.btn_new.pack(side=tk.RIGHT)

        # Barre de recherche
        search_frame = tk.Frame(left_frame, bg=COLORS["bg_medium"])
        search_frame.pack(fill=tk.X, padx=10, pady=(0, 10))

        self.search_var = tk.StringVar()
        # Note: le trace est ajouté à la fin de _create_left_panel()

        self.search_entry = tk.Entry(
            search_frame,
            textvariable=self.search_var,
            font=(FONT_FAMILY, FONT_SIZE),
            fg=COLORS["text"],
            bg=COLORS["bg_light"],
            insertbackground=COLORS["text"],
            relief=tk.FLAT
        )
        self.search_entry.pack(fill=tk.X, ipady=5)
        self.search_entry.insert(0, "Rechercher...")
        self.search_entry.bind("<FocusIn>", self._on_search_focus_in)
        self.search_entry.bind("<FocusOut>", self._on_search_focus_out)

        # Filtres (catégorie + favoris)
        filter_frame = tk.Frame(left_frame, bg=COLORS["bg_medium"])
        filter_frame.pack(fill=tk.X, padx=10, pady=(0, 10))

        # Dropdown catégorie
        self.category_filter_var = tk.StringVar(value="Toutes")
        categories = ["Toutes"] + DEFAULT_CATEGORIES

        self.category_filter = ttk.Combobox(
            filter_frame,
            textvariable=self.category_filter_var,
            values=categories,
            state="readonly",
            width=15
        )
        self.category_filter.pack(side=tk.LEFT)
        self.category_filter.bind("<<ComboboxSelected>>", lambda e: self.refresh_paste_list())

        # Checkbox favoris
        self.favorites_only_var = tk.BooleanVar(value=False)
        self.favorites_check = tk.Checkbutton(
            filter_frame,
            text="Favoris",
            variable=self.favorites_only_var,
            font=(FONT_FAMILY, FONT_SIZE - 1),
            fg=COLORS["favorite"],
            bg=COLORS["bg_medium"],
            selectcolor=COLORS["bg_light"],
            activebackground=COLORS["bg_medium"],
            command=self.refresh_paste_list
        )
        self.favorites_check.pack(side=tk.RIGHT)

        # Liste des pastes (avec scrollbar)
        list_frame = tk.Frame(left_frame, bg=COLORS["bg_medium"])
        list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))

        self.paste_listbox = tk.Listbox(
            list_frame,
            font=(FONT_FAMILY, FONT_SIZE),
            fg=COLORS["text"],
            bg=COLORS["bg_light"],
            selectbackground=COLORS["accent"],
            selectforeground=COLORS["text"],
            relief=tk.FLAT,
            highlightthickness=0,
            activestyle="none"
        )
        self.paste_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.paste_listbox.bind("<<ListboxSelect>>", self.on_paste_select)

        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.paste_listbox.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.paste_listbox.configure(yscrollcommand=scrollbar.set)

        # Bouton paramètres (démarrage auto)
        settings_frame = tk.Frame(left_frame, bg=COLORS["bg_medium"])
        settings_frame.pack(fill=tk.X, padx=10, pady=(0, 10))

        self.startup_var = tk.BooleanVar(value=is_startup_enabled())
        self.startup_check = tk.Checkbutton(
            settings_frame,
            text="Lancer au démarrage",
            variable=self.startup_var,
            font=(FONT_FAMILY, FONT_SIZE - 1),
            fg=COLORS["text_dim"],
            bg=COLORS["bg_medium"],
            selectcolor=COLORS["bg_light"],
            activebackground=COLORS["bg_medium"],
            command=self.toggle_startup_setting
        )
        self.startup_check.pack(side=tk.LEFT)

        # Stockage des IDs des pastes affichés
        self.displayed_paste_ids = []

        # Activer la recherche en temps réel (après création de tous les widgets)
        self.search_var.trace("w", lambda *args: self.on_search())

    def _create_right_panel(self):
        """Crée le panneau droit avec l'éditeur de paste."""
        right_frame = tk.Frame(self.main_frame, bg=COLORS["bg_medium"])
        right_frame.grid(row=0, column=1, sticky="nsew", padx=(5, 0))

        # En-tête avec titre et actions
        header = tk.Frame(right_frame, bg=COLORS["bg_medium"])
        header.pack(fill=tk.X, padx=10, pady=10)

        # Titre du paste
        self.title_var = tk.StringVar()
        self.title_entry = tk.Entry(
            header,
            textvariable=self.title_var,
            font=(FONT_FAMILY, FONT_SIZE_TITLE, "bold"),
            fg=COLORS["text"],
            bg=COLORS["bg_light"],
            insertbackground=COLORS["text"],
            relief=tk.FLAT,
            width=40
        )
        self.title_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=5)

        # Boutons d'action
        actions_frame = tk.Frame(header, bg=COLORS["bg_medium"])
        actions_frame.pack(side=tk.RIGHT, padx=(10, 0))

        # Bouton favori
        self.btn_favorite = tk.Button(
            actions_frame,
            text="★",
            font=(FONT_FAMILY, FONT_SIZE + 4),
            fg=COLORS["text_dim"],
            bg=COLORS["bg_medium"],
            relief=tk.FLAT,
            cursor="hand2",
            command=self.toggle_favorite
        )
        self.btn_favorite.pack(side=tk.LEFT, padx=2)

        # Bouton copier
        self.btn_copy = tk.Button(
            actions_frame,
            text="Copier",
            font=(FONT_FAMILY, FONT_SIZE),
            fg=COLORS["text"],
            bg=COLORS["bg_light"],
            relief=tk.FLAT,
            cursor="hand2",
            command=self.copy_paste
        )
        self.btn_copy.pack(side=tk.LEFT, padx=2)

        # Bouton supprimer
        self.btn_delete = tk.Button(
            actions_frame,
            text="Supprimer",
            font=(FONT_FAMILY, FONT_SIZE),
            fg=COLORS["error"],
            bg=COLORS["bg_light"],
            relief=tk.FLAT,
            cursor="hand2",
            command=self.delete_paste
        )
        self.btn_delete.pack(side=tk.LEFT, padx=2)

        # Options (catégorie + expiration)
        options_frame = tk.Frame(right_frame, bg=COLORS["bg_medium"])
        options_frame.pack(fill=tk.X, padx=10, pady=(0, 10))

        # Catégorie
        tk.Label(
            options_frame,
            text="Catégorie:",
            font=(FONT_FAMILY, FONT_SIZE),
            fg=COLORS["text_dim"],
            bg=COLORS["bg_medium"]
        ).pack(side=tk.LEFT)

        self.category_var = tk.StringVar(value="Général")
        self.category_combo = ttk.Combobox(
            options_frame,
            textvariable=self.category_var,
            values=DEFAULT_CATEGORIES,
            state="readonly",
            width=12
        )
        self.category_combo.pack(side=tk.LEFT, padx=(5, 20))
        self.category_combo.bind("<<ComboboxSelected>>", self.on_category_change)

        # Expiration
        tk.Label(
            options_frame,
            text="Expiration:",
            font=(FONT_FAMILY, FONT_SIZE),
            fg=COLORS["text_dim"],
            bg=COLORS["bg_medium"]
        ).pack(side=tk.LEFT)

        self.expiration_var = tk.StringVar(value="Jamais")
        self.expiration_combo = ttk.Combobox(
            options_frame,
            textvariable=self.expiration_var,
            values=list(EXPIRATION_OPTIONS.keys()),
            state="readonly",
            width=10
        )
        self.expiration_combo.pack(side=tk.LEFT, padx=(5, 20))

        # Info expiration
        self.expiration_label = tk.Label(
            options_frame,
            text="",
            font=(FONT_FAMILY, FONT_SIZE - 1),
            fg=COLORS["text_dim"],
            bg=COLORS["bg_medium"]
        )
        self.expiration_label.pack(side=tk.LEFT)

        # Zone de texte principale
        text_frame = tk.Frame(right_frame, bg=COLORS["bg_medium"])
        text_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))

        self.content_text = tk.Text(
            text_frame,
            font=(FONT_FAMILY, FONT_SIZE),
            fg=COLORS["text"],
            bg=COLORS["bg_light"],
            insertbackground=COLORS["text"],
            relief=tk.FLAT,
            wrap=tk.NONE,
            undo=True
        )
        self.content_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Scrollbars
        yscroll = ttk.Scrollbar(text_frame, orient=tk.VERTICAL, command=self.content_text.yview)
        yscroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.content_text.configure(yscrollcommand=yscroll.set)

        xscroll = ttk.Scrollbar(right_frame, orient=tk.HORIZONTAL, command=self.content_text.xview)
        xscroll.pack(fill=tk.X, padx=10, pady=(0, 5))
        self.content_text.configure(xscrollcommand=xscroll.set)

        # Configurer les tags de coloration syntaxique
        setup_text_tags(self.content_text)

        # Binding pour la coloration en temps réel
        self.content_text.bind("<KeyRelease>", self._on_content_change)

        # Bouton sauvegarder
        save_frame = tk.Frame(right_frame, bg=COLORS["bg_medium"])
        save_frame.pack(fill=tk.X, padx=10, pady=(0, 10))

        self.btn_save = tk.Button(
            save_frame,
            text="Sauvegarder",
            font=(FONT_FAMILY, FONT_SIZE, "bold"),
            fg=COLORS["text"],
            bg=COLORS["success"],
            activebackground=COLORS["accent_hover"],
            relief=tk.FLAT,
            cursor="hand2",
            command=self.save_paste
        )
        self.btn_save.pack(side=tk.RIGHT, ipadx=20, ipady=5)

        # Label de statut
        self.status_label = tk.Label(
            save_frame,
            text="",
            font=(FONT_FAMILY, FONT_SIZE - 1),
            fg=COLORS["text_dim"],
            bg=COLORS["bg_medium"]
        )
        self.status_label.pack(side=tk.LEFT)

        # Commencer avec un nouveau paste vide
        self.clear_editor()

    # =========================================================================
    # MÉTHODES DE GESTION DES PASTES
    # =========================================================================

    def refresh_paste_list(self):
        """Rafraîchit la liste des pastes avec les filtres actuels."""
        # Récupérer les filtres
        category = self.category_filter_var.get()
        if category == "Toutes":
            category = None

        favorites_only = self.favorites_only_var.get()

        search = self.search_var.get()
        if search == "Rechercher..." or not search:
            search = None

        # Récupérer les pastes
        pastes = get_all_pastes(
            category=category,
            favorites_only=favorites_only,
            search_query=search
        )

        # Vider la liste
        self.paste_listbox.delete(0, tk.END)
        self.displayed_paste_ids = []

        # Remplir la liste
        for paste in pastes:
            # Formater l'affichage
            star = "★ " if paste["is_favorite"] else ""
            title = truncate_text(paste["title"], 30)
            date = format_relative_date(paste["updated_at"])

            display_text = f"{star}{title} ({date})"

            self.paste_listbox.insert(tk.END, display_text)
            self.displayed_paste_ids.append(paste["id"])

    def on_paste_select(self, event):
        """Appelé quand un paste est sélectionné dans la liste."""
        selection = self.paste_listbox.curselection()
        if not selection:
            return

        index = selection[0]
        paste_id = self.displayed_paste_ids[index]

        self.load_paste(paste_id)

    def load_paste(self, paste_id: int):
        """Charge un paste dans l'éditeur."""
        paste = get_paste(paste_id)
        if not paste:
            return

        self.current_paste_id = paste_id
        self.is_editing = True

        # Remplir les champs
        self.title_var.set(paste["title"])
        self.category_var.set(paste["category"])

        # Contenu
        self.content_text.delete("1.0", tk.END)
        self.content_text.insert("1.0", paste["content"])

        # Appliquer la coloration syntaxique
        language = SYNTAX_LANGUAGES.get(paste["category"], "text")
        apply_syntax_highlighting(self.content_text, paste["content"], language)

        # Favori
        self._update_favorite_button(paste["is_favorite"])

        # Expiration
        if paste["expires_at"]:
            self.expiration_label.config(text=get_expiration_text(paste["expires_at"]))
        else:
            self.expiration_label.config(text="")
            self.expiration_var.set("Jamais")

        # Statut
        self.status_label.config(text=f"Modifié: {format_relative_date(paste['updated_at'])}")

    def new_paste(self):
        """Prépare l'éditeur pour un nouveau paste."""
        self.clear_editor()
        self.title_entry.focus_set()

    def clear_editor(self):
        """Vide l'éditeur et réinitialise l'état."""
        self.current_paste_id = None
        self.is_editing = False

        self.title_var.set("")
        self.category_var.set("Général")
        self.expiration_var.set("Jamais")
        self.content_text.delete("1.0", tk.END)

        self._update_favorite_button(False)
        self.expiration_label.config(text="")
        self.status_label.config(text="Nouveau paste")

    def save_paste(self):
        """Sauvegarde le paste actuel (création ou mise à jour)."""
        title = self.title_var.get().strip()
        content = self.content_text.get("1.0", tk.END).strip()
        category = self.category_var.get()
        expiration_text = self.expiration_var.get()
        expires_in_days = EXPIRATION_OPTIONS.get(expiration_text, 0)

        # Validation
        if not title:
            messagebox.showwarning("Attention", MESSAGES["no_title"])
            return
        if not content:
            messagebox.showwarning("Attention", MESSAGES["no_content"])
            return

        if self.is_editing and self.current_paste_id:
            # Mise à jour
            update_paste(
                self.current_paste_id,
                title=title,
                content=content,
                category=category,
                expires_in_days=expires_in_days
            )
            self.status_label.config(text=MESSAGES["paste_updated"], fg=COLORS["success"])
        else:
            # Création
            paste_id = create_paste(
                title=title,
                content=content,
                category=category,
                expires_in_days=expires_in_days
            )
            self.current_paste_id = paste_id
            self.is_editing = True
            self.status_label.config(text=MESSAGES["paste_created"], fg=COLORS["success"])

        # Rafraîchir la liste
        self.refresh_paste_list()

        # Réinitialiser la couleur du statut après 2 secondes
        self.root.after(2000, lambda: self.status_label.config(fg=COLORS["text_dim"]))

    def delete_paste(self):
        """Supprime le paste actuel après confirmation."""
        if not self.current_paste_id:
            return

        if messagebox.askyesno("Confirmer", MESSAGES["confirm_delete"]):
            delete_paste(self.current_paste_id)
            self.clear_editor()
            self.refresh_paste_list()
            self.status_label.config(text=MESSAGES["paste_deleted"])

    def toggle_favorite(self):
        """Bascule le statut favori du paste actuel."""
        if not self.current_paste_id:
            return

        new_status = toggle_favorite(self.current_paste_id)
        self._update_favorite_button(new_status)
        self.refresh_paste_list()

    def copy_paste(self):
        """Copie le contenu du paste dans le presse-papier."""
        content = self.content_text.get("1.0", tk.END).strip()
        if content:
            copy_to_clipboard(content)
            self.status_label.config(text=MESSAGES["paste_copied"], fg=COLORS["success"])
            self.root.after(2000, lambda: self.status_label.config(fg=COLORS["text_dim"]))

    def _update_favorite_button(self, is_favorite: bool):
        """Met à jour l'apparence du bouton favori."""
        if is_favorite:
            self.btn_favorite.config(fg=COLORS["favorite"])
        else:
            self.btn_favorite.config(fg=COLORS["text_dim"])

    # =========================================================================
    # MÉTHODES D'ÉVÉNEMENTS
    # =========================================================================

    def _on_search_focus_in(self, event):
        """Efface le placeholder quand on focus la recherche."""
        if self.search_var.get() == "Rechercher...":
            self.search_entry.delete(0, tk.END)
            self.search_entry.config(fg=COLORS["text"])

    def _on_search_focus_out(self, event):
        """Remet le placeholder si la recherche est vide."""
        if not self.search_var.get():
            self.search_entry.insert(0, "Rechercher...")
            self.search_entry.config(fg=COLORS["text_dim"])

    def on_search(self):
        """Appelé quand le texte de recherche change."""
        self.refresh_paste_list()

    def on_category_change(self, event):
        """Appelé quand la catégorie du paste change."""
        if not self.is_editing:
            return

        category = self.category_var.get()
        language = SYNTAX_LANGUAGES.get(category, "text")
        content = self.content_text.get("1.0", tk.END)
        apply_syntax_highlighting(self.content_text, content, language)

    def _on_content_change(self, event=None):
        """Appelé quand le contenu du texte change."""
        # Appliquer la coloration syntaxique avec un délai
        category = self.category_var.get()
        language = SYNTAX_LANGUAGES.get(category, "text")

        # On utilise after_idle pour ne pas bloquer la frappe
        def do_highlight():
            content = self.content_text.get("1.0", tk.END)
            apply_syntax_highlighting(self.content_text, content, language)

        # Annuler le timer précédent s'il existe
        if hasattr(self, "_highlight_timer"):
            self.root.after_cancel(self._highlight_timer)

        # Programmer la coloration après 500ms d'inactivité
        self._highlight_timer = self.root.after(500, do_highlight)

    def toggle_startup_setting(self):
        """Active/désactive le démarrage automatique."""
        new_status = toggle_startup()
        self.startup_var.set(new_status)

        if new_status:
            self.status_label.config(text="Démarrage auto activé")
        else:
            self.status_label.config(text="Démarrage auto désactivé")


def run_app():
    """Point d'entrée pour lancer l'application."""
    root = tk.Tk()

    # Style ttk pour les combobox
    style = ttk.Style()
    style.theme_use("clam")
    style.configure(
        "TCombobox",
        background=COLORS["bg_light"],
        fieldbackground=COLORS["bg_light"],
        foreground=COLORS["text"]
    )

    app = PastebinApp(root)
    root.mainloop()


if __name__ == "__main__":
    run_app()
