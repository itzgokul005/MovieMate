# MovieMate — Flask Edition

A pixel-for-pixel Python/Flask rebuild of the original **MovieMate** React +
TypeScript + Node.js application. Same look, same navigation, same AI-driven
recommendation logic and chat assistant — now running on Flask, Jinja2,
SQLAlchemy and vanilla JavaScript instead of React/Express.

## What changed vs. the original

| Layer | Original | Flask Edition |
|---|---|---|
| UI rendering | React components (JSX) | Jinja2 templates + vanilla JS (same Tailwind classes, same markup structure) |
| Client state | React `useState`/`useEffect` | A small `State` object + `localStorage`, mirroring the same persistence keys the original used (profile, watchlist, favorites, chat, history) |
| Server | Express (`server.ts`) | Flask blueprints (`routes/`) with an identical REST API surface |
| Data | In-memory JS arrays | SQLite via SQLAlchemy (MySQL-ready — see below) |
| Auth | Plaintext password checks | Same login/signup flow, but passwords are hashed with Werkzeug for security |
| AI | `@google/genai` (Node SDK) | `google-genai` (Python SDK), same prompts/schemas, same heuristic fallback when no API key is configured |
| Charts (Admin) | Recharts | Chart.js (closest vanilla-JS equivalent; same bar-chart visuals) |
| Movie catalog | 12 curated titles | **308 movies** (233 English + 75 Tamil), 50+ tagged per genre across all 12 genres, with a language filter on the Discover page |
| Poster art | N/A | Optional real posters via the **TMDB API** (see below); generated placeholder art otherwise |

Nothing about the visual design, navigation flow, quiz logic, recommendation
scoring, or feature set was intentionally changed.

## Real movie posters (TMDB)

Every movie ships with generated placeholder art by default, so the app
works immediately with zero setup. To show **real official poster and
backdrop artwork** instead:

1. Get a free API key at https://www.themoviedb.org/settings/api
2. Add it to `.env`:
   ```
   TMDB_API_KEY=your_key_here
   ```
3. Run the one-time backfill command:
   ```bash
   flask --app app.py fetch-posters
   ```
   This looks up every movie in your catalog on TMDB and updates its
   poster/backdrop URLs in the database. It only needs to be run once
   (or again after adding a large batch of new movies) — takes a couple
   of minutes for the full 308-movie catalog. New movies added later via
   the Admin panel are looked up automatically at the moment they're added,
   if `TMDB_API_KEY` is set.

Without a TMDB key, the app is fully functional — it just uses
generated color-coded placeholder art (movie title on a genre-tinted
background) instead of real posters.

## Trailers

Only the original 12 curated movies ship with a verified YouTube trailer
ID. The other movies added in the catalog expansion link out to a YouTube
search for that title instead of guessing at a video ID (a wrong/fake
embedded ID would be worse than no embed at all).


## Project structure

```
moviemate_flask/
├── app.py                  # App factory, DB seeding, page routes
├── config.py                # Environment-driven configuration
├── models.py                 # SQLAlchemy models (User, Movie, ActionLog, ...)
├── requirements.txt
├── .env.example
├── routes/
│   ├── auth.py               # /api/auth/login, /api/auth/signup
│   ├── movies.py              # /api/movies*, /api/movies/recommend
│   ├── chat.py                 # /api/chat
│   ├── actions.py               # /api/actions
│   └── admin.py                  # /api/admin/*, /api/analytics
├── services/
│   ├── data.py                # Curated movie catalog + quiz question seed data
│   ├── gemini_service.py       # Gemini API integration (recommend + chat)
│   ├── recommendation_service.py  # Heuristic fallback engine
│   └── utils.py                 # Genre-based placeholder image helper
├── templates/
│   ├── index.html             # App shell (login screen + header/footer/nav)
│   └── pages/                  # One partial per SPA "page" (home, quiz, results, chat, watchlist, profile, admin)
└── static/
    ├── css/style.css           # Custom animations/scrollbar (Tailwind loaded via CDN)
    └── js/app.js                # All client-side logic (routing, API calls, rendering)
```

## Setup

```bash
cd moviemate_flask
python3 -m venv venv && source venv/bin/activate   # optional but recommended
pip install -r requirements.txt

cp .env.example .env
# then edit .env and paste in your GEMINI_API_KEY
```

## Run it

```bash
python app.py
```

Visit **http://localhost:5000**. On first run the app automatically creates
`instance/moviemate.db` (SQLite) and seeds:

- The admin account — username `goku005`, password `goku005@`
- The full 308-movie catalog (English + Tamil), 50+ per genre

Sign up for a normal account from the "Create Account" tab, or log in as the
admin to reach the Admin Console (analytics, catalog manager, audit log).

## Using MySQL instead of SQLite

1. `pip install pymysql`
2. In `.env`, set:
   ```
   DATABASE_URL=mysql+pymysql://user:password@localhost:3306/moviemate
   ```
3. Create the `moviemate` database in MySQL first (`CREATE DATABASE moviemate;`) — the app will create the tables for you on first run.

## Gemini AI

Set `GEMINI_API_KEY` in `.env` to enable live AI-generated recommendations
and chat replies (matching the original's Gemini-first design). **If the key
is missing or invalid, MovieMate automatically falls back to the built-in
heuristic recommendation engine and rule-based chat assistant** — exactly
like the original Node.js server did — so the app is always fully
functional either way.

> ⚠️ **Never commit your real API key.** `.env` is already in `.gitignore`.
> If a key was ever pasted into a chat, a doc, or a public repo, treat it as
> compromised and regenerate it from https://aistudio.google.com/apikey.

## Notes on data persistence

- **Server-side (SQLite/MySQL):** users, the movie catalog, the admin audit
  log, and saved recommendation runs (used to power `/api/analytics`).
- **Client-side (`localStorage`, scoped per username):** watchlist,
  favorites, chat history, and recommendation history shown on the Profile
  page — this matches the original React app's behavior exactly, which
  never sent this data to the backend either.

## Known intentional substitutions

Per the migration brief, a couple of pieces have no direct 1:1 Flask/vanilla-JS
equivalent and were swapped for the closest faithful alternative without
changing what the user sees or does:

- **Recharts → Chart.js** for the two Admin dashboard bar charts.
- **Framer Motion → CSS transitions** for the login screen's subtle animations.

## Data accuracy note

The 292 movies added beyond the original 12 (titles, years, ratings,
runtimes, directors, cast) were compiled from general knowledge rather than
a live movie database, so treat ratings/runtimes as close approximations,
not verified figures. Turning on TMDB (above) replaces the artwork with
real data but doesn't overwrite the text metadata already in SQLite — if
you want fully verified metadata too, that would need a further pass
pulling title/year/rating/synopsis from the TMDB API as well as images.
