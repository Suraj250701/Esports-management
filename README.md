# Vyuh Esports

A Django website for **Vyuh Esports**, a Clash of Clans esports community. It lists tournaments, shows the player roster, lets administrators manage both, and includes a floating AI assistant that answers visitor questions from the site's own data.

> Tagline: *Driving eSports To New Heights.* Motto: *Play smart. Stand together.*

## Features

**Public site**
- Home and About pages.
- Tournament listing with format, Town Hall requirement, status, prize pool and registration date.
- Player roster with profile photo, country, Town Hall level and signature.
- Floating widgets: "Chat with us" (Discord link) and "Ask Vyuh AI" (assistant).

**Players**
- Player login (`/player-login/`) and a personal profile page.
- Players are registered by an administrator; there is no public self-signup.

**Administrators (superusers only)**
- Admin login with JWT stored in HttpOnly cookies.
- Admin dashboard, plus add / edit / delete for players and tournaments.
- Login and logout confirmation messages, and server log lines for each event.

**REST API**
- Read-only endpoints for tournaments and players.
- JWT obtain / refresh / logout endpoints.

**Website assistant**
- Retrieval (BM25) over `Home/knowledge/site_facts.md`, live tournament data and an aggregate player summary.
- Answers are written by Claude when `ANTHROPIC_API_KEY` is set, otherwise it falls back to grounded answers from the retrieved data.
- Rate limited to 20 requests per minute per session or IP. Private player fields (email, contact number, age, password) are never indexed.

## Tech stack

| Technology | Purpose |
|---|---|
| Python 3.12+ | Language |
| Django 6.1 | Web framework |
| Django REST Framework | API views and serializers |
| Simple JWT (with token blacklist) | Admin cookie auth and API tokens |
| SQLite | Database |
| Pillow | Image uploads |
| Tailwind CSS 4 + DaisyUI, `style.css` | Styling |
| python-dotenv | Environment configuration |
| Anthropic Messages API (optional) | Assistant answers |
| Docker / Docker Compose | Containerised run |

## Project structure

```text
vyuhesports/
├── vyuhesports/            # Project settings, root URLs, WSGI/ASGI
├── Home/                   # Home, tournaments, assistant
│   ├── models.py           #   tour model
│   ├── views.py            #   pages, tournament CRUD, JWT API views, assistant endpoint
│   ├── assistant.py        #   retrieval + answer generation
│   ├── knowledge/
│   │   └── site_facts.md   #   facts the assistant can answer from
│   ├── templates/          #   base.html, home, players, tournaments, login pages, ...
│   ├── static/             #   style.css, logo
│   └── tests.py            #   assistant tests
├── Signup/                 # Players and authentication
│   ├── models.py           #   Signup (player) model
│   ├── views.py            #   player login, admin login, jwt_login_required, player CRUD
│   └── context_processors.py  # exposes `jwt_admin` to templates
├── About/                  # About page
├── api/                    # Read-only JSON endpoints
├── theme/                  # Tailwind app (source CSS + compiled CSS)
├── media/                  # Uploaded player images and signatures (not committed)
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── manage.py
```

## Getting started

Requires **Python 3.12 or newer**.

```bash
git clone https://github.com/Suraj250701/Esports-management.git
cd vyuhesports

python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

pip install -r requirements.txt
```

