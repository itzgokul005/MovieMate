<div align="center">

# 🎬 MovieMate

### AI-powered movie recommendations, reimagined in Python

**Answer 6 quick questions → get a personalized watchlist in under 60 seconds.**

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-3.x-000000?logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-ORM-D71F00)](https://www.sqlalchemy.org/)
[![Gemini](https://img.shields.io/badge/Gemini-AI%20Recommendations-8E75FF?logo=google-gemini&logoColor=white)](https://ai.google.dev/)
[![TMDB](https://img.shields.io/badge/TMDB-Real%20Posters-01D277?logo=themoviedatabase&logoColor=white)](https://www.themoviedb.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](#license)

Made with ❤️ by **Gokul**

</div>

---

## What is this?

MovieMate is a full-stack movie discovery app. Tell it your mood, who you're
watching with, how much time you have, and what kind of experience you're
after — it runs those answers through **Google Gemini** (with a smart
rule-based engine as backup) and hands you back a ranked, explained shortlist
from a **308-title catalog spanning English and Tamil cinema**, with real
poster artwork, an AI chat companion for open-ended requests, a personal
watchlist, and a full admin analytics dashboard.

It started life as a React + TypeScript + Node.js app and was rebuilt
end-to-end in **Flask, Jinja2, vanilla JavaScript, and SQLAlchemy** —
pixel-for-pixel the same UI and behavior, new engine under the hood.

## Table of contents

- [Features](#features)
- [Tech stack](#tech-stack)
- [Quick start](#quick-start)
- [Configuration](#configuration)
- [Real posters (TMDB)](#real-posters-tmdb)
- [Using MySQL instead of SQLite](#using-mysql-instead-of-sqlite)
- [Project structure](#project-structure)
- [API reference](#api-reference)
- [Admin console](#admin-console)
- [Data notes](#data-notes)
- [Roadmap](#roadmap)
- [License](#license)

## Features

**🎯 For every viewer**
- 6-question AI decider quiz (mood, company, genres, runtime, vibe, special picks) with a live "AI Companion Advisor" tip on every step
- 308-movie catalog — 233 English + 75 Tamil titles — with 50+ movies tagged per genre across all 12 genres
- Instant search + language filter (All / English / Tamil) with paginated browsing
- Movie detail view: full synopsis, cast, director, trailer link
- Personal watchlist and favorites, persisted per account
- Recommendation history on your profile page

**🤖 AI-powered**
- Gemini-driven recommendation engine with personalized match percentages and explanations
- Conversational chat assistant — ask for anything ("funny movies for a rainy night", "something like Inception") and get a real reply plus matching picks
- Automatic graceful fallback to a local heuristic scoring engine if no Gemini key is set, so the app is always fully functional

**🛠️ For admins**
- Full analytics dashboard: request volume, popular genres, mood/watch-with breakdowns (Chart.js)
- Live catalog manager — add or remove movies on the fly
- Real-time audit log of every user action
- Saved recommendation history across all users

**🔐 Under the hood**
- Secure auth with Werkzeug-hashed passwords (no plaintext, ever)
- SQLite by default, one env var away from MySQL
- Optional TMDB integration for real poster/backdrop artwork
- Clean blueprint architecture — auth, movies, chat, actions, and admin all isolated

## Tech stack

| Layer | Technology |
|---|---|
| Backend | Flask 3, Flask-SQLAlchemy, Flask-Login, Werkzeug |
| Database | SQLite (default) — MySQL-ready via `DATABASE_URL` |
| AI | Google Gemini (`google-genai`), with a heuristic fallback engine |
| Posters | TMDB API (optional, real artwork) or generated placeholders |
| Frontend | Jinja2 templates, vanilla JavaScript, Tailwind CSS (CDN) |
| Charts | Chart.js |
| Icons | Lucide |

## Quick start

```bash
git clone https://github.com/itzgokul005/MovieMate.git
cd MovieMate

python -m venv venv
venv\Scripts\Activate.ps1        # Windows PowerShell
# source venv/bin/activate       # macOS / Linux

pip install -r requirements.txt

copy .env.example .env           # Windows
# cp .env.example .env           # macOS / Linux
```

Open `.env` and add your Gemini key (optional but recommended — see
[Configuration](#configuration)), then run it:

```bash
python app.py
```

Visit **http://localhost:5000**. On first launch the app auto-creates
`instance/moviemate.db` and seeds:

| Account | Username | Password |
|---|---|---|
| 👑 Admin | `goku005` | `goku005@` |
| 🙋 You | Sign up from the **Create Account** tab | — |

## Configuration

All settings live in `.env` (copy `.env.example` to get started):

| Variable | Required? | Purpose |
|---|---|---|
| `SECRET_KEY` | Recommended | Flask session signing key |
| `DATABASE_URL` | No | Defaults to local SQLite; set to switch to MySQL |
| `GEMINI_API_KEY` | Optional | Enables live AI recommendations & chat — [get one free](https://aistudio.google.com/apikey) |
| `GEMINI_MODEL` | No | Defaults to `gemini-3.5-flash` |
| `TMDB_API_KEY` | Optional | Enables real movie posters — [get one free](https://www.themoviedb.org/settings/api) |
| `PORT` | No | Defaults to `5000` |

**No API keys? No problem.** Without `GEMINI_API_KEY`, recommendations and
chat run on a local rule-based engine instead. Without `TMDB_API_KEY`,
posters render as clean generated placeholder art. Either way, the app is
100% usable out of the box.

## Real posters (TMDB)

1. Grab a free key: https://www.themoviedb.org/settings/api
2. Add it to `.env`: `TMDB_API_KEY=your_key_here`
3. Run the one-time backfill:
   ```bash
   flask --app app.py fetch-posters
   ```

This looks up every movie in the catalog and swaps in its real poster and
backdrop. New movies added later through the Admin panel are looked up
automatically the moment they're added.

## Using MySQL instead of SQLite

```bash
pip install pymysql
```

```env
DATABASE_URL=mysql+pymysql://user:password@localhost:3306/moviemate
```

Create the database first (`CREATE DATABASE moviemate;`) — MovieMate creates
the tables for you on first run.

## Project structure

```
moviemate_flask/
├── app.py                     # App factory, DB seeding, page routes, CLI commands
├── config.py                  # Environment-driven configuration
├── models.py                  # SQLAlchemy models
├── requirements.txt
├── routes/
│   ├── auth.py                 # /api/auth/login, /api/auth/signup
│   ├── movies.py                 # /api/movies*, /api/movies/recommend
│   ├── chat.py                     # /api/chat
│   ├── actions.py                    # /api/actions
│   └── admin.py                        # /api/admin/*, /api/analytics
├── services/
│   ├── data.py                 # 308-movie catalog + quiz questions
│   ├── gemini_service.py         # Gemini recommendation & chat integration
│   ├── recommendation_service.py   # Heuristic fallback engine
│   ├── tmdb_service.py               # Real poster/backdrop lookups
│   └── utils.py                        # Placeholder artwork generator
├── templates/
│   ├── index.html              # App shell — login screen, header, footer, nav
│   └── pages/                    # Discover, Quiz, Results, Chat, Watchlist, Profile, Admin
└── static/
    ├── css/style.css           # Custom animations (Tailwind loaded via CDN)
    └── js/app.js                 # All client-side logic, routing & API calls
```

## API reference

| Method | Endpoint | Purpose |
|---|---|---|
| `POST` | `/api/auth/login` | Log in |
| `POST` | `/api/auth/signup` | Create an account |
| `GET` | `/api/movies` | Fetch the full catalog |
| `POST` | `/api/movies` | Add a movie *(admin)* |
| `DELETE` | `/api/movies/<id>` | Remove a movie *(admin)* |
| `POST` | `/api/movies/recommend` | Run the quiz through the AI/heuristic engine |
| `POST` | `/api/chat` | Send a message to the AI chat assistant |
| `POST` | `/api/actions` | Log a user action (internal) |
| `GET` | `/api/admin/actions` | Audit log *(admin)* |
| `GET` | `/api/admin/recommendations` | Saved recommendation history *(admin)* |
| `GET` | `/api/analytics` | Dashboard analytics *(admin)* |

## Admin console

Log in as `goku005` to unlock:
- 📊 Live charts of the most-requested genres and moods
- ➕ A form to add movies straight into the catalog, with automatic poster lookup
- 🗑️ One-click removal of any catalog entry
- 📜 A running audit trail of every login, signup, and recommendation request

## Data notes

- **308 movies**, 233 English + 75 Tamil, every genre carrying 50+ tagged titles.
- The original 12 curated titles ship with a verified YouTube trailer; the
  rest link out to a YouTube search for the title rather than risk an
  incorrect embedded video ID.
- Movie metadata beyond the original 12 (year, rating, runtime, cast) comes
  from general knowledge, not a live database — treat it as a close
  approximation. Poster artwork becomes fully accurate once TMDB is enabled.
- Watchlist, favorites, chat history, and recommendation history live in the
  browser's `localStorage`, scoped per username — nothing sent to the
  server. Users, the catalog, audit logs, and saved recommendation runs live
  in the database.

## Roadmap

- [ ] Verified trailer IDs for the full catalog
- [ ] Server-side sync for watchlist/favorites (schema already scaffolded — see `Favorite` / `UserSettings` in `models.py`)
- [ ] Full TMDB metadata backfill (not just artwork)
- [ ] Pagination on the admin catalog manager

## License

MIT — do whatever you'd like with it.

---

<div align="center">

**Built by Gokul, for cinema lovers 🍿**

</div>
