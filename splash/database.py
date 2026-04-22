"""
Splash - Gestion de la base de données SQLite
Stocke l'historique des mesures et des alertes envoyées.
"""
import sqlite3
from datetime import datetime, timedelta
from contextlib import contextmanager
import config


@contextmanager
def get_db():
    """Context manager pour obtenir une connexion à la base de données."""
    conn = sqlite3.connect(config.DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db():
    """Crée les tables si elles n'existent pas."""
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS mesures (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                distance_cm REAL NOT NULL,
                niveau_cm REAL NOT NULL,
                niveau_pourcent REAL NOT NULL,
                etat TEXT NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS alertes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                niveau_pourcent REAL NOT NULL,
                type TEXT NOT NULL,
                envoyee BOOLEAN DEFAULT 1
            )
        """)
        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_mesures_timestamp
            ON mesures(timestamp)
        """)


def enregistrer_mesure(distance_cm, niveau_cm, niveau_pourcent, etat):
    """Ajoute une mesure dans la base."""
    with get_db() as conn:
        conn.execute(
            """INSERT INTO mesures (distance_cm, niveau_cm, niveau_pourcent, etat)
               VALUES (?, ?, ?, ?)""",
            (distance_cm, niveau_cm, niveau_pourcent, etat)
        )


def enregistrer_alerte(niveau_pourcent, type_alerte):
    """Trace l'envoi d'une alerte."""
    with get_db() as conn:
        conn.execute(
            "INSERT INTO alertes (niveau_pourcent, type) VALUES (?, ?)",
            (niveau_pourcent, type_alerte)
        )


def derniere_alerte():
    """Retourne le timestamp de la dernière alerte envoyée, ou None."""
    with get_db() as conn:
        row = conn.execute(
            "SELECT timestamp FROM alertes ORDER BY timestamp DESC LIMIT 1"
        ).fetchone()
        if row:
            return datetime.fromisoformat(row["timestamp"])
    return None


def derniere_mesure():
    """Retourne la mesure la plus récente."""
    with get_db() as conn:
        row = conn.execute(
            "SELECT * FROM mesures ORDER BY timestamp DESC LIMIT 1"
        ).fetchone()
        return dict(row) if row else None


def historique(heures=24):
    """Retourne les mesures des N dernières heures."""
    since = datetime.now() - timedelta(hours=heures)
    with get_db() as conn:
        rows = conn.execute(
            """SELECT timestamp, niveau_pourcent, niveau_cm, etat
               FROM mesures WHERE timestamp >= ?
               ORDER BY timestamp ASC""",
            (since.isoformat(),)
        ).fetchall()
        return [dict(r) for r in rows]


def statistiques():
    """Retourne quelques stats globales pour le dashboard."""
    with get_db() as conn:
        stats = conn.execute("""
            SELECT
                COUNT(*) as nb_mesures,
                AVG(niveau_pourcent) as niveau_moyen,
                MIN(niveau_pourcent) as niveau_min,
                MAX(niveau_pourcent) as niveau_max
            FROM mesures
            WHERE timestamp >= datetime('now', '-24 hours')
        """).fetchone()
        nb_alertes = conn.execute(
            "SELECT COUNT(*) as n FROM alertes WHERE timestamp >= datetime('now', '-7 days')"
        ).fetchone()
        return {
            "nb_mesures_24h": stats["nb_mesures"] or 0,
            "niveau_moyen": round(stats["niveau_moyen"] or 0, 1),
            "niveau_min": round(stats["niveau_min"] or 0, 1),
            "niveau_max": round(stats["niveau_max"] or 0, 1),
            "nb_alertes_7j": nb_alertes["n"] or 0,
        }


def nettoyer_historique():
    """Supprime les mesures plus anciennes que HISTORIQUE_JOURS."""
    with get_db() as conn:
        conn.execute(
            "DELETE FROM mesures WHERE timestamp < datetime('now', ?)",
            (f"-{config.HISTORIQUE_JOURS} days",)
        )
