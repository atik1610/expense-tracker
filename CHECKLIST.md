# Phitron Module 16 Mid Term — Completion Checklist

Source: `Module 16 — Mid Term.pdf` (4 pages, total 100 marks).

## 1. Database models and relationship — 10 marks (page 1 and marking summary page 4)

- [x] `User` table has `id` (primary key).
- [x] `User.username` is unique.
- [x] `User.email` is stored.
- [x] Password is stored only as `hashed_password`.
- [x] `Transaction` table has `id`, `title`, `amount`, `type`, `category`, `date`, and `owner_id`.
- [x] `owner_id` is a foreign key to `users.id`.
- [x] SQLAlchemy `User ↔ Transaction` relationship is defined.

## 2. Authentication system — 20 marks (page 2)

- [x] `POST /auth/register` validates input through Pydantic.
- [x] Registration hashes the password before saving it.
- [x] Registration stores the user in the database.
- [x] Registration response does not expose `hashed_password`.
- [x] `POST /auth/login` checks username and password against the database.
- [x] Successful login generates a signed JWT access token.
- [x] Login response includes `access_token` and `token_type`.

## 3. Transaction CRUD — 45 marks (pages 2–3)

- [x] `POST /transactions` requires JWT authentication.
- [x] Create assigns the logged-in user as `owner_id` automatically.
- [x] Create persists and returns the transaction.
- [x] `amount` must be positive; `type` must be `income` or `expense`.
- [x] `GET /transactions` returns only the logged-in user's rows.
- [x] `GET /transactions/{transaction_id}` returns the requested owned row.
- [x] Missing or another user's transaction returns a meaningful 404.
- [x] `PUT /transactions/{transaction_id}` updates only the logged-in user's row.
- [x] Successful update returns the updated transaction.
- [x] Missing or another user's transaction returns 404 without crashing.
- [x] `DELETE /transactions/{transaction_id}` deletes the owned database row.
- [x] Successful delete returns a confirmation message with status 200.
- [x] Missing or another user's transaction returns 404 without crashing.

## 4. Transaction filtering — 15 marks (page 3)

- [x] `GET /transactions/filter` exists and requires JWT authentication.
- [x] Optional `type` query parameter is supported.
- [x] Optional `category` query parameter is supported.
- [x] Optional `minimum_amount` query parameter is supported.
- [x] Optional `maximum_amount` query parameter is supported.
- [x] Filter results are limited to the authenticated user's transactions.

## 5. Pytest — 10 marks (pages 3–4)

- [x] Test: get all transactions.
- [x] Test: get a specific transaction.
- [x] Test: create a transaction.
- [x] Test: update a transaction.
- [x] Test: delete a transaction.
- [x] Additional tests: registration/login, duplicate registration, cross-user isolation, filtering, request validation, and authentication.
- [x] Verified locally: `9 passed`.

## 6. Deployment requirements (page 4)

- [x] `requirements.txt` lists runtime and test dependencies.
- [x] Project contains Render service configuration (`render.yaml`).
- [x] Application defaults to PostgreSQL through `DATABASE_URL` and includes the `psycopg` driver.
- [ ] Create/choose an online PostgreSQL database and add its connection URL to Render as `DATABASE_URL`.
- [ ] Push the project to the user's GitHub repository.
- [ ] Deploy the web service to Render.
- [ ] Verify the live `/health` endpoint and `/docs` page.

## Current boundary

All application code and automated tests are complete. The final four unchecked actions require the user's own GitHub/Render accounts and a real hosted PostgreSQL database; no account credentials or repository details were supplied in the assignment PDF.
