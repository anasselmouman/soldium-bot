# Soldium Bot — Telegram SMM Storefront

> A production Telegram bot that sells social-media growth services (Instagram, TikTok, Facebook, YouTube, X, Telegram) with a wallet system, local & crypto payments, a tiered referral program and automatic order fulfillment through multiple SMM provider APIs.

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![aiogram](https://img.shields.io/badge/aiogram-3.x-26A5E4?logo=telegram&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-WAL-003B57?logo=sqlite&logoColor=white)
![Tests](https://img.shields.io/badge/tests-390%2B-brightgreen?logo=pytest)
![Status](https://img.shields.io/badge/status-in%20production-success)

Part of the **Soldium** platform:
[🤖 Bot](https://github.com/anasselmouman/soldium-bot) ·
[🛠 Admin Dashboard](https://github.com/anasselmouman/soldium-dashboard) ·
[🌐 Landing Page](https://github.com/anasselmouman/soldium-landing) ([live](https://soldium-landing.vercel.app))

---

## Screenshots

| Home | Services | Payments | Referrals |
|:---:|:---:|:---:|:---:|
| <img src="docs/screenshots/home.jpg" width="200"/> | <img src="docs/screenshots/services.jpg" width="200"/> | <img src="docs/screenshots/payments.jpg" width="200"/> | <img src="docs/screenshots/referral.jpg" width="200"/> |

*The interface is fully in Arabic, targeting the Moroccan market (prices in MAD).*

## Features

**For customers**
- 🛒 **Catalog of unlimited depth** — customers browse headings and sub-headings of any depth, exactly as the admin arranged them in the [dashboard](https://github.com/anasselmouman/soldium-dashboard#-the-catalog-engine), with prices, min/max quantities and "read before buying" notices.
- 💳 **Wallet & deposits** — top up via Moroccan banks (CIH, Attijariwafa, Al Barid, Crédit Agricole, Banque Populaire), CashPlus / Wafacash, PayPal and USDT on several networks (TRC20, BEP20, ERC20, SOL, opBNB), with admin verification.
- 📦 **Order tracking** — live status updates pulled from providers, partial refunds computed automatically.
- 💰 **Referral program** — 4 partner tiers with increasing commission rates, automatic level upgrades and withdrawals.
- 🧭 **"Living" UI** — a single self-updating message with breadcrumbs instead of chat spam; stale prompts are cleaned up automatically.

**For the business**
- 🔌 **Multi-provider routing** — each service is mapped to a provider account; the router resolves credentials, submits orders and polls statuses per provider (see [`MULTI_PROVIDER_VERIFICATION.md`](MULTI_PROVIDER_VERIFICATION.md)).
- 💱 **Price synchronization** — supplier prices are refreshed periodically and converted with a configurable margin.
- 🛡 **Financial safety** — `Decimal`-based money math, idempotent balance updates, deposit limits, and admin notifications for every money movement.
- 🗄 **Safe migrations** — automatic DB backups before schema changes, cross-process migration locks and preflight checks.
- 🔒 **Single-instance guard** — prevents two pollers from running against the same bot token.

## How the catalog navigation works

The service list is not hard-coded. The bot renders the tree published from the [dashboard's Catalog engine](https://github.com/anasselmouman/soldium-dashboard#-the-catalog-engine), however deep it is:

- **Dynamic menus** — each heading becomes a button screen; customers can go deeper or back up any number of levels.
- **Breadcrumbs** — every screen shows the full path (e.g. *Home › Instagram › Followers › Arab followers*), rebuilt by walking up the tree.
- **Telegram limits respected** — buttons reference short entry IDs so `callback_data` always stays under Telegram's 64-byte limit, even for deep trees (covered by tests).
- **Published services only** — drafts are never shown, and placement comes from the published location path, so admins can edit the live tree without breaking the storefront.
- **Order validation** — quantity limits, link type and price quote come from the published service, not from the client.
- **Safe rollout** — a feature flag (`STOREFRONT_BACKEND`) switches between the old and the new catalog backend, allowing instant rollback.

## Architecture

```mermaid
flowchart LR
    U[Telegram users] <--> B[Soldium Bot<br/>aiogram 3]
    B <--> DB[(SQLite<br/>WAL)]
    D[Admin Dashboard<br/>FastAPI] <--> DB
    B --> R[SMM API router]
    R --> P1[Provider A]
    R --> P2[Provider B]
    B -. notifications .-> A[Admin]
```

The bot and the [admin dashboard](https://github.com/anasselmouman/soldium-dashboard) share one SQLite database; the dashboard owns the catalog, the bot serves customers.

```
soldium-bot/
├── main.py              # Entry point, middlewares, workers
├── handlers/            # Telegram flows (orders, payments, referrals…)
├── keyboards/           # Inline keyboards per screen
├── services/            # Providers, order & price sync
├── utils/               # Money math, UI helpers, notifications
├── storefront/          # Catalog-backed storefront adapter
├── database.py          # Schema, migrations, queries
└── tests/               # 390+ pytest tests
```

## Tech stack

| Area | Tools |
|---|---|
| Language | Python 3.12, `asyncio` |
| Bot framework | aiogram 3 (FSM, routers, middlewares) |
| HTTP | aiohttp |
| Data | SQLite (WAL mode), Pydantic |
| Testing | pytest |

## Getting started

```bash
git clone https://github.com/anasselmouman/soldium-bot.git
cd soldium-bot
python -m venv .venv
.venv\Scripts\activate        # Windows  (Linux/macOS: source .venv/bin/activate)
pip install -r requirements.txt
cp .env.example .env          # then fill in BOT_TOKEN and ADMIN_ID
python main.py
```

Create a bot with [@BotFather](https://t.me/BotFather) to get a `BOT_TOKEN`. SMM provider keys and payment details are optional and configured through environment variables (see [`.env.example`](.env.example)).

## Tests

```bash
pytest
```

The suite covers order flow, deposit flow, refund math, referral payouts, provider routing, migration safety and DB backup lifecycle.

## Author

**Anass El Mouman** — [GitHub](https://github.com/anasselmouman)
