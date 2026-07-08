"""
Gemini AI Service
-----------------
Python port of the Gemini SDK usage found in the original server.ts
(`@google/genai`'s GoogleGenAI client). Uses Google's official
`google-genai` Python SDK (`pip install google-genai`).

Two capabilities are exposed, mirroring the two Express endpoints:
  - generate_recommendations(...)  -> POST /api/movies/recommend
  - generate_chat_reply(...)       -> POST /api/chat

Both fail soft: on any error (missing key, network issue, malformed
response) they raise, and the calling route falls back to the local
heuristic engine in recommendation_service.py - exactly like the
try/catch fallback in the original Node.js server.
"""

import json

_client = None
_client_initialized = False


def _get_client(api_key, model_name):
    """Lazily construct (and cache) the Gemini client."""
    global _client, _client_initialized
    if _client_initialized:
        return _client

    _client_initialized = True
    if not api_key or api_key == 'MY_GEMINI_API_KEY':
        print('Gemini API Key missing or default placeholder found. Using local heuristic recommendations.')
        _client = None
        return None

    try:
        from google import genai
        _client = genai.Client(
            api_key=api_key,
            http_options={'headers': {'User-Agent': 'aistudio-build'}},
        )
        print('Gemini API client initialized successfully.')
    except Exception as e:  # noqa: BLE001
        print(f'Error initializing Gemini client: {e}')
        _client = None

    return _client


def _movie_response_schema(include_match_fields=True):
    """Builds the structured-output schema matching the Movie shape used
    by the original TS `responseSchema` (Type.OBJECT with Movie properties)."""
    from google.genai import types

    properties = {
        'title': types.Schema(type=types.Type.STRING),
        'year': types.Schema(type=types.Type.INTEGER),
        'rating': types.Schema(type=types.Type.NUMBER),
        'runtime': types.Schema(type=types.Type.STRING),
        'genres': types.Schema(type=types.Type.ARRAY, items=types.Schema(type=types.Type.STRING)),
        'description': types.Schema(type=types.Type.STRING),
        'fullSynopsis': types.Schema(type=types.Type.STRING),
        'director': types.Schema(type=types.Type.STRING),
        'cast': types.Schema(type=types.Type.ARRAY, items=types.Schema(type=types.Type.STRING)),
        'posterUrl': types.Schema(type=types.Type.STRING),
        'backdropUrl': types.Schema(type=types.Type.STRING),
        'trailerUrl': types.Schema(type=types.Type.STRING),
    }
    required = ['title', 'year', 'rating', 'genres', 'description', 'director']

    if include_match_fields:
        properties['matchPercentage'] = types.Schema(type=types.Type.INTEGER)
        properties['explanation'] = types.Schema(type=types.Type.STRING)
        required += ['runtime', 'fullSynopsis', 'matchPercentage', 'explanation', 'cast']

    return types.Schema(type=types.Type.OBJECT, properties=properties, required=required)


