# AI-Based Personal Advertising System

A Flask application that registers users, stores their selected interests, and displays advertisements for the matching category.

## Current functionality

- User registration and login with securely hashed passwords.
- Session-protected dashboard and POST-based logout.
- CSRF protection for form submissions.
- SQLite for local development and PostgreSQL for hosted deployment.
- Sample advertisements are inserted idempotently during database initialization.

**Important:** the current recommendation logic is category matching, not a trained machine-learning model. The original project description mentioned ML, Pandas, and Scikit-learn, but no trained model or inference pipeline was present in the repository. The dashboard now states this accurately rather than claiming model predictions.

## Run locally

Use Python 3.10 or newer.

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements-dev.txt
python ads_data.py
python app.py
```

Open http://127.0.0.1:5000.

The local app uses `ads.db` in the project directory by default. You can set `SQLITE_PATH` to use another local database file.

## Run tests

```bash
pytest -q
```

## Deploy to Vercel

The Flask application lives in the repository root as `app.py`, and `api/index.py` exposes it as a Vercel Python Function. `vercel.json` rewrites incoming paths to that function; `requirements.txt` declares its dependencies.

This application intentionally **does not use SQLite on Vercel**. Serverless function filesystems are not a durable shared database. Configure a managed PostgreSQL database (for example, a Neon or Supabase PostgreSQL project) and add these environment variables in **Vercel → Project → Settings → Environment Variables**:

| Variable | Required value |
| --- | --- |
| `DATABASE_URL` | PostgreSQL connection URL from your database provider |
| `SECRET_KEY` | A long, random secret used to sign sessions and CSRF tokens |

Generate a secret locally with:

```bash
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Add both variables to Preview and Production environments as appropriate, then redeploy. Do not commit the connection URL or secret to Git. The app returns a clear HTTP 503 configuration message if either variable is missing on Vercel; it will not silently use ephemeral SQLite or a predictable session key.

After deployment, verify:

- `/` loads.
- `/healthz` returns a JSON status with the database connected.
- Registration creates a user and a dashboard session.
- Logging out prevents dashboard access.
- A wrong password is rejected.

## Security and deployment notes

- Passwords are stored using Werkzeug's password-hashing utilities; plaintext passwords are never stored.
- The dashboard is protected by a server-side session. Usernames are not used as authorization tokens in URL paths.
- Flask-WTF CSRF protection is enabled for POST forms.
- Session cookies are HttpOnly, SameSite=Lax, and Secure on Vercel.
- Debug mode is off by default. Set `FLASK_DEBUG=1` only for local development.
- Configure database backups and restrict database network access using your provider's controls.

## Project layout

```text
.
├── app.py
├── api/index.py
├── ads_data.py
├── requirements.txt
├── requirements-dev.txt
├── vercel.json
├── templates/
├── static/
└── tests/
```
