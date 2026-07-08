"""
Shared helper utilities.

`get_genre_placeholder_image` returns a poster/backdrop image URL for a
movie that is missing explicit artwork (whether it's a Gemini
recommendation, a user-added catalog entry, or a fallback for a broken
external URL).

We use placehold.co (a simple, dependency-free "generate an image from a
color + text" service, no API key or specific photo ID required) rather
than hot-linking to specific TMDB/Unsplash photo IDs, because guessing a
real numeric TMDB path or Unsplash photo slug without verifying it against
the live API tends to produce broken/404 images. This guarantees every
poster and backdrop always renders, styled to loosely match the genre.
"""

from urllib.parse import quote

# genre -> (background hex, text hex) - tuned to the app's cinematic dark
# theme (red / purple / cyan accents on near-black backgrounds).
_GENRE_PALETTE = {
    'Sci-Fi': ('0f172a', '22d3ee'),
    'Space': ('0f172a', '22d3ee'),
    'Horror': ('1a0505', 'ef4444'),
    'Thriller': ('1a0505', 'ef4444'),
    'Comedy': ('1a1500', 'facc15'),
    'Romance': ('1a0a14', 'f472b6'),
    'Drama': ('120a1a', 'a78bfa'),
    'Fantasy': ('0a1a12', '34d399'),
    'Animation': ('0a1a12', '34d399'),
    'Mystery': ('120a1a', 'a78bfa'),
    'Crime': ('1a0505', 'ef4444'),
    'Action': ('1a0808', 'e50914'),
    'Adventure': ('081a14', '2dd4bf'),
}
_DEFAULT_PALETTE = ('111625', '6c63ff')


def _palette_for(genres):
    for g in genres or []:
        if g in _GENRE_PALETTE:
            return _GENRE_PALETTE[g]
    return _DEFAULT_PALETTE


def get_genre_placeholder_image(genres, title, image_type='poster'):
    genres = genres or []
    bg, fg = _palette_for(genres)
    label = quote((title or 'MovieMate')[:40])
    size = '600x900' if image_type == 'poster' else '1200x600'
    return f'https://placehold.co/{size}/{bg}/{fg}?text={label}&font=roboto'