def generate_recommendations(api_key, model_name, answers, catalog_movies):
    """
    answers: dict (mood, watchWith, genres, duration, experience, preference)
    catalog_movies: list of Movie ORM objects (used as in-app context)
    Returns: list[dict] Movie-shaped recommendation objects (6-8 movies).
    Raises on any failure so the caller can fall back to heuristics.
    """
    from google.genai import types

    client = _get_client(api_key, model_name)
    if client is None:
        raise RuntimeError('Gemini client unavailable')

    catalog_context = json.dumps([
        {'title': m.title, 'genres': m.genres, 'description': m.description, 'year': m.year, 'rating': m.rating}
        for m in catalog_movies
    ])

    prompt_text = f"""
        You are "MovieMate AI", a premium, superintelligent movie recommendation system.
        Based on these preferences:
        - Mood: {answers.get('mood')}
        - Watching with: {answers.get('watchWith')}
        - Preferred Genres: {', '.join(answers.get('genres') or [])}
        - Runtime limit: {answers.get('duration')}
        - Desired experience: {answers.get('experience')}
        - Special preferences: {answers.get('preference')}

        Your job is to search the entire world of movies and recommend exactly 6 to 8 highly relevant movies.

        Rules:
        1. Always recommend real, famous, or critically acclaimed movies.
        2. Prefer or include relevant matches from this in-app database if they fit well:
           {catalog_context}
        3. For each recommended movie, calculate a Match Percentage (between 78% and 99%) and write a highly specific, personalized 'explanation' explaining how it satisfies the user's selected answers (e.g. why it matches their mood of "{answers.get('mood')}" and experience of "{answers.get('experience')}").
        4. Provide accurate information: release year, IMDb rating, exact runtime, genres, short description, robust fullSynopsis, director, and actor cast array.
        5. Provide a valid YouTube trailer video ID if possible (like "zSWdZVtXT7U" or "YoHD9XEInc0").
        6. Set 'posterUrl' and 'backdropUrl'. If you recommend one of our db movies, keep its exact image URLs or return custom high-quality Unsplash keywords or TMDB paths if you know them.

        Analyze and return the recommendation result array in high accuracy.
    """

    response_schema = types.Schema(
        type=types.Type.ARRAY,
        items=_movie_response_schema(include_match_fields=True),
    )

    response = client.models.generate_content(
        model=model_name,
        contents=prompt_text,
        config=types.GenerateContentConfig(
            response_mime_type='application/json',
            system_instruction=(
                'You are the core intelligence of movie recommendation. Always return a perfectly '
                'structured JSON array adhering directly to the Movie model definition with '
                'customized explanation reasons.'
            ),
            response_schema=response_schema,
        ),
    )

    results = json.loads((response.text or '[]').strip())
    return results


def generate_chat_reply(api_key, model_name, messages, catalog_movies):
    """
    messages: list of {sender, text} dicts (only the last user message is used,
              matching the original server.ts behavior)
    Returns: dict {"text": str, "movies": list[dict] | None}
    """
    from google.genai import types

    client = _get_client(api_key, model_name)
    if client is None:
        raise RuntimeError('Gemini client unavailable')

    latest_user_msg = messages[-1]['text'] if messages else ''

    catalog_context = json.dumps([
        {'id': m.id, 'title': m.title, 'genres': m.genres, 'rating': m.rating, 'year': m.year}
        for m in catalog_movies
    ])

    prompt_text = f"""
        You are "MovieMate AI", an incredibly friendly, knowledgeable, Netflix-style cinephile AI chatbot.

        Capabilities:
        - Recommend movies based on user mood, preferences, description, or cast.
        - Suggest movies similar to other movies.
        - Explain why a movie matches.
        - Talk with deep cinema passion.

        Available Movies in current Catalog list:
        {catalog_context}

        Rule:
        If you recommend or talk about movies, and you decide to output a list of Recommended movies, represent them clearly.
        If you decide to output movies, return them alongside your conversational text in standard format.
        Please structure your Response in a JSON format containing:
        1. "text": The markdown-formatted response string replying to the user's message. Explain recommendations passionately, keep formatting clean.
        2. "movies": An optional array of recommended movie objects (max 4) that matches the context, adhering directly to our schema. Ensure you generate or match accurate info. If they ask about some real movie (e.g., Inception, Gladiator, Matrix), fetch its correct metadata (cast, year, director, rating) and return it in the "movies" array! Include Unsplash placeholders or movie visual URLs if you know them.

        The user said: "{latest_user_msg}"
        Response formatted in JSON:
    """

    response_schema = types.Schema(
        type=types.Type.OBJECT,
        properties={
            'text': types.Schema(type=types.Type.STRING),
            'movies': types.Schema(type=types.Type.ARRAY, items=_movie_response_schema(include_match_fields=False)),
        },
        required=['text'],
    )

    response = client.models.generate_content(
        model=model_name,
        contents=prompt_text,
        config=types.GenerateContentConfig(
            response_mime_type='application/json',
            system_instruction=(
                'You are MovieMate AI. Analyze conversation requests, answer them creatively with '
                'Cinema details. Return a JSON object with "text" and optional "movies" keys.'
            ),
            response_schema=response_schema,
        ),
    )

    result_obj = json.loads(response.text or '{"text": ""}')
    return result_obj
