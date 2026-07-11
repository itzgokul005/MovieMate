"""
MovieMate - Flask Configuration
--------------------------------
Central configuration for the Flask application. Reads settings from
environment variables (loaded from `.env` by python-dotenv in app.py).

Database:
    By default the app uses a local SQLite file at instance/moviemate.db.
    To use MySQL instead, set the DATABASE_URL environment variable, e.g.:

        DATABASE_URL=mysql+pymysql://user:password@localhost:3306/moviemate

    (requires `pip install pymysql`)
"""

import os
from pathlib import Path
from datetime import timedelta

basedir = os.path.abspath(os.path.dirname(__file__))

# Build an OS-safe SQLite URI. On Windows, os.path.join() produces
# backslashes (e.g. C:\Users\...), which SQLAlchemy's sqlite dialect does
# NOT parse correctly inside a `sqlite:///` URI - it silently fails with
# "unable to open database file". Path(...).as_posix() always gives
# forward slashes, which works correctly on Windows, macOS, and Linux.
_db_path = Path(basedir) / 'instance' / 'moviemate.db'
_default_sqlite_uri = f"sqlite:///{_db_path.as_posix()}"


class Config:
    # --- Core Flask settings ---
    SECRET_KEY = os.environ.get('SECRET_KEY', 'moviemate-dev-secret-key-change-in-production')

    # --- Database settings (SQLite by default, MySQL-ready) ---
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL', _default_sqlite_uri)
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        'pool_pre_ping': True,
    }

    # --- Session / Auth settings ---
    PERMANENT_SESSION_LIFETIME = timedelta(days=7)
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'

    # --- Gemini API ---
    GEMINI_API_KEY = os.environ.get('GEMINI_API_KEY', '')
    GEMINI_MODEL = os.environ.get('GEMINI_MODEL', 'gemini-3.5-flash')

    # --- TMDB API (optional - enables real movie poster/backdrop artwork) ---
    # Get a free key at https://www.themoviedb.org/settings/api
    TMDB_API_KEY = os.environ.get('TMDB_API_KEY', '')

    # --- App metadata ---
    APP_URL = os.environ.get('APP_URL', 'http://localhost:5000')
    PORT = int(os.environ.get('PORT', 5000))


class DevelopmentConfig(Config):
    DEBUG = True


class ProductionConfig(Config):
    DEBUG = False


config_by_name = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
}
