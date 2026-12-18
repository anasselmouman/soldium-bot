# Soldium Bot — Boutique SMM sur Telegram

> Un bot Telegram en production qui vend des services de croissance sur les réseaux sociaux (Instagram, TikTok, Facebook, YouTube, X, Telegram), avec un portefeuille client, des paiements locaux et crypto, un programme de parrainage à paliers et l'exécution automatique des commandes via plusieurs API de fournisseurs SMM.

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![aiogram](https://img.shields.io/badge/aiogram-3.x-26A5E4?logo=telegram&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-WAL-003B57?logo=sqlite&logoColor=white)
![Tests](https://img.shields.io/badge/tests-390%2B-brightgreen?logo=pytest)
![Statut](https://img.shields.io/badge/statut-en%20production-success)

Fait partie de la plateforme **Soldium** :
[🤖 Bot](https://github.com/anasselmouman/soldium-bot) ·
[🛠 Tableau de bord](https://github.com/anasselmouman/soldium-dashboard) ·
[🌐 Site vitrine](https://github.com/anasselmouman/soldium-landing) ([en ligne](https://soldium-landing.vercel.app))

---

## Captures d'écran

| Accueil | Services | Paiements | Parrainage |
|:---:|:---:|:---:|:---:|
| <img src="docs/screenshots/home.jpg" width="200"/> | <img src="docs/screenshots/services.jpg" width="200"/> | <img src="docs/screenshots/payments.jpg" width="200"/> | <img src="docs/screenshots/referral.jpg" width="200"/> |

*L'interface est entièrement en arabe et cible le marché marocain (prix en MAD).*

## Fonctionnalités

**Pour les clients**
- 🛒 **Catalogue à profondeur illimitée** — les clients parcourent des rubriques et sous-rubriques de n'importe quelle profondeur, exactement comme l'administrateur les a organisées dans le [tableau de bord](https://github.com/anasselmouman/soldium-dashboard#-le-moteur-de-catalogue), avec prix, quantités min/max et avertissements « à lire avant d'acheter ».
- 💳 **Portefeuille et dépôts** — recharge via les banques marocaines (CIH, Attijariwafa, Al Barid, Crédit Agricole, Banque Populaire), CashPlus / Wafacash, PayPal et USDT sur plusieurs réseaux (TRC20, BEP20, ERC20, SOL, opBNB), avec validation par l'administrateur.
- 📦 **Suivi des commandes** — statuts mis à jour en temps réel depuis les fournisseurs, remboursements partiels calculés automatiquement.
- 💰 **Programme de parrainage** — 4 paliers de partenaires avec des taux de commission croissants, passage de niveau automatique et retraits.
- 🧭 **Interface « vivante »** — un seul message qui se met à jour avec un fil d'Ariane, au lieu d'inonder la conversation ; les anciennes invites sont nettoyées automatiquement.

**Pour l'entreprise**
- 🔌 **Routage multi-fournisseurs** — chaque service est associé à un compte fournisseur ; le routeur résout les identifiants, envoie les commandes et interroge les statuts fournisseur par fournisseur (voir [`MULTI_PROVIDER_VERIFICATION.md`](MULTI_PROVIDER_VERIFICATION.md)).
- 💱 **Synchronisation des prix** — les prix des fournisseurs sont actualisés périodiquement et convertis avec une marge configurable.
- 🛡 **Sécurité financière** — calculs monétaires en `Decimal`, mises à jour de solde idempotentes, limites de dépôt et notification de l'administrateur pour chaque mouvement d'argent.
- 🗄 **Migrations sûres** — sauvegarde automatique de la base avant chaque changement de schéma, verrous de migration inter-processus et vérifications préalables.
- 🔒 **Instance unique** — empêche deux processus d'interroger Telegram avec le même jeton.

## Fonctionnement de la navigation dans le catalogue

La liste des services n'est pas codée en dur. Le bot affiche l'arborescence publiée depuis le [moteur de catalogue du tableau de bord](https://github.com/anasselmouman/soldium-dashboard#-le-moteur-de-catalogue), quelle que soit sa profondeur :

- **Menus dynamiques** — chaque rubrique devient un écran de boutons ; le client peut descendre ou remonter d'autant de niveaux qu'il le souhaite.
- **Fil d'Ariane** — chaque écran affiche le chemin complet (ex. *Accueil › Instagram › Abonnés › Abonnés arabes*), reconstruit en remontant l'arborescence.
- **Limites de Telegram respectées** — les boutons utilisent des identifiants courts afin que `callback_data` reste toujours sous la limite de 64 octets de Telegram, même pour les arborescences profondes (couvert par des tests).
- **Uniquement les services publiés** — les brouillons ne sont jamais affichés et l'emplacement provient du chemin publié ; l'administrateur peut donc modifier l'arborescence sans casser la boutique.
- **Validation des commandes** — limites de quantité, type de lien et calcul du prix proviennent du service publié, jamais du client.
- **Déploiement sécurisé** — un feature flag (`STOREFRONT_BACKEND`) bascule entre l'ancien et le nouveau catalogue, avec retour arrière immédiat.

## Architecture

```mermaid
flowchart LR
    U[Utilisateurs Telegram] <--> B[Soldium Bot<br/>aiogram 3]
    B <--> DB[(SQLite<br/>WAL)]
    D[Tableau de bord<br/>FastAPI] <--> DB
    B --> R[Routeur API SMM]
    R --> P1[Fournisseur A]
    R --> P2[Fournisseur B]
    B -. notifications .-> A[Administrateur]
```

Le bot et le [tableau de bord](https://github.com/anasselmouman/soldium-dashboard) partagent une même base SQLite : le tableau de bord gère le catalogue, le bot sert les clients.

```
soldium-bot/
├── main.py              # Point d'entrée, middlewares, tâches de fond
├── handlers/            # Parcours Telegram (commandes, paiements, parrainage…)
├── keyboards/           # Claviers inline par écran
├── services/            # Fournisseurs, synchro des commandes et des prix
├── utils/               # Calculs monétaires, interface, notifications
├── storefront/          # Adaptateur boutique basé sur le catalogue
├── database.py          # Schéma, migrations, requêtes
└── tests/               # 390+ tests pytest
```

## Stack technique

| Domaine | Outils |
|---|---|
| Langage | Python 3.12, `asyncio` |
| Framework bot | aiogram 3 (FSM, routers, middlewares) |
| HTTP | aiohttp |
| Données | SQLite (mode WAL), Pydantic |
| Tests | pytest |

## Démarrage

```bash
git clone https://github.com/anasselmouman/soldium-bot.git
cd soldium-bot
python -m venv .venv
.venv\Scripts\activate        # Windows  (Linux/macOS : source .venv/bin/activate)
pip install -r requirements.txt
cp .env.example .env          # puis renseigner BOT_TOKEN et ADMIN_ID
python main.py
```

Créez un bot avec [@BotFather](https://t.me/BotFather) pour obtenir un `BOT_TOKEN`. Les clés des fournisseurs SMM et les coordonnées de paiement se configurent via des variables d'environnement (voir [`.env.example`](.env.example)).

## Tests

```bash
pytest
```

La suite couvre le parcours de commande, les dépôts, le calcul des remboursements, les commissions de parrainage, le routage des fournisseurs, la sécurité des migrations et le cycle de vie des sauvegardes.

## Auteur

**Anass El Mouman** — [GitHub](https://github.com/anasselmouman)