Create a `.env` file in the project root (see [Configuration](#configuration)), then:

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open http://127.0.0.1:8000/. Log in as admin at http://127.0.0.1:8000/login/ with the superuser you created.

### Run the tests

```bash
python manage.py test
```

## Configuration

Settings are read from environment variables, loaded from `.env` by python-dotenv.

| Variable | Required | Description |
|---|---|---|
| `SECRET_KEY` | Yes | Django secret key. |
| `ANTHROPIC_API_KEY` | No | Enables model-written assistant answers. Without it the assistant uses its built-in fallback. |
| `ASSISTANT_MODEL` | No | Model used by the assistant. Defaults to `claude-sonnet-5-5`. |

Example `.env`:

```env
SECRET_KEY=change-me
ANTHROPIC_API_KEY=
ASSISTANT_MODEL=claude-sonnet-5-5
```

Generate a secret key with:

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Never commit `.env` or `db.sqlite3`. Both are already in `.gitignore`.

## Docker

```bash
touch db.sqlite3                                    # compose bind-mounts this file
docker compose build
docker compose run --rm app python manage.py migrate
docker compose run --rm app python manage.py createsuperuser
docker compose up
```

The app is served at http://localhost:8000/. The container runs Django's development server, so see [Before going to production](#before-going-to-production).

Uploaded images live in `media/`, which `docker-compose.yml` does not mount yet. Add this under `volumes:` so uploads survive rebuilds:

```yaml
      - ./media:/app/media
```

## Authentication

There are two separate login systems.

**Administrators** log in at `/login/` with a Django superuser account. The server issues two HttpOnly cookies:

| Cookie | Lifetime | Purpose |
|---|---|---|
| `access_token` | 10 minutes | Authenticates requests. |
| `refresh_token` | 1 day | Silently issues a new access token when the old one expires. |

`@jwt_login_required` (in `Signup/views.py`) protects admin views and rejects non-superusers. Because `request.user` is only populated inside that decorator, templates use the `jwt_admin` flag from `Signup.context_processors.admin_status` to decide whether to show admin buttons. Real access control is always enforced in the views, never by the template flag.

**Players** log in at `/player-login/`. This uses a normal Django session (`player_id`) and only grants access to their own profile page. Player passwords are hashed; older plaintext passwords are upgraded to hashes the first time that player logs in.

Logout is a POST to `/register/logout/` and clears both the player session and the admin cookies.

## Routes

**Pages**

| URL | Access | Description |
|---|---|---|
| `/` | Public | Home |
| `/about/` | Public | About |
| `/players/` | Public | Player roster |
| `/tournament/` | Public | Tournament list |
| `/tournament/add/` | Admin | Add tournament |
| `/tournament/<id>/edit/` | Admin | Edit tournament |
| `/tournament/<id>/delete/` | Admin, POST | Delete tournament |
| `/register/` | Admin | Register a player |
| `/register/<id>/edit/` | Admin | Edit a player |
| `/register/<id>/delete/` | Admin, POST | Delete a player |
| `/login/` | Public | Admin login |
| `/player-login/` | Public | Player login |
| `/player-profile/` | Player | Player's own profile |
| `/admin_panel/` | Admin | Admin dashboard |
| `/register/logout/` | POST | Log out (player or admin) |
| `/assistant/chat/` | POST (JSON) | Assistant endpoint |
| `/admin/` | Superuser | Django admin |

**API**

| Endpoint | Method | Description |
|---|---|---|
| `/api/get_tours/` | GET | All tournaments |
| `/api/get_players/` | GET | Registered players |
| `/api/token/`, `/logins/` | POST | Obtain access and refresh tokens |
| `/api/token/refresh/`, `/token/refresh/` | POST | Refresh an access token |
| `/registers/` | POST | Create a regular (non-admin) user |
| `/profile/` | GET | Current user, requires `Authorization: Bearer <token>` |
| `/logouts/` | POST | Blacklist a refresh token (`{"refresh": "..."}`) |

## Website assistant

`Home/assistant.py` answers visitor questions in three steps:

1. **Retrieve**: BM25 ranking over three sources: `Home/knowledge/site_facts.md` (split by `##` headings), live tournaments from the database, and an aggregate roster summary.
2. **Generate**: the top chunks are sent to the Anthropic Messages API as context, with a system prompt that restricts answers to that context. If there is no API key or the call fails, it returns the best retrieved text instead.
3. **Respond**: plain text, with short chat history (last 6 turns) for follow-up questions.

To change what the assistant knows, edit `Home/knowledge/site_facts.md`. Each `##` section becomes one retrievable chunk. Keep that file in step with how the site actually works (for example, registration is done by administrators).

## Styling

The compiled Tailwind stylesheet is committed at `theme/static/css/dist/styles.css`, so the site runs without a build step. Custom styles are in `Home/static/style.css`.

After adding new Tailwind utility classes to a template, rebuild the stylesheet:

```bash
tailwindcss -i theme/static_src/src/styles.css -o theme/static/css/dist/styles.css --minify
```

`tailwindcss` is installed by `pytailwindcss`; it downloads the standalone binary on first run.

## Before going to production

The project is set up for development. Before a public deployment:

- Set `DEBUG = False` and move it to an environment variable.
- Replace the hard-coded `ALLOWED_HOSTS` / `CSRF_TRUSTED_ORIGINS` (currently `localhost`, `127.0.0.1` and `*.trycloudflare.com`) with your domain.
- Serve over HTTPS. The auth cookies are only marked `Secure` when the request is HTTPS.
- Run behind a real server (for example gunicorn) instead of `runserver`, and set `STATIC_ROOT` and run `collectstatic`.
- Serve `media/` from the web server or object storage. Django only serves it when `DEBUG` is on.
- Consider PostgreSQL instead of SQLite.
- Review which player fields `/api/get_players/` exposes; it currently includes email and contact number.
- Remove unused settings (`KAFKA_*`, `MAILERS`) or wire them up.

## Author

**Suraj Singh**: built to explore Django, authentication, REST APIs and AI-assisted features for the Vyuh Esports community.
