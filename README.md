# Export Price Bot

Berechnet Versandkosten für Warenexport auf Basis von Produktmaßen, Palettengrößen und Versandhaus-Preisen.

## Architektur

- **Backend**: Python / FastAPI – REST-API, Berechnungslogik, Telegram Bot
- **Frontend**: Next.js (TypeScript) – Web-Dashboard
- **Datenbank**: SQLAlchemy (unterstützt PostgreSQL, MySQL, SQLite)

## Voraussetzungen

- Python 3.12+
- Node.js 20+ (für Frontend)
- Git
- Zugang zur bestehenden Produktdatenbank

## Einrichtung

### 1. Repository klonen

```bash
git clone <REPO-URL>
cd export_price_bot
```

### 2. Umgebung konfigurieren

```bash
cp .env.example .env
```

`.env` bearbeiten und folgende Werte setzen:

```env
# Verbindung zur bestehenden Produktdatenbank (Pflicht)
INVENTORY_DB_URL=postgresql://user:pass@host:5432/dbname

# Lokale Datenbank für Versandpreise und Historie (Standard: SQLite)
LOCAL_DB_URL=sqlite:///./local.db

# Telegram Bot Token (optional, leer lassen um Bot zu deaktivieren)
TELEGRAM_BOT_TOKEN=

# CORS: Erlaubte Frontend-URLs
CORS_ORIGINS=http://localhost:3000
```

### 3. Backend installieren

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 4. Frontend installieren

```bash
cd frontend
npm install
cd ..
```

## Starten

### Backend

```bash
source .venv/bin/activate
python main.py
```

API läuft auf http://localhost:8000
Swagger-Doku: http://localhost:8000/docs

### Frontend

```bash
cd frontend
npm run dev
```

Dashboard läuft auf http://localhost:3000

### Telegram Bot (optional)

```bash
TELEGRAM_BOT_TOKEN=<dein-token> python -m backend.bot.telegram_bot
```

## Versandpreise importieren

Per API:

```bash
curl -X POST http://localhost:8000/api/import/prices \
  -F "file=@preise.csv"
```

Per Web-Dashboard: Tab "Preise importieren" verwenden.

Erwartetes CSV-Format:

```csv
carrier,destination_country,weight_from_kg,weight_to_kg,price,currency,transit_days
DHL,US,0,100,150.00,EUR,5
DHL,US,100,500,280.00,EUR,5
FedEx,US,0,100,180.00,EUR,3
```

## API-Endpunkte

| Methode | Pfad | Beschreibung |
|---------|------|-------------|
| POST | `/api/calculate` | Versandpreis berechnen |
| GET | `/api/products` | Produktliste abrufen |
| GET | `/api/products/{sku}` | Produktdetails |
| POST | `/api/import/prices` | Preisliste hochladen |
| GET | `/api/shipping/carriers` | Versandhäuser auflisten |
| GET | `/api/shipping/calculations` | Berechnungshistorie |

## Telegram Bot Befehle

| Befehl | Beschreibung |
|--------|-------------|
| `/start` | Willkommen und Hilfe |
| `/calc <SKU> <Anzahl> <Land>` | Versandpreis berechnen |

## Projektstruktur

```
backend/
  config.py          # Konfiguration
  schemas.py         # Pydantic-Modelle
  db/                # Datenbank-Modelle und Verbindung
  services/          # Berechnung, Packaging, Import, Inventory
  api/               # REST-Endpoints
  bot/               # Telegram Bot
frontend/
  src/
    components/      # UI-Komponenten
    lib/api.ts       # API-Client
main.py              # FastAPI-Einstiegspunkt
```
