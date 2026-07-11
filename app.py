"""
MovieMate - Flask Application Entrypoint
=========================================
Python/Flask rebuild of the original React + TypeScript + Node.js MovieMate
project. Serves the single-page-style UI (templates/index.html) and exposes
the same JSON REST API surface as the original Express server:

    POST   /api/auth/login
    POST   /api/auth/signup
    POST   /api/actions
    GET    /api/admin/actions
    GET    /api/admin/recommendations
    GET    /api/analytics
    GET    /api/movies
    POST   /api/movies
    DELETE /api/movies/<id>
    POST   /api/movies/recommend
    POST   /api/chat

Run locally:
    pip install -r requirements.txt
    cp .env.example .env   # then fill in GEMINI_API_KEY
    python app.py
"""

import os
from flask import Flask, render_template
from dotenv import load_dotenv

load_dotenv()

from config import config_by_name
from models import db, User, Movie
from services.data import CURATED_MOVIES, QUESTIONS, GENRE_DESCRIPTIONS

from routes.auth import auth_bp
from routes.actions import actions_bp
from routes.admin import admin_bp
from routes.movies import movies_bp
from routes.chat import chat_bp


def create_app(env_name=None):
    app = Flask(__name__, static_folder='static', template_folder='templates')

    env_name = env_name or os.environ.get('FLASK_ENV', 'production')
    app.config.from_object(config_by_name.get(env_name, config_by_name['production']))

    db.init_app(app)

    app.register_blueprint(auth_bp)
    app.register_blueprint(actions_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(movies_bp)
    app.register_blueprint(chat_bp)

    with app.app_context():
        os.makedirs(os.path.join(app.root_path, 'instance'), exist_ok=True)
        db.create_all()
        _seed_database()

    @app.route('/')
    def index():
        return render_template(
            'index.html',
            questions=QUESTIONS,
            genre_descriptions=GENRE_DESCRIPTIONS,
        )

    # SPA-style catch-all: the original app never uses real browser routes
    # (navigation is handled entirely client-side via React state), so any
    # unmatched non-API path just re-serves the same shell.
    @app.route('/<path:_path>')
    def catch_all(_path):
        if _path.startswith('api/'):
            from flask import abort
            abort(404)
        return render_template(
            'index.html',
            questions=QUESTIONS,
            genre_descriptions=GENRE_DESCRIPTIONS,
        )

    @app.cli.command('fetch-posters')
    def fetch_posters_command():
        """
        Backfill real poster/backdrop artwork from TMDB for every movie in
        the catalog (requires TMDB_API_KEY to be set in .env).

        Usage:
            flask --app app.py fetch-posters
        """
        from services import tmdb_service

        api_key = app.config.get('TMDB_API_KEY')
        if not tmdb_service.is_configured(api_key):
            print('TMDB_API_KEY is not set in your .env file.')
            print('Get a free key at https://www.themoviedb.org/settings/api and try again.')
            return

        movies = Movie.query.all()
        print(f'Looking up real artwork for {len(movies)} movies on TMDB...')

        def _progress(idx, total, title, found):
            status = 'found' if found else 'no match'
            print(f'  [{idx}/{total}] {title} - {status}')

        updated, total = tmdb_service.backfill_all_movies(api_key, movies, on_progress=_progress)
        db.session.commit()
        print(f'Done. Updated {updated} of {total} movies with real TMDB artwork.')

    return app


def _seed_database():
    """Seed the built-in admin account and curated movie catalog exactly
    once, mirroring the initial in-memory state of the original server.ts."""
    if not User.query.filter_by(username='goku005').first():
        admin = User(
            username='goku005',
            name='Goku',
            email='goku@moviemate.com',
            role='admin',
        )
        admin.set_password('goku005@')
        db.session.add(admin)

    if Movie.query.count() == 0:
        for movie_data in CURATED_MOVIES:
            movie = Movie(
                id=movie_data['id'],
                title=movie_data['title'],
                year=movie_data['year'],
                rating=movie_data['rating'],
                runtime=movie_data['runtime'],
                description=movie_data['description'],
                full_synopsis=movie_data['fullSynopsis'],
                poster_url=movie_data['posterUrl'],
                backdrop_url=movie_data['backdropUrl'],
                trailer_url=movie_data['trailerUrl'],
                director=movie_data['director'],
                language=movie_data.get('language', 'English'),
                created_by=movie_data['createdBy'],
            )
            movie.genres = movie_data['genres']
            movie.cast = movie_data['cast']
            db.session.add(movie)

    db.session.commit()


app = create_app()

if __name__ == '__main__':
    port = app.config.get('PORT', 5000)
    app.run(host='0.0.0.0', port=port, debug=app.config.get('DEBUG', False))
