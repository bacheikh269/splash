"""
Splash - Dashboard web Flask
Affiche le niveau en temps réel + historique + statistiques.

Usage: python3 dashboard.py
Accès: http://<IP_RASPBERRY>:5000
"""
from flask import Flask, render_template, jsonify, request
from datetime import datetime

import config
import database

app = Flask(__name__)


@app.route("/")
def index():
    """Page principale du dashboard."""
    return render_template(
        "index.html",
        seuil_alerte=config.SEUIL_ALERTE_POURCENT,
        seuil_critique=config.SEUIL_CRITIQUE_POURCENT,
        hauteur_reservoir=config.HAUTEUR_RESERVOIR_CM,
    )


@app.route("/api/niveau")
def api_niveau():
    """Retourne la dernière mesure en JSON (appelé par JS toutes les X secondes)."""
    mesure = database.derniere_mesure()
    if mesure is None:
        return jsonify({
            "niveau_pourcent": 0,
            "niveau_cm": 0,
            "distance_cm": 0,
            "etat": "INCONNU",
            "timestamp": None,
        })
    return jsonify({
        "niveau_pourcent": mesure["niveau_pourcent"],
        "niveau_cm": mesure["niveau_cm"],
        "distance_cm": mesure["distance_cm"],
        "etat": mesure["etat"],
        "timestamp": mesure["timestamp"],
    })


@app.route("/api/historique")
def api_historique():
    """Retourne l'historique des mesures pour le graphique."""
    heures = request.args.get("heures", 24, type=int)
    heures = max(1, min(heures, 24 * config.HISTORIQUE_JOURS))
    data = database.historique(heures=heures)
    return jsonify(data)


@app.route("/api/stats")
def api_stats():
    """Retourne les statistiques globales."""
    return jsonify(database.statistiques())


@app.route("/api/config")
def api_config():
    """Retourne la config publique (pour affichage dans le dashboard)."""
    return jsonify({
        "hauteur_reservoir_cm": config.HAUTEUR_RESERVOIR_CM,
        "seuil_alerte": config.SEUIL_ALERTE_POURCENT,
        "seuil_critique": config.SEUIL_CRITIQUE_POURCENT,
        "intervalle_mesure_sec": config.INTERVALLE_MESURE_SEC,
    })


if __name__ == "__main__":
    database.init_db()
    print(f"🌱 Splash Dashboard - http://{config.FLASK_HOST}:{config.FLASK_PORT}")
    app.run(
        host=config.FLASK_HOST,
        port=config.FLASK_PORT,
        debug=config.FLASK_DEBUG,
    )
