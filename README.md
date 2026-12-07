# Pipeline CRM

> Project #75 - [Manzi's 100 GitHub Projects Roadmap](https://github.com/Manzi-ol)

A lightweight CRM for a small team: contacts, deal values and stages, interaction history and a pipeline total by stage.

## Features

- Contact directory with company and stage
- Deal pipeline grouped by open / won / lost
- Pipeline value and won value totals
- Interaction timeline per contact
- Move a deal between stages

## Run

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
source .venv/bin/activate      # macOS / Linux
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000. Data is stored in `app.db` (SQLite) next to the code.

## Routes

| Method | Path | Purpose |
|--------|------|---------|
| GET | `/` | Dashboard |
| GET | `/t/contacts/` | List Contacts |
| GET/POST | `/t/contacts/new` | Create Contact |
| GET/POST | `/t/contacts/<id>/edit` | Edit Contact |
| POST | `/t/contacts/<id>/delete` | Delete Contact |
| GET | `/t/deals/` | List Deals |
| GET/POST | `/t/deals/new` | Create Deal |
| GET/POST | `/t/deals/<id>/edit` | Edit Deal |
| POST | `/t/deals/<id>/delete` | Delete Deal |
| GET | `/t/interactions/` | List Interactions |
| GET/POST | `/t/interactions/new` | Create Interaction |
| GET/POST | `/t/interactions/<id>/edit` | Edit Interaction |
| POST | `/t/interactions/<id>/delete` | Delete Interaction |
| GET | `/pipeline` | Deal pipeline |
| POST | `/deals/<id>/stage` | Move deal |
| GET | `/contacts/<id>` | Contact timeline |

## Test

```bash
python -m unittest -v
```

## Layout

| File | Purpose |
|------|---------|
| `app.py` | App spec, custom routes and business rules |
| `kit.py` | Shared dashboard, CRUD screens, validation and UI |
| `test_app.py` | Tests |
| `requirements.txt` | Flask |

## How it works

Deals store a stage and value. `/pipeline` groups them in SQL, so the totals always match the deal rows. Moving a deal is a single POST that updates the stage.

---

Built by [Manzi](https://github.com/Manzi-ol) - Phase 4: Full Stack & Impact.

## Deploy

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/Manzi-ol/crm)

The repo ships a `render.yaml` blueprint, a `Procfile`, and a `Dockerfile`, so it can run on any container host:

```bash
docker build -t crm .
docker run -p 8000:8000 -e PORT=8000 crm
```
