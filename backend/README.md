# FitAI Coach — Backend (Django + DRF + PostgreSQL, no Prisma)

Tested and confirmed working: real PostgreSQL database, live CRUD via API, Swagger docs generating correctly.

## Setup

```bash
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Database

1. Create the PostgreSQL database and user (see the earlier PostgreSQL setup guide), or reuse the values already in `.env`:
   - DB: `fitai_coach`
   - User: `fitai_user`
   - Password: `fitai_pass123`
2. Update `.env` with your real values (copy from `.env.example` if starting fresh). The database is set with `DATABASE_URL`.
3. Run migrations:
```bash
python manage.py makemigrations
python manage.py migrate
```

## Run

```bash
python manage.py runserver
```

- API root: http://localhost:8000/api/
- **Swagger UI**: http://localhost:8000/api/docs/
- ReDoc: http://localhost:8000/api/redoc/
- Django Admin: http://localhost:8000/admin/ (run `python manage.py createsuperuser` first)
- WhatsApp webhook: http://localhost:8000/webhook/


## Endpoints
`/api/users/`, `/api/exercises/`, `/api/yoga/`, `/api/diet-plans/`, `/api/water-logs/`, `/api/steps-logs/`, `/api/reminders/`, `/api/chat-history/`, `/api/reports/` — all full CRUD (GET, POST, PUT, PATCH, DELETE), all documented in Swagger.

## Project structure
```
fitai_backend/       # Django project settings, main urls.py
core/
  models.py           # All 9 tables
  serializers.py       # DRF serializers
  views.py             # ViewSets (CRUD + Swagger tags)
  urls.py               # /api/ router
  admin.py               # Django Admin registrations
  whatsapp_views.py       # WhatsApp Cloud API webhook + onboarding flow
  whatsapp_urls.py         # /webhook/ route
  ai_service.py             # Gemini intent detection + reply generation
```

## Before going to production
- Fill in real `GEMINI_API_KEY`, `WHATSAPP_ACCESS_TOKEN`, `WHATSAPP_PHONE_NUMBER_ID`, `WHATSAPP_VERIFY_TOKEN` in `.env`
- Set `DEBUG=False` and a real `SECRET_KEY`
- Restrict `CORS_ALLOW_ALL_ORIGINS` to your actual frontend domain
- Swap the onboarding state machine (currently stored on the User row) for Redis-backed state if you expect concurrent multi-step conversations
