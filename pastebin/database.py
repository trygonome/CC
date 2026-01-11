"""
database.py - Gestion de la base de données SQLite

Ce module gère toutes les opérations CRUD (Create, Read, Update, Delete)
sur les pastes stockés dans une base de données SQLite locale.
"""

import sqlite3
from datetime import datetime, timedelta
from typing import Optional
from config import DATABASE_PATH


def get_connection():
    """
    Crée et retourne une connexion à la base de données SQLite.

    Returns:
        sqlite3.Connection: Connexion à la base de données
    """
    conn = sqlite3.connect(DATABASE_PATH)
    # Permet d'accéder aux colonnes par nom (comme un dictionnaire)
    conn.row_factory = sqlite3.Row
    return conn


def init_database():
    """
    Initialise la base de données en créant la table 'pastes' si elle n'existe pas.

    Structure de la table:
    - id: Identifiant unique auto-incrémenté
    - title: Titre du paste
    - content: Contenu texte du paste
    - category: Catégorie pour organiser (Python, Notes, etc.)
    - is_favorite: Boolean pour marquer comme favori
    - expires_at: Date d'expiration (NULL = jamais)
    - created_at: Date de création
    - updated_at: Date de dernière modification
    """
    conn = get_connection()
    cursor = conn.cursor()

    # Création de la table pastes
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS pastes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            category TEXT DEFAULT 'Général',
            is_favorite INTEGER DEFAULT 0,
            expires_at TEXT,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )
    """)

    # Index pour accélérer les recherches
    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_pastes_category ON pastes(category)
    """)
    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_pastes_favorite ON pastes(is_favorite)
    """)

    conn.commit()
    conn.close()


def create_paste(
    title: str,
    content: str,
    category: str = "Général",
    is_favorite: bool = False,
    expires_in_days: int = 0
) -> int:
    """
    Crée un nouveau paste dans la base de données.

    Args:
        title: Titre du paste
        content: Contenu du paste
        category: Catégorie du paste
        is_favorite: True si favori
        expires_in_days: Nombre de jours avant expiration (0 = jamais)

    Returns:
        int: L'ID du paste créé
    """
    conn = get_connection()
    cursor = conn.cursor()

    now = datetime.now().isoformat()

    # Calcul de la date d'expiration si spécifiée
    expires_at = None
    if expires_in_days > 0:
        expires_at = (datetime.now() + timedelta(days=expires_in_days)).isoformat()

    cursor.execute("""
        INSERT INTO pastes (title, content, category, is_favorite, expires_at, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (title, content, category, int(is_favorite), expires_at, now, now))

    paste_id = cursor.lastrowid
    conn.commit()
    conn.close()

    return paste_id


def get_paste(paste_id: int) -> Optional[dict]:
    """
    Récupère un paste par son ID.

    Args:
        paste_id: L'ID du paste à récupérer

    Returns:
        dict ou None: Les données du paste ou None si non trouvé
    """
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM pastes WHERE id = ?", (paste_id,))
    row = cursor.fetchone()

    conn.close()

    if row:
        return dict(row)
    return None


def get_all_pastes(
    category: Optional[str] = None,
    favorites_only: bool = False,
    search_query: Optional[str] = None
) -> list:
    """
    Récupère tous les pastes avec filtres optionnels.
    Supprime automatiquement les pastes expirés.

    Args:
        category: Filtrer par catégorie (None = toutes)
        favorites_only: True pour n'afficher que les favoris
        search_query: Recherche dans titre et contenu

    Returns:
        list: Liste de dictionnaires représentant les pastes
    """
    # D'abord, supprimer les pastes expirés
    cleanup_expired_pastes()

    conn = get_connection()
    cursor = conn.cursor()

    # Construction de la requête avec filtres
    query = "SELECT * FROM pastes WHERE 1=1"
    params = []

    if category and category != "Toutes":
        query += " AND category = ?"
        params.append(category)

    if favorites_only:
        query += " AND is_favorite = 1"

    if search_query:
        query += " AND (title LIKE ? OR content LIKE ?)"
        search_pattern = f"%{search_query}%"
        params.extend([search_pattern, search_pattern])

    # Tri: favoris d'abord, puis par date de modification décroissante
    query += " ORDER BY is_favorite DESC, updated_at DESC"

    cursor.execute(query, params)
    rows = cursor.fetchall()

    conn.close()

    return [dict(row) for row in rows]


