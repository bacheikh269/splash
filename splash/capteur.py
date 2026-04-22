"""
Splash - Interaction matérielle : capteur ultrason + LED Bar
Utilise la bibliothèque GrovePi.
"""
import time
import config

try:
    import grovepi
    from grove_rgb_lcd import *  # noqa: F401,F403  (optionnel si LCD ajouté plus tard)
    HARDWARE_OK = True
except ImportError:
    HARDWARE_OK = False
    print("[WARN] GrovePi non disponible - mode simulation activé")


# ─── CAPTEUR ULTRASON ────────────────────────────────────────────────────

def lire_distance_brute():
    """Lit la distance brute du capteur ultrason en cm."""
    if not HARDWARE_OK:
        # Mode simulation : retourne une valeur aléatoire autour de 10 cm
        import random
        return random.uniform(5, 18)
    try:
        return grovepi.ultrasonicRead(config.ULTRASONIC_PIN)
    except Exception as e:
        print(f"[ERREUR] Lecture capteur : {e}")
        return None


def lire_distance_moyenne():
    """
    Lit plusieurs fois le capteur et renvoie la moyenne (lisse les lectures erratiques).
    Ignore les valeurs aberrantes (0 ou très grandes).
    """
    mesures = []
    for _ in range(config.NB_MESURES_MOYENNE):
        d = lire_distance_brute()
        if d is not None and config.DISTANCE_MIN_CAPTEUR_CM <= d <= 400:
            mesures.append(d)
        time.sleep(0.1)

    if not mesures:
        return None
    return sum(mesures) / len(mesures)


def calculer_niveau(distance_cm):
    """
    Convertit la distance mesurée en niveau d'eau.
    Le capteur est en haut du réservoir, donc plus la distance est grande, plus le niveau est bas.
    Retourne (niveau_cm, niveau_pourcent).
    """
    if distance_cm is None:
        return 0.0, 0.0

    niveau_cm = max(0.0, config.HAUTEUR_RESERVOIR_CM - distance_cm)
    niveau_pourcent = (niveau_cm / config.HAUTEUR_RESERVOIR_CM) * 100
    niveau_pourcent = max(0.0, min(100.0, niveau_pourcent))
    return round(niveau_cm, 1), round(niveau_pourcent, 1)


def determiner_etat(niveau_pourcent):
    """Retourne l'état textuel selon le niveau : OK / ALERTE / CRITIQUE."""
    if niveau_pourcent <= config.SEUIL_CRITIQUE_POURCENT:
        return "CRITIQUE"
    if niveau_pourcent <= config.SEUIL_ALERTE_POURCENT:
        return "ALERTE"
    return "OK"


# ─── LED BAR ──────────────────────────────────────────────────────────────

_led_bar_initialisee = False


def init_led_bar():
    """Initialise la LED Bar (à appeler une fois au démarrage)."""
    global _led_bar_initialisee
    if not HARDWARE_OK:
        return
    try:
        grovepi.ledBar_init(config.LED_BAR_DATA_PIN, config.LED_BAR_ORIENTATION)
        _led_bar_initialisee = True
    except Exception as e:
        print(f"[ERREUR] Init LED Bar : {e}")


def afficher_niveau_led(niveau_pourcent):
    """
    Allume un nombre de LEDs proportionnel au niveau.
    10 LEDs -> chaque LED = 10%
    """
    if not HARDWARE_OK:
        # Mode simulation : affiche en console
        nb = int(round(niveau_pourcent / 10))
        print(f"[SIM LED] {'█' * nb}{'░' * (10 - nb)}  {niveau_pourcent}%")
        return

    if not _led_bar_initialisee:
        init_led_bar()

    try:
        nb_leds = int(round(niveau_pourcent / 10))
        nb_leds = max(0, min(10, nb_leds))
        # setLevel(pin, niveau 0-10)
        grovepi.ledBar_setLevel(config.LED_BAR_DATA_PIN, nb_leds)
    except Exception as e:
        print(f"[ERREUR] Affichage LED Bar : {e}")


def eteindre_led():
    """Éteint toutes les LEDs (utile à l'arrêt du programme)."""
    if not HARDWARE_OK:
        return
    try:
        grovepi.ledBar_setLevel(config.LED_BAR_DATA_PIN, 0)
    except Exception:
        pass


# ─── MESURE COMPLÈTE ──────────────────────────────────────────────────────

def mesurer():
    """
    Effectue une mesure complète : lecture + calcul + état.
    Retourne un dict avec toutes les infos.
    """
    distance = lire_distance_moyenne()
    niveau_cm, niveau_pourcent = calculer_niveau(distance)
    etat = determiner_etat(niveau_pourcent)
    return {
        "distance_cm": round(distance, 1) if distance else 0,
        "niveau_cm": niveau_cm,
        "niveau_pourcent": niveau_pourcent,
        "etat": etat,
    }
