# 🌱 Splash

**Système IoT de surveillance du niveau d'eau pour l'arrosage des plantes**

Splash mesure en continu le niveau d'un réservoir d'arrosage à l'aide d'un capteur ultrason,
affiche le niveau sur une LED Bar, propose un dashboard web en temps réel et envoie
une alerte email quand le réservoir doit être rempli.

---

## 🧰 Matériel requis

- Raspberry Pi 3 Model B (ou supérieur) avec Raspberry Pi OS
- **GrovePi+ HAT** (pour brancher les modules Grove)
- Capteur **Grove Ultrasonic Ranger V2.0**
- **Grove LED Bar V2.1**
- Carte microSD (16 Go minimum)
- Alimentation 5V 2.5A
- Un réservoir d'eau (bouteille, seau, bac…)

## 🔌 Câblage

Branchez les modules sur le GrovePi+ HAT :

| Module | Port Grove | Pin (config.py) |
|---|---|---|
| Grove Ultrasonic Ranger | **D4** | `ULTRASONIC_PIN = 4` |
| Grove LED Bar | **D5** | `LED_BAR_DATA_PIN = 5` |

Placez le capteur ultrason **au-dessus du réservoir**, face vers le bas, bien fixé.
Il doit y avoir au moins **3 cm** entre le capteur et la surface de l'eau quand le réservoir est plein.

```
           ╔════════════════════╗
           ║  [CAPTEUR ULTRASON]║  ← collé au couvercle, pointé vers le bas
           ║          |         ║
           ║          |         ║
           ║    (distance)      ║
           ║          ↓         ║
           ║     ~~~~~~~~~~~    ║  ← surface de l'eau
           ║     ~  EAU  ~~~    ║
           ║     ~~~~~~~~~~~    ║
           ║                    ║
           ╚════════════════════╝
                 RÉSERVOIR
```

## 🚀 Installation

### 1. Cloner et entrer dans le dossier

```bash
git clone <votre-repo> splash
cd splash
```

### 2. Installer GrovePi (script officiel Seeed)

```bash
sudo curl -kL dexterindustries.com/update_grovepi | bash
sudo reboot
```

### 3. Installer les dépendances Python

```bash
cd splash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 4. Configurer l'email (Gmail)

1. Activez la **validation en deux étapes** sur votre compte Gmail
2. Créez un **mot de passe d'application** : https://myaccount.google.com/apppasswords
3. Copiez `.env.example` vers `.env` :
   ```bash
   cp .env.example .env
   ```
4. Éditez `.env` avec vos valeurs :
   ```
   SPLASH_EMAIL_FROM=votre.compte@gmail.com
   SPLASH_EMAIL_PASSWORD=le-mot-de-passe-d-application-16-car
   SPLASH_EMAIL_TO=destinataire@example.com
   ```

### 5. Adapter la config au réservoir

Éditez `config.py` et modifiez `HAUTEUR_RESERVOIR_CM` en fonction de votre contenant.
Ajustez les seuils d'alerte si besoin.

## ▶️  Lancement

Ouvrez **deux terminaux** sur le Raspberry Pi :

**Terminal 1 — monitoring (mesure + LED + alertes email)**
```bash
source venv/bin/activate
python3 main.py
```

**Terminal 2 — dashboard web**
```bash
source venv/bin/activate
python3 dashboard.py
```

Puis ouvrez le dashboard depuis n'importe quel appareil du même réseau :

```
http://<IP_DU_RASPBERRY>:5000
```

(Pour trouver l'IP du Pi : `hostname -I` dans un terminal)

## 📁 Structure du projet

```
splash/
├── main.py              ← boucle principale : mesure + LED + alertes
├── dashboard.py         ← serveur Flask du dashboard
├── capteur.py           ← lecture ultrason + pilotage LED Bar
├── database.py          ← gestion SQLite (historique)
├── email_alert.py       ← envoi d'emails SMTP
├── config.py            ← configuration (seuils, broches…)
├── .env                 ← secrets (email), ne pas committer
├── .env.example         ← modèle
├── requirements.txt     ← dépendances Python
├── templates/
│   └── index.html       ← dashboard web
└── splash.db            ← base SQLite (créée automatiquement)
```

## 🎛️ Paramètres principaux (`config.py`)

| Variable | Défaut | Description |
|---|---|---|
| `HAUTEUR_RESERVOIR_CM` | 20.0 | Hauteur totale du réservoir en cm |
| `SEUIL_ALERTE_POURCENT` | 20 | Niveau sous lequel un mail d'alerte est envoyé |
| `SEUIL_CRITIQUE_POURCENT` | 10 | Niveau jugé critique |
| `DELAI_ENTRE_ALERTES_MIN` | 60 | Minutes entre deux emails (anti-spam) |
| `INTERVALLE_MESURE_SEC` | 5 | Fréquence des mesures |

## 🧪 Mode simulation (sans matériel)

Le code détecte automatiquement l'absence de GrovePi et bascule en mode simulation
(valeurs aléatoires), utile pour développer le dashboard sur un PC classique avant
de déployer sur le Pi.

## 🚀 Améliorations possibles (pistes pour aller plus loin)

- Ajouter un buzzer Grove pour une alerte sonore locale
- Démarrage automatique au boot avec `systemd`
- Authentification sur le dashboard
- Mode multi-plantes avec plusieurs capteurs
- Pilotage d'une pompe pour arroser automatiquement
- Notifications push mobile (via Pushover ou Telegram)
- Graphique de consommation d'eau hebdomadaire

## 👥 Équipe

Projet réalisé par [Noms des 5 membres]