def update_paste(
    paste_id: int,
    title: Optional[str] = None,
    content: Optional[str] = None,
    category: Optional[str] = None,
    is_favorite: Optional[bool] = None,
    expires_in_days: Optional[int] = None
) -> bool:
    """
    Met à jour un paste existant.

    Args:
        paste_id: L'ID du paste à modifier
        title, content, category, is_favorite, expires_in_days: Champs à modifier

    Returns:
        bool: True si la mise à jour a réussi
    """
    conn = get_connection()
    cursor = conn.cursor()

    # Récupérer le paste actuel
    cursor.execute("SELECT * FROM pastes WHERE id = ?", (paste_id,))
    current = cursor.fetchone()

    if not current:
        conn.close()
        return False

    # Utiliser les valeurs actuelles si non spécifiées
    new_title = title if title is not None else current["title"]
    new_content = content if content is not None else current["content"]
    new_category = category if category is not None else current["category"]
    new_favorite = int(is_favorite) if is_favorite is not None else current["is_favorite"]

    # Gestion de l'expiration
    new_expires = current["expires_at"]
    if expires_in_days is not None:
        if expires_in_days == 0:
            new_expires = None
        else:
            new_expires = (datetime.now() + timedelta(days=expires_in_days)).isoformat()

    now = datetime.now().isoformat()

    cursor.execute("""
        UPDATE pastes
        SET title = ?, content = ?, category = ?, is_favorite = ?, expires_at = ?, updated_at = ?
        WHERE id = ?
    """, (new_title, new_content, new_category, new_favorite, new_expires, now, paste_id))

    conn.commit()
    conn.close()

    return True


def delete_paste(paste_id: int) -> bool:
    """
    Supprime un paste par son ID.

    Args:
        paste_id: L'ID du paste à supprimer

    Returns:
        bool: True si la suppression a réussi
    """
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM pastes WHERE id = ?", (paste_id,))
    deleted = cursor.rowcount > 0

    conn.commit()
    conn.close()

    return deleted


def toggle_favorite(paste_id: int) -> bool:
    """
    Inverse le statut favori d'un paste.

    Args:
        paste_id: L'ID du paste

    Returns:
        bool: Le nouveau statut favori
    """
    conn = get_connection()
    cursor = conn.cursor()

    # Récupérer le statut actuel
    cursor.execute("SELECT is_favorite FROM pastes WHERE id = ?", (paste_id,))
    row = cursor.fetchone()

    if not row:
        conn.close()
        return False

    # Inverser le statut
    new_status = 0 if row["is_favorite"] else 1
    now = datetime.now().isoformat()

    cursor.execute("""
        UPDATE pastes SET is_favorite = ?, updated_at = ? WHERE id = ?
    """, (new_status, now, paste_id))

    conn.commit()
    conn.close()

    return bool(new_status)


def cleanup_expired_pastes():
    """
    Supprime tous les pastes dont la date d'expiration est passée.
    Cette fonction est appelée automatiquement lors de get_all_pastes().
    """
    conn = get_connection()
    cursor = conn.cursor()

    now = datetime.now().isoformat()

    cursor.execute("""
        DELETE FROM pastes
        WHERE expires_at IS NOT NULL AND expires_at < ?
    """, (now,))

    conn.commit()
    conn.close()


def get_categories_with_count() -> list:
    """
    Récupère toutes les catégories utilisées avec le nombre de pastes.

    Returns:
        list: Liste de tuples (catégorie, nombre)
    """
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT category, COUNT(*) as count
        FROM pastes
        GROUP BY category
        ORDER BY count DESC
    """)

    rows = cursor.fetchall()
    conn.close()

    return [(row["category"], row["count"]) for row in rows]
