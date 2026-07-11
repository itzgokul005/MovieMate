"""
Movie catalog & AI recommendation routes - port of:
  GET    /api/movies
  POST   /api/movies
  DELETE /api/movies/<id>
  POST   /api/movies/recommend
from the original server.ts, including the Gemini-first /
heuristic-fallback recommendation flow.
"""

import json
import time
import uuid
from datetime import datetime

from flask import Blueprint, request, jsonify, current_app

from models import db, Movie, ActionLog, SavedRecommendation, RecommendationHistoryEntry
from services.utils import get_genre_placeholder_image
from services import gemini_service, tmdb_service
from services.recommendation_service import heuristic_recommend

movies_bp = Blueprint('movies', __name__, url_prefix='/api')


@movies_bp.route('/movies', methods=['GET'])
def get_movies():
    movies = Movie.query.all()
    return jsonify([m.to_dict() for m in movies])


@movies_bp.route('/movies', methods=['POST'])
def add_movie():
    data = request.get_json(silent=True) or {}
    title = data.get('title')
    genres = data.get('genres')

    if not title or not genres:
        return jsonify({'error': 'Title and genres are required.'}), 400

    genres_list = genres if isinstance(genres, list) else [genres]
    cast_val = data.get('cast')
    cast_list = cast_val if isinstance(cast_val, list) else ([cast_val] if cast_val else ['Lead Actor'])
    year = int(data.get('year') or datetime.utcnow().year)

    poster_url = data.get('posterUrl')
    backdrop_url = data.get('backdropUrl')
    if not poster_url:
        # Try to find real artwork via TMDB first (if configured), then
        # fall back to generated placeholder art.
        api_key = current_app.config.get('TMDB_API_KEY')
        if tmdb_service.is_configured(api_key):
            tmdb_poster, tmdb_backdrop = tmdb_service.fetch_real_artwork(api_key, title, year)
            poster_url = tmdb_poster
            backdrop_url = backdrop_url or tmdb_backdrop
        if not poster_url:
            poster_url = get_genre_placeholder_image(genres_list, title, 'poster')
        if not backdrop_url:
            backdrop_url = get_genre_placeholder_image(genres_list, title, 'backdrop')

    movie = Movie(
        id=f'm_custom_{int(time.time() * 1000)}_{uuid.uuid4().hex[:6]}',
        title=title,
        year=year,
        rating=float(data.get('rating') or 7.5),
        runtime=data.get('runtime') or '120 min',
        description=data.get('description') or 'Custom added movie description.',
        full_synopsis=data.get('fullSynopsis') or data.get('description') or 'Full movie synopsis.',
        poster_url=poster_url,
        backdrop_url=backdrop_url,
        trailer_url=data.get('trailerUrl') or None,
        director=data.get('director') or 'Unknown Director',
        language=data.get('language') or 'English',
        created_by='admin',
    )
    movie.genres = genres_list
    movie.cast = cast_list

    db.session.add(movie)
    db.session.commit()

    return jsonify(movie.to_dict()), 201


@movies_bp.route('/movies/<movie_id>', methods=['DELETE'])
def delete_movie(movie_id):
    movie = Movie.query.get(movie_id)
    if movie:
        db.session.delete(movie)
        db.session.commit()
    return jsonify({'success': True, 'id': movie_id})


@movies_bp.route('/movies/recommend', methods=['POST'])
def recommend_movies():
    data = request.get_json(silent=True) or {}
    answers = data.get('answers')
    username = data.get('username') or 'Guest'

    if not answers:
        return jsonify({'error': 'Answers are required.'}), 400

    db.session.add(RecommendationHistoryEntry(
        mood=answers.get('mood'),
        watch_with=answers.get('watchWith'),
        genres_json=json.dumps(answers.get('genres') or []),
    ))

    all_movies = Movie.query.all()
    api_key = current_app.config.get('GEMINI_API_KEY')
    model_name = current_app.config.get('GEMINI_MODEL')

    finalized_results = None
    used_gemini = False

    if api_key:
        try:
            raw_results = gemini_service.generate_recommendations(api_key, model_name, answers, all_movies)
            finalized_results = []
            for index, movie in enumerate(raw_results):
                genres = movie.get('genres') or ['Drama']
                poster_url = movie.get('posterUrl') or get_genre_placeholder_image(genres, movie.get('title'), 'poster')
                backdrop_url = movie.get('backdropUrl') or get_genre_placeholder_image(genres, movie.get('title'), 'backdrop')
                finalized_results.append({
                    'id': f'rec_{int(time.time() * 1000)}_{index}',
                    'title': movie.get('title'),
                    'year': movie.get('year') or 2020,
                    'rating': movie.get('rating') or 7.5,
                    'runtime': movie.get('runtime') or '120 min',
                    'genres': genres,
                    'description': movie.get('description'),
                    'fullSynopsis': movie.get('fullSynopsis') or movie.get('description'),
                    'matchPercentage': movie.get('matchPercentage') or (90 - index * 3),
                    'explanation': movie.get('explanation') or f"Fits your selected genres of {', '.join(genres)}.",
                    'director': movie.get('director') or 'Unknown Director',
                    'cast': movie.get('cast') or ['Acclaimed Cast'],
                    'posterUrl': poster_url,
                    'backdropUrl': backdrop_url,
                    'trailerUrl': movie.get('trailerUrl') or 'YoHD9XEInc0',
                    'createdBy': 'system',
                })
            used_gemini = True
        except Exception as e:  # noqa: BLE001
            print(f'Gemini Recommendation failed, fallback to local algorithm: {e}')
            finalized_results = None

    if finalized_results is None:
        finalized_results = heuristic_recommend(all_movies, answers)

    db.session.add(SavedRecommendation(
        username=username,
        quiz_answers_json=json.dumps(answers),
        recommended_movies_json=json.dumps(
            [{'id': m['id'], 'title': m['title'], 'rating': m['rating'], 'year': m['year']} for m in finalized_results]
        ),
    ))
    db.session.add(ActionLog(
        username=username,
        action_type='quiz_recommendations_gemini' if used_gemini else 'quiz_recommendations_fallback',
        description=(
            f"Generated {len(finalized_results)} "
            f"{'Gemini' if used_gemini else 'dynamic'} movie recommendations matching "
            f"mood: \"{answers.get('mood')}\", experience: \"{answers.get('experience')}\"."
        ),
    ))
    db.session.commit()

    return jsonify(finalized_results)
