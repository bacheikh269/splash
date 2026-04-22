"""
Splash - Configuration centralisée
Modifiez ce fichier pour adapter le projet à votre réservoir et vos paramètres.
"""
import os
from dotenv import load_dotenv

load_dotenv()  # charge les variables depuis un fichier .env (pour le mot de passe)

# ─── CAPTEUR & RÉSERVOIR ──────────────────────────────────────────────────
# Port Grove du capteur ultrason sur le GrovePi HAT (ex: D4 = 4)
ULTRASONIC_PIN = 4

# Dimensions du réservoir (en cm)
# HAUTEUR_RESERVOIR = distance entre le capteur (en haut) et le fond du réservoir
HAUTEUR_RESERVOIR_CM = 20.0

# Distance minimale fiable du capteur (sous cette valeur, lecture peu précise)
DISTANCE_MIN_CAPTEUR_CM = 3.0

# ─── LED BAR ──────────────────────────────────────────────────────────────
# Broches Grove de la LED Bar (connectée en D5 par défaut : data=5, clock=6)
LED_BAR_DATA_PIN = 5
LED_BAR_CLOCK_PIN = 6
LED_BAR_ORIENTATION = 0  # 0 = rouge en bas, 1 = vert en bas

# ─── SEUILS D'ALERTE ──────────────────────────────────────────────────────
# Niveau en % sous lequel une alerte est déclenchée
SEUIL_ALERTE_POURCENT = 20

# Niveau en % sous lequel le niveau est considéré critique
SEUIL_CRITIQUE_POURCENT = 10

# Délai minimum entre deux alertes email (en minutes) pour éviter le spam
DELAI_ENTRE_ALERTES_MIN = 60

# ─── MESURE ───────────────────────────────────────────────────────────────
# Intervalle entre chaque mesure (en secondes)
INTERVALLE_MESURE_SEC = 5

# Nombre de mesures à moyenner pour lisser les valeurs
NB_MESURES_MOYENNE = 5

# ─── EMAIL (SMTP GMAIL) ───────────────────────────────────────────────────
# Adresse expéditrice (compte Gmail)
EMAIL_EXPEDITEUR = os.getenv("SPLASH_EMAIL_FROM", "votre.compte@gmail.com")

# Mot de passe d'application Gmail (PAS votre mot de passe habituel)
# Créez-en un ici : https://myaccount.google.com/apppasswords
EMAIL_MOT_DE_PASSE = os.getenv("SPLASH_EMAIL_PASSWORD", "")

# Destinataires (liste de mails séparés par virgule)
EMAIL_DESTINATAIRES = os.getenv(
    "SPLASH_EMAIL_TO", "destinataire@example.com"
).split(",")

# Serveur SMTP
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587

# ─── DASHBOARD WEB ────────────────────────────────────────────────────────
FLASK_HOST = "0.0.0.0"   # 0.0.0.0 pour être accessible depuis le réseau local
FLASK_PORT = 5000
FLASK_DEBUG = False

# ─── BASE DE DONNÉES ──────────────────────────────────────────────────────
DATABASE_PATH = "splash.db"

# Nombre de jours d'historique à conserver
HISTORIQUE_JOURS = 30
