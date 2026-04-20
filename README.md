# drf-to-dmr-example

Minimal Django + DRF example with three REST apps:

- `identity`: user registration and JWT auth (`10/hour` throttle scope)
- `todo`: todo CRUD with access checks and 7-day edit window
- `access`: owners can grant `read` / `edit` access to todo items

## Quickstart

```bash
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

## API

- OpenAPI schema: `GET /api/schema/`
- Swagger UI: `GET /api/docs/`
- Identity:
  - `POST /api/identity/register/`
  - `POST /api/identity/token/`
  - `POST /api/identity/token/refresh/`
- Todos:
  - `GET,POST /api/todos/`
  - `GET,PATCH /api/todos/{id}/`
  - `POST /api/todos/{id}/mark-done/`
- Access:
  - `GET,POST /api/access/`

## Validation

```bash
pytest
mypy .
```
