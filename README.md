# CampusVault

[![CI](https://github.com/zxamin26/campusvault/actions/workflows/ci.yml/badge.svg)](https://github.com/zxamin26/campusvault/actions/workflows/ci.yml)

A project register for a college: faculty post projects, students apply, and faculty accept or reject applications.

## Features

- **Students** sign up with a roll number, apply to projects and track their applications.
- **Faculty** sign up, wait for admin approval, then post projects and review applicants.
- **Admins** approve or reject faculty accounts.
- JWT authentication with separate roles. Rejecting a faculty member also blocks tokens they already hold.
- Faculty can only view and decide applications for their own projects.

## Tech stack

Python 3.14, FastAPI, SQLAlchemy, PostgreSQL, Alembic, Pydantic, PyJWT, Argon2 (pwdlib), pytest, GitHub Actions, uv. Frontend built with Vite.

## Run it locally

You need Python 3.14, [uv](https://docs.astral.sh/uv/), PostgreSQL and Node.js.

Create a `.env` file in the project root:

```
SQLALCHEMY_DATABASE_URL=postgresql+psycopg://USER:PASSWORD@localhost:5432/DB_NAME
SECRET_KEY=replace-with-a-long-random-string
```

Then start the backend:

```bash
uv sync                              # install dependencies
uv run alembic upgrade head          # create the database tables
uv run python -m app.admin_manager   # create the first admin
uv run uvicorn app.main:app --reload # start the API
```

API docs are at http://127.0.0.1:8000/docs.

Frontend, in a second terminal:

```bash
npm install
npm run dev
```

## Tests

Create an empty PostgreSQL database whose name ends in `_test`, then add a `.env.test` file with the same two variables, pointing to it.

```bash
uv run pytest
```

The tests drop and recreate tables, so never point them at real data. GitHub Actions runs them on every push and pull request.

## Main API routes

| Route | Who | Purpose |
|---|---|---|
| `POST /student/signup`, `/student/login` | Anyone | Student accounts |
| `POST /faculty/signup`, `/faculty/login` | Anyone | Faculty accounts (login needs approval) |
| `POST /admin/login` | Admin | Admin login |
| `GET /admin/faculty`, `PATCH /admin/{id}` | Admin | Review faculty |
| `GET /projects/listprojects` | Anyone | Browse projects |
| `POST /projects/` | Faculty | Post a project |
| `POST /projects/{id}/apply` | Student | Apply |
| `GET /projects/{id}/apps` | Owning faculty | See applicants |
| `PATCH /apps/{id}` | Owning faculty | Accept or reject |
| `GET /apps/me` | Student | My applications |