# VyrnCord 🔍

**Analyseur et auditeur de serveurs Discord — 100% local, open source**

VyrnCord génère un rapport complet de votre serveur Discord : structure, sécurité,
permissions à risque, salons inactifs et recommandations d'amélioration.
Aucune donnée ne quitte votre machine.

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)
![Open Source](https://img.shields.io/badge/Open%20Source-Yes-success)
![GitHub stars](https://img.shields.io/github/stars/TON_PSEUDO/VyrnCord?style=social)
[![Discord](https://img.shields.io/badge/Discord-Rejoindre%20le%20serveur-5865F2?logo=discord&logoColor=white)](https://discord.gg/4taZ2Hpt6h)

---

## Prérequis

- Windows 10 / 11
- Python 3.10 ou supérieur → [télécharger ici](https://www.python.org/downloads/)
  - ⚠️ Lors de l'installation, cochez **"Add Python to PATH"**

---

## Installation rapide

1. Téléchargez ou clonez ce dépôt
2. Double-cliquez sur **`install.bat`**
3. Une fois terminé, double-cliquez sur **`start.bat`** pour lancer VyrnCord

C'est tout. Le programme vous demandera votre token et l'ID de votre serveur au lancement.

---

## Étape 1 — Créer votre bot Discord

> Le bot sert uniquement à lire les données de votre serveur.
> Il n'envoie aucun message et ne modifie rien.

### 1.1 Créer l'application

1. Rendez-vous sur [discord.com/developers/applications](https://discord.com/developers/applications)
2. Connectez-vous avec votre compte Discord
3. Cliquez sur **"New Application"** en haut à droite
4. Donnez-lui un nom (ex: `VyrnCord`) puis cliquez **"Create"**

### 1.2 Créer le bot

1. Dans le menu gauche, cliquez sur **"Bot"**
2. Cliquez sur **"Add Bot"** puis confirmez avec **"Yes, do it!"**
3. Vous pouvez changer le nom d'utilisateur et la photo de profil du bot ici
4. Sous la section **"Token"**, cliquez sur **"Reset Token"** puis confirmez
5. Copiez le token qui apparaît — **gardez-le secret, ne le partagez jamais**

> ⚠️ Si vous fermez la page sans copier le token, il faudra en générer un nouveau.

### 1.3 Activer les permissions nécessaires

Toujours dans la page **"Bot"**, descendez jusqu'à **"Privileged Gateway Intents"** et activez :

- ✅ **Server Members Intent** — pour lire la liste des membres et leurs rôles
- ✅ **Message Content Intent** — pour détecter l'activité des salons

Cliquez sur **"Save Changes"**.

### 1.4 Inviter le bot sur votre serveur

1. Dans le menu gauche, cliquez sur **"OAuth2"** puis **"URL Generator"**
2. Dans **"Scopes"**, cochez : `bot`
3. Dans **"Bot Permissions"**, cochez :
   - ✅ Read Messages / View Channels
   - ✅ Read Message History
4. Copiez l'URL générée en bas de page
5. Ouvrez cette URL dans votre navigateur
6. Sélectionnez votre serveur dans le menu déroulant et cliquez **"Authoriser"**

Votre bot apparaît maintenant dans la liste des membres de votre serveur.

---

## Étape 2 — Trouver l'ID de votre serveur

1. Ouvrez Discord
2. Allez dans **Paramètres utilisateur** (icône engrenage en bas à gauche)
3. Cliquez sur **"Avancés"**
4. Activez le **"Mode développeur"**
5. Fermez les paramètres
6. Faites un **clic droit** sur l'icône de votre serveur dans la barre latérale gauche
7. Cliquez sur **"Copier l'identifiant du serveur"**

---

## Étape 3 — Lancer VyrnCord

Double-cliquez sur **`start.bat`**.

Le programme vous demande :

```
  🔑 Token : [collez votre token ici]

  🏠 ID du serveur : [collez l'ID ici]
```

Le rapport est ensuite généré automatiquement dans le dossier `rapports/`.

---

## Contenu du rapport

Le fichier `.txt` généré contient :

- **Résumé exécutif** — score de risque global et statistiques clés
- **Structure** — répartition des salons, catégories, rôles vides
- **Sécurité** — permissions dangereuses, rôles à risque, paramètres Discord
- **Activité** — salons inactifs, morts ou jamais utilisés
- **Recommandations** — actions concrètes pour améliorer votre serveur

---

## Utilisation avancée (ligne de commande)

```bash
# Passer les informations directement sans saisie interactive
python main.py --token VOTRE_TOKEN --guild VOTRE_GUILD_ID

# Choisir le dossier de sortie
python main.py --output ./mes-rapports
```

---

## Roadmap

- [x] V1 — Rapport texte (structure, sécurité, activité)
- [ ] V2 — Export HTML avec mise en forme visuelle
- [ ] V3 — Comparaison entre deux rapports dans le temps

---

## Licence

MIT — Libre d'utilisation et de modification.