"""Chat assistant route - port of POST /api/chat from server.ts."""

from flask import Blueprint, request, jsonify, current_app

from models import Movie
from services import gemini_service
from services.recommendation_service import heuristic_chat_reply

chat_bp = Blueprint('chat', __name__, url_prefix='/api')


@chat_bp.route('/chat', methods=['POST'])
def chat():
    data = request.get_json(silent=True) or {}
    messages = data.get('messages')

    if not messages:
        return jsonify({'error': 'Messages are required.'}), 400

    latest_user_msg = messages[-1].get('text', '')
    all_movies = Movie.query.all()

    api_key = current_app.config.get('GEMINI_API_KEY')
    model_name = current_app.config.get('GEMINI_MODEL')

    if api_key:
        try:
            result_obj = gemini_service.generate_chat_reply(api_key, model_name, messages, all_movies)
            text = result_obj.get('text')
            raw_movies = result_obj.get('movies')
            movies_out = None
            if raw_movies:
                movies_out = []
                for index, m in enumerate(raw_movies):
                    genres = m.get('genres') or ['Drama']
                    from services.utils import get_genre_placeholder_image
                    poster_url = m.get('posterUrl') or get_genre_placeholder_image(genres, m.get('title'), 'poster')
                    backdrop_url = m.get('backdropUrl') or get_genre_placeholder_image(genres, m.get('title'), 'backdrop')
                    movies_out.append({
                        'id': f'chat_rec_{index}',
                        'title': m.get('title'),
                        'year': m.get('year') or 2021,
                        'rating': m.get('rating') or 8.0,
                        'runtime': m.get('runtime') or '115 min',
                        'genres': genres,
                        'description': m.get('description') or 'Stunning highly recommended picture.',
                        'fullSynopsis': m.get('fullSynopsis') or m.get('description') or '',
                        'matchPercentage': 95 - index * 4,
                        'explanation': 'Recommended directly via MovieMate Chat Assistant fitting your prompt.',
                        'director': m.get('director') or 'Acclaimed Director',
                        'cast': m.get('cast') or ['Talented Actors'],
                        'posterUrl': poster_url,
                        'backdropUrl': backdrop_url,
                        'trailerUrl': m.get('trailerUrl') or 'YoHD9XEInc0',
                    })
            return jsonify({'text': text, 'movies': movies_out})
        except Exception as e:  # noqa: BLE001
            print(f'Gemini chat assistant failed. fallback to heuristic chat reply: {e}')

    text, movies_out = heuristic_chat_reply(all_movies, latest_user_msg)
    return jsonify({'text': text, 'movies': movies_out})
