# ⚡ Techlog CRM: FastAPI with authentication, SQLite and Docker

A small CRM built with **FastAPI**: users sign up and log in, and logged-in users manage customers (name, email and phone) through a REST API and HTML pages.

I started this project during Alura's course *"FastAPI e Python: construindo APIs com autenticação, banco de dados e deploy"*. Later I revisited it with an AI coding assistant (Claude) as a pair programmer: together we reviewed the code, fixed security issues and added automated tests (see [Improvements after review](#-improvements-after-review)).

---

## ✅ Features

- **Customer CRUD** as a REST API (`/api/clientes`) with Pydantic validation and automatic **Swagger** docs at `/docs`
- **HTML pages** rendered with **Jinja2** (`/clientes`, `/login`, `/registro`)
- **Sign-up and login** with passwords stored as **PBKDF2-SHA256 hashes** (with a random salt)
- **Sessions with random tokens**: each login creates a unique token, saved in the database and sent in an `HttpOnly` cookie
- **Authentication middleware** that redirects visitors without a valid session to the login page
- **Logout** that deletes the session in the database, so the old token stops working
- Layered structure: routes → repositories → SQLite
- **Docker** image for running the app anywhere

## 🧪 Tests

**27 automated tests** with **PyTest**:

- **Route tests** replace the real repositories with `AsyncMock` objects through FastAPI's `app.dependency_overrides`, so each route is tested without touching the database
- **Middleware tests** use `unittest.mock.patch` with `AsyncMock` to simulate valid and invalid sessions
- **Integration tests** run the repositories against a temporary SQLite database (`tmp_path`)
- **Security tests** check password hashing and session token generation

```bash
pip install -r requirements.txt
pytest
```

## 🔧 Improvements after review

The review of the original version found and fixed these problems:

| Problem | Fix |
| --- | --- |
| Every logged-in user received the same fixed session token, so anyone could forge the cookie | Random token per login (`secrets.token_urlsafe`), stored in a `sessoes` table and checked by the middleware |
| Passwords were stored in plain text | PBKDF2-SHA256 hash with a random salt (Python standard library) |
| Sign-up created the user even when the two passwords didn't match | Validation returns an error and does not create the user |
| Pages sent the typed password back in the HTML after an error | Only name and email are sent back |
| The login page's CSS and the `/health` check were blocked by the middleware | Public paths: `/login`, `/registro`, `/static`, `/health` |
| No automated tests | 27 tests with PyTest, fixtures and `AsyncMock` |

**Known limitation:** the repository methods are `async`, but they use the standard `sqlite3` module, which is synchronous. A next step would be an async driver such as `aiosqlite`.

## 🚀 Running locally

```bash
python -m venv venv
venv\Scripts\activate        # Windows (Linux/Mac: source venv/bin/activate)
pip install -r requirements.txt
fastapi dev app/main.py
```

Open http://localhost:8000, create an account at `/registro` and log in.

With Docker:

```bash
docker build -t techlog-crm .
docker run -p 8000:8000 techlog-crm
```

## 🛠️ Tech stack

Python · FastAPI · Pydantic · SQLite · Jinja2 · PyTest · Docker
