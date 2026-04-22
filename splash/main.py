"""
Splash - Programme principal de monitoring
Boucle infinie qui mesure, affiche sur la LED Bar, enregistre en base
et déclenche les alertes email si nécessaire.

Usage: python3 main.py
"""
import time
import signal
import sys
from datetime import datetime

import config
import capteur
import database
import email_alert


def log(message):
    """Affiche un message avec horodatage."""
    ts = datetime.now().strftime("%H:%M:%S")
    print(f"[{ts}] {message}")


def handle_exit(signum, frame):
    """Nettoyage à l'arrêt (Ctrl+C)."""
    log("Arrêt demandé - extinction de la LED Bar...")
    capteur.eteindre_led()
    sys.exit(0)


def main():
    print("=" * 60)
    print("  🌱  SPLASH - Monitoring du réservoir d'arrosage")
    print("=" * 60)
    print(f"  Hauteur réservoir : {config.HAUTEUR_RESERVOIR_CM} cm")
    print(f"  Seuil alerte      : {config.SEUIL_ALERTE_POURCENT}%")
    print(f"  Seuil critique    : {config.SEUIL_CRITIQUE_POURCENT}%")
    print(f"  Intervalle mesure : {config.INTERVALLE_MESURE_SEC}s")
    print(f"  Email             : {config.EMAIL_EXPEDITEUR} → {len(config.EMAIL_DESTINATAIRES)} dest.")
    print("=" * 60)

    # Init
    signal.signal(signal.SIGINT, handle_exit)
    signal.signal(signal.SIGTERM, handle_exit)
    database.init_db()
    capteur.init_led_bar()
    log("✓ Initialisation OK - démarrage de la boucle de mesure")
    print()

    compteur_nettoyage = 0

    while True:
        try:
            # 1. Mesure
            mesure = capteur.mesurer()
            if mesure["distance_cm"] == 0:
                log("⚠️  Erreur de lecture du capteur, nouvelle tentative...")
                time.sleep(config.INTERVALLE_MESURE_SEC)
                continue

            # 2. Affichage LED
            capteur.afficher_niveau_led(mesure["niveau_pourcent"])

            # 3. Log console
            icone = {"OK": "✓", "ALERTE": "⚠️ ", "CRITIQUE": "🚨"}[mesure["etat"]]
            log(
                f"{icone} {mesure['etat']:<9} | "
                f"Niveau: {mesure['niveau_pourcent']:>5.1f}% "
                f"({mesure['niveau_cm']} cm) | "
                f"Distance: {mesure['distance_cm']} cm"
            )

            # 4. Enregistrement en base
            database.enregistrer_mesure(
                mesure["distance_cm"],
                mesure["niveau_cm"],
                mesure["niveau_pourcent"],
                mesure["etat"],
            )

            # 5. Alerte email si nécessaire
            if mesure["etat"] in ("ALERTE", "CRITIQUE"):
                email_alert.envoyer_alerte(mesure["niveau_pourcent"], mesure["etat"])

            # 6. Nettoyage périodique de l'historique (toutes les ~1000 mesures)
            compteur_nettoyage += 1
            if compteur_nettoyage >= 1000:
                database.nettoyer_historique()
                compteur_nettoyage = 0

        except Exception as e:
            log(f"✗ Erreur inattendue : {e}")

        time.sleep(config.INTERVALLE_MESURE_SEC)


if __name__ == "__main__":
    main()
