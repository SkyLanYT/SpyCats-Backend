# Spy Cats Agency — Backend

Backend for the **DevelopsToday** test assignment.  
Built with **Django + Django REST Framework**.

---

## Quickstart

```bash
cd backend
python -m venv .venv
# Windows:
.\.venv\Scripts\Activate.ps1
# Linux/Mac:
source .venv/bin/activate

pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

- API root: http://127.0.0.1:8000/api/
- Swagger docs: http://127.0.0.1:8000/api/docs/
- OpenAPI schema: http://127.0.0.1:8000/api/schema/
- Health check: http://127.0.0.1:8000/api/health/

---

## Features

- **Spy Cats**
  - CRUD operations for spy cats
  - Update salary (only salary is editable)
  - Breed validated via [TheCatAPI](https://thecatapi.com/)
- **Missions / Targets**
  - Create a mission with 1–3 targets in a single request
  - Assign a cat to a mission (1 mission per cat)
  - Update target notes until the target is completed
  - Mark target as complete → notes freeze
  - When all targets are completed, mission is auto-completed
  - Cannot delete assigned missions

---

## Tech stack

- Django 5, Django REST Framework  
- drf-spectacular (API docs), drf-nested-routers  
- django-cors-headers  
- SQLite (can be swapped to Postgres)

---

## API Endpoints (short)

### Cats
- `GET /api/cats/` — list cats
- `POST /api/cats/` — create a cat
- `GET /api/cats/{id}/` — get single cat
- `PATCH /api/cats/{id}/` — update salary
- `DELETE /api/cats/{id}/` — remove cat

### Missions
- `GET /api/missions/`
- `POST /api/missions/` — create mission + targets
- `GET /api/missions/{id}/`
- `DELETE /api/missions/{id}/` — forbidden if assigned
- `POST /api/missions/{id}/assign/` — assign a cat (`{ "cat_id": number }`)

### Targets (nested under missions)
- `GET /api/missions/{mission_pk}/targets/{id}/`
- `PATCH /api/missions/{mission_pk}/targets/{id}/`

---

## Testing

- Import schema into Postman: **Import → Link →** `http://127.0.0.1:8000/api/schema/`  
  (or use Swagger UI)

---

## Notes

- No authentication/authorization (API is open for test purposes).
- TheCatAPI is used for breed validation (ensure network access).
- SQLite is used for demo; can be swapped to Postgres in `settings.py`.
