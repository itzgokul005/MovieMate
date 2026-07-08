"""
Rule-based / heuristic recommendation & chatbot fallback logic.

This is a direct port of the fallback branches in the original server.ts
(used whenever the Gemini API is unavailable or a call fails), so that the
"local heuristic engine" behaves identically to the Node.js version.
"""

import random


def _parse_runtime_minutes(runtime_str):
    try:
        digits = ''.join(ch for ch in runtime_str if ch.isdigit())
        return int(digits) if digits else 100
    except (TypeError, ValueError):
        return 100


def heuristic_recommend(movies, answers):
    """
    movies: list of Movie ORM objects
    answers: dict with keys mood, watchWith, genres, duration, experience, preference
    Returns: list[dict] of up to 8 movie dicts with matchPercentage + explanation,
             sorted best-match first (mirrors the Express fallback algorithm).
    """
    answer_genres = answers.get('genres') or []
    duration = answers.get('duration', '')
    experience = answers.get('experience', '')
    preference = answers.get('preference', '')
    mood = answers.get('mood', '')
    watch_with = answers.get('watchWith', '')

    scored = []
    for m in movies:
        score = 50
        m_genres = m.genres

        matched_genres = [g for g in m_genres if g in answer_genres]
        score += len(matched_genres) * 15

        runtime_mins = _parse_runtime_minutes(m.runtime)
        if duration == 'Under 90 minutes':
            if runtime_mins < 90:
                score += 15
            elif runtime_mins > 120:
                score -= 15
        elif duration == '90–120 minutes':
            if 90 <= runtime_mins <= 120:
                score += 15
        elif duration == 'Over 2 hours':
            if runtime_mins > 120:
                score += 15
            elif runtime_mins < 90:
                score -= 10
        else:
            score += 10

        if experience == 'Mind-Blowing' and ('Sci-Fi' in m_genres or 'Mystery' in m_genres):
            score += 15
        elif experience == 'Funny' and 'Comedy' in m_genres:
            score += 15
        elif experience == 'Thrilling' and any(g in m_genres for g in ('Thriller', 'Crime', 'Action')):
            score += 15
        elif experience == 'Emotional' and 'Drama' in m_genres:
            score += 15
        elif experience == 'Feel-Good' and any(g in m_genres for g in ('Animation', 'Comedy')):
            score += 15

        if preference == 'IMDb Top Rated' and m.rating >= 8.5:
            score += 20
        elif preference == 'Oscar Winners' and m.title in ('Parasite', 'The Dark Knight', 'Whiplash', 'Interstellar'):
            score += 20
        elif preference == 'Plot Twists' and m.title in ('Inception', 'Parasite', 'Get Out'):
            score += 20
        elif preference == 'Space Movies' and (m.title in ('Interstellar', 'Inception') or 'Sci-Fi' in m_genres):
            score += 20

        score += random.randint(0, 7)
        match_percentage = min(99, max(75, int(score)))
        scored.append((m, match_percentage))

    scored.sort(key=lambda pair: pair[1], reverse=True)
    top = scored[:min(8, len(scored))]

    results = []
    for m, match_val in top:
        explanation = f"Perfect option matching your chosen genres ({', '.join(m.genres[:2])}). "
        if mood:
            explanation += f'It fits your "{mood}" mood perfectly. '
        if experience:
            explanation += f'Delivers a truly "{experience}" spectacle watching {watch_with.lower() if watch_with else "with anyone"}.'
        results.append(m.to_dict(match_percentage=match_val, explanation=explanation))

    return results


def heuristic_chat_reply(movies, message_text):
    """Returns (text, matched_movie_dicts) mirroring the Express fallback chatbot."""
    msg_lower = message_text.lower()
    matched = []

    if any(k in msg_lower for k in ('inception', 'sci-fi', 'scifi', 'science')):
        text = ('Ah, a classic Sci-Fi interest! Since you love exploring mind-bending concepts, '
                'here are some stellar recommendations from our database. **Interstellar** and '
                "**Inception** represent Nolan's pinnacle of philosophical, larger-than-life "
                'space-time puzzles. Let me know if you want detailed trivia on either of them!')
        matched = [m for m in movies if 'Sci-Fi' in m.genres][:3]
    elif any(k in msg_lower for k in ('funny', 'comedy', 'laugh')):
        text = ('Need a good laugh? I highly recommend checking out some brilliant whimsical dark '
                'comedies like **Knives Out** or the delightful symmetrical aesthetics of '
                '**The Grand Budapest Hotel**! They offer fantastic cast performances and sharp '
                'writing to brighten your night.')
        matched = [m for m in movies if 'Comedy' in m.genres][:3]
    elif any(k in msg_lower for k in ('scary', 'horror', 'ghost')):
        text = ('Looking for some spooky thrills? Check out **The Conjuring** for a bone-chilling '
                'supernatural haunting experience or **Get Out** for Jordan Peele\'s masterclass in '
                'tense, psychological satire. Grab some popcorn and turn the lights off!')
        matched = [m for m in movies if 'Horror' in m.genres or 'Thriller' in m.genres][:2]
    elif any(k in msg_lower for k in ('best', 'top rated', 'imdb')):
        text = ('Here is our crown-jewel selection of top-rated IMDb and Oscar gems! These films '
                'boast amazing director scores and universally praised performances.')
        matched = sorted(movies, key=lambda m: m.rating, reverse=True)[:3]
    else:
        text = (
            "Welcome to MovieMate AI! I can suggest movies based on your mood, find hidden gems, "
            "or recommend films similar to your favorites.\n\n"
            "Try asking me:\n"
            '- **"Recommend movies like Inception"**\n'
            '- **"What are some good funny comedies?"**\n'
            '- **"Tell me the top rated movies in the house"**\n'
            '- **"Spooky horror movies for tonight"**'
        )
        matched = movies[:2]

    movie_dicts = []
    for idx, m in enumerate(matched):
        movie_dicts.append(m.to_dict(
            match_percentage=98 - idx * 4,
            explanation=f'Matched of user query for {message_text}.'
        ))

    return text, movie_dicts
