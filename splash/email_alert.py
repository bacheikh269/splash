"""
Splash - Envoi d'alertes email via SMTP Gmail
"""
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, timedelta

import config
import database


def _construire_message(niveau_pourcent, etat):
    """Prépare le contenu HTML + texte de l'email."""
    urgence = "🚨 CRITIQUE" if etat == "CRITIQUE" else "⚠️  ALERTE"
    horodatage = datetime.now().strftime("%d/%m/%Y à %H:%M")

    texte = f"""Bonjour,

{urgence} - Le niveau d'eau du réservoir Splash est {etat.lower()}.

→ Niveau actuel : {niveau_pourcent}%
→ Date : {horodatage}

Merci de remplir le réservoir d'arrosage pour que vos plantes restent bien hydratées.

— Splash 🌱
"""

    couleur = "#D64545" if etat == "CRITIQUE" else "#E8A339"
    html = f"""\
<html>
  <body style="font-family: Georgia, serif; background: #F5F1E8; padding: 30px; color: #2D3A2E;">
    <div style="max-width: 500px; margin: auto; background: #FFFEF9; padding: 35px; border-left: 4px solid {couleur}; border-radius: 2px;">
      <h1 style="margin: 0 0 10px 0; font-size: 28px; letter-spacing: -0.5px;">Splash</h1>
      <p style="margin: 0 0 25px 0; color: #7A8C7B; font-size: 13px; text-transform: uppercase; letter-spacing: 2px;">Alerte niveau d'eau</p>

      <h2 style="color: {couleur}; margin: 0 0 20px 0; font-size: 22px;">{urgence}</h2>

      <p style="font-size: 16px; line-height: 1.6;">Le niveau d'eau du réservoir est <strong>{etat.lower()}</strong>.</p>

      <div style="background: #F5F1E8; padding: 20px; margin: 25px 0; border-radius: 2px;">
        <p style="margin: 8px 0;"><strong>Niveau actuel :</strong> {niveau_pourcent}%</p>
        <p style="margin: 8px 0;"><strong>Date :</strong> {horodatage}</p>
      </div>

      <p style="font-size: 15px; line-height: 1.6;">Merci de remplir le réservoir d'arrosage pour que vos plantes restent bien hydratées.</p>

      <p style="margin-top: 30px; color: #7A8C7B; font-size: 13px;">— Splash 🌱</p>
    </div>
  </body>
</html>
"""
    return texte, html


def peut_envoyer_alerte():
    """Vérifie qu'on ne spam pas : une alerte tous les DELAI_ENTRE_ALERTES_MIN minutes max."""
    derniere = database.derniere_alerte()
    if derniere is None:
        return True
    delai = timedelta(minutes=config.DELAI_ENTRE_ALERTES_MIN)
    return datetime.now() - derniere > delai


def envoyer_alerte(niveau_pourcent, etat):
    """
    Envoie un email d'alerte à tous les destinataires.
    Respecte le délai anti-spam.
    Retourne True si l'email a été envoyé, False sinon.
    """
    if not peut_envoyer_alerte():
        print(f"[EMAIL] Alerte ignorée (délai anti-spam de {config.DELAI_ENTRE_ALERTES_MIN} min non écoulé)")
        return False

    if not config.EMAIL_MOT_DE_PASSE:
        print("[EMAIL] ⚠️  Aucun mot de passe configuré dans .env - email non envoyé")
        return False

    texte, html = _construire_message(niveau_pourcent, etat)

    msg = MIMEMultipart("alternative")
    msg["Subject"] = f"🌱 Splash - Niveau {etat.lower()} ({niveau_pourcent}%)"
    msg["From"] = config.EMAIL_EXPEDITEUR
    msg["To"] = ", ".join(config.EMAIL_DESTINATAIRES)

    msg.attach(MIMEText(texte, "plain", "utf-8"))
    msg.attach(MIMEText(html, "html", "utf-8"))

    try:
        with smtplib.SMTP(config.SMTP_SERVER, config.SMTP_PORT) as server:
            server.starttls()
            server.login(config.EMAIL_EXPEDITEUR, config.EMAIL_MOT_DE_PASSE)
            server.sendmail(
                config.EMAIL_EXPEDITEUR,
                config.EMAIL_DESTINATAIRES,
                msg.as_string()
            )
        database.enregistrer_alerte(niveau_pourcent, etat)
        print(f"[EMAIL] ✓ Alerte {etat} envoyée à {len(config.EMAIL_DESTINATAIRES)} destinataire(s)")
        return True
    except Exception as e:
        print(f"[EMAIL] ✗ Erreur d'envoi : {e}")
        return False
