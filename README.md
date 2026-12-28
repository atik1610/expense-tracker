# Personal Expense Tracker API

A FastAPI project for the Phitron Module 16 Mid Term. It supports user registration, JWT login, per-user income/expense CRUD, query-parameter filtering, SQLAlchemy persistence, PostgreSQL deployment configuration, and automated pytest coverage.

## 1. Requirements

- Python 3.10+
- PostgreSQL (the app defaults to PostgreSQL; automated tests use isolated in-memory SQLite)
- pip

## 2. Run locally

### Windows PowerShell

```powershell
cd expense-tracker-api
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
# Edit .env and set your PostgreSQL username/password/host
uvicorn app.main:app --reload
```

### macOS / Linux

```bash
cd expense-tracker-api
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env and set your PostgreSQL username/password/host
uvicorn app.main:app --reload
```

Before starting the API, create a PostgreSQL database named `expense_tracker` (using pgAdmin or `CREATE DATABASE expense_tracker;` in `psql`) and update `DATABASE_URL` in `.env` to match your PostgreSQL credentials. The application creates its tables automatically at startup. Open the interactive API documentation at `http://127.0.0.1:8000/docs`.

## 3. Authentication flow

1. Register with `POST /auth/register`:

```json
{
  "username": "atik",
  "email": "atik@example.com",
  "password": "StrongPass123"
}
```

2. Log in with `POST /auth/login`:

```json
{
  "username": "atik",
  "password": "StrongPass123"
}
```

3. Copy `access_token`. For protected routes, send:

```text
Authorization: Bearer <access_token>
```

The login endpoint intentionally accepts JSON, as specified in the assignment. Passwords are stored as salted scrypt hashes; JWTs are signed with HS256 using Python standard-library cryptography primitives. In Swagger UI, open **Authorize**, choose HTTPBearer, and paste the `access_token` value (without the `Bearer ` prefix).

## 4. API endpoints

| Method | Endpoint | Purpose | Authentication |
|---|---|---|---|
| POST | `/auth/register` | Register a user; returns no password/hash | No |
| POST | `/auth/login` | Verify credentials and return JWT | No |
| POST | `/transactions` | Create a transaction for current user | Bearer JWT |
| GET | `/transactions` | List current user's transactions | Bearer JWT |
| GET | `/transactions/filter` | Filter current user's transactions | Bearer JWT |
| GET | `/transactions/{transaction_id}` | Get one owned transaction | Bearer JWT |
| PUT | `/transactions/{transaction_id}` | Replace all fields of an owned transaction | Bearer JWT |
| DELETE | `/transactions/{transaction_id}` | Delete an owned transaction | Bearer JWT |
| GET | `/health` | Hosting health check | No |

### Transaction JSON

```json
{
  "title": "Lunch",
  "amount": 250,
  "type": "expense",
  "category": "Food",
  "date": "2026-12-28"
}
```

- `amount` must be greater than zero.
- `type` must be exactly `income` or `expense`.
- `date` must be an ISO date (`YYYY-MM-DD`).
- `owner_id` is assigned by the API from the JWT; clients cannot choose it.
- PUT expects all five transaction fields.
- A missing transaction and another user's transaction both return 404 to prevent disclosing another user's record.

### Filtering

Example:

```text
GET /transactions/filter?type=expense&category=Food&minimum_amount=100&maximum_amount=5000
```

All four query parameters are optional. Results are always restricted to the authenticated user. `minimum_amount` cannot be greater than `maximum_amount`.

## 5. Run tests

```bash
pytest
```

Tests use an isolated in-memory SQLite database; they do not need a live PostgreSQL server. Outside tests, the application defaults to PostgreSQL and uses the `psycopg` driver. They cover registration/login, duplicate registration, transaction creation, listing, single-record access, cross-user isolation, update, delete, filters, validation, and authentication.

## 6. Configure online PostgreSQL

Create a PostgreSQL database with your preferred hosted provider (for example Render PostgreSQL or another PostgreSQL provider). Copy its connection URL and set `DATABASE_URL` in the hosting service. Use the provider's **internal** connection URL when the API and database are hosted in the same Render region; otherwise use its external connection URL. The app accepts `postgres://`, `postgresql://`, and `postgresql+psycopg://` URLs. The connection driver `psycopg` is installed from `requirements.txt`.

Do not commit your real database URL or `SECRET_KEY`. The `.env` file is ignored by Git. Set a strong secret in the deployment environment.

## 7. Deploy to Render

1. Push this complete folder to a GitHub repository.
2. In Render, choose **New + → Web Service** and connect that repository (or use the included `render.yaml` Blueprint).
3. Confirm the build command is `pip install -r requirements.txt` and the start command is `uvicorn app.main:app --host 0.0.0.0 --port $PORT`.
4. Create an online PostgreSQL database. Add its connection URL as the web service's `DATABASE_URL` environment variable. Do not include quotes around the value.
5. Set `SECRET_KEY` to a long random secret (the Blueprint can generate one).
6. Deploy. Check `https://<your-service>.onrender.com/health` and open `/docs`.

The code and Render service configuration are prepared, but creating the hosted database, connecting your GitHub repository, and pressing Deploy require access to your own accounts.

## 8. Project structure

```text
expense-tracker-api/
├── app/
│   ├── routers/
│   │   ├── auth.py
│   │   └── transactions.py
│   ├── config.py
│   ├── database.py
│   ├── dependencies.py
│   ├── main.py
│   ├── models.py
│   ├── schemas.py
│   └── security.py
├── tests/
│   ├── conftest.py
│   ├── test_auth.py
│   └── test_transactions.py
├── .env.example
├── .gitignore
├── pytest.ini
├── render.yaml
└── requirements.txt
```

## 9. Assignment checklist (100 marks)

- [x] User table: id, unique username, email, hashed password.
- [x] Transaction table: id, title, amount, type, category, date, owner foreign key.
- [x] SQLAlchemy User ↔ Transaction relationship.
- [x] Registration validates with Pydantic, hashes password, stores user, and never returns the hash.
- [x] Login verifies username/password and returns JWT access token plus token type.
- [x] All transaction endpoints require JWT authentication.
- [x] Create assigns the authenticated user as owner; amount and type are validated.
- [x] List returns only the authenticated user's transactions.
- [x] Get by ID returns 404 when missing or not owned by current user.
- [x] PUT updates only the authenticated user's transaction and returns 404 when unavailable.
- [x] DELETE removes the owned row, returns a confirmation with status 200, and returns 404 when unavailable.
- [x] Filter supports `type`, `category`, `minimum_amount`, and `maximum_amount`, while enforcing user ownership.
- [x] Pytest includes all five required core cases: list, get one, create, update, delete (plus additional authentication, validation, filtering, and ownership tests).
- [x] `requirements.txt` lists runtime and test dependencies.
- [x] Render deployment configuration and instructions included.
- [ ] Push the project to your GitHub account.
- [ ] Add a real online PostgreSQL connection URL to Render.
- [ ] Deploy and verify the live Render URL.

The final three items require your GitHub/Render account access and a real hosted database; they cannot be completed from the assignment PDF alone.
