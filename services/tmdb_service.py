"""
TMDB (The Movie Database) integration - optional, legitimate source of
real movie poster/backdrop artwork.

Why TMDB and not scraped/hotlinked images: TMDB's public API is the
standard, ToS-compliant way apps like this display real poster art -
it's free to sign up for, explicitly meant for this kind of use, and
returns official, correctly-attributed images. Get a free key at:
https://www.themoviedb.org/settings/api

If no key is configured (TMDB_API_KEY empty), every function here is a
no-op and the app keeps using the generated placeholder artwork from
services/utils.py - the app is fully functional either way.
"""

import time
import requests

_BASE_URL = 'https://api.themoviedb.org/3'
_IMG_BASE = 'https://image.tmdb.org/t/p'


def is_configured(api_key):
    return bool(api_key)


def search_movie(api_key, title, year=None, timeout=8):
    """
    Looks up a movie by title (+ optional year) on TMDB.
    Returns a dict {poster_path, backdrop_path, tmdb_id} or None if not found
    or the request failed for any reason (network, rate limit, bad key, etc).
    """
    if not api_key:
        return None
    try:
        params = {'api_key': api_key, 'query': title, 'include_adult': 'false'}
        if year:
            params['year'] = year
        resp = requests.get(f'{_BASE_URL}/search/movie', params=params, timeout=timeout)
        if resp.status_code != 200:
            return None
        results = resp.json().get('results') or []
        if not results:
            return None
        top = results[0]
        return {
            'tmdb_id': top.get('id'),
            'poster_path': top.get('poster_path'),
            'backdrop_path': top.get('backdrop_path'),
        }
    except requests.RequestException:
        return None


def poster_url(poster_path, size='w600_and_h900_bestv2'):
    if not poster_path:
        return None
    return f'{_IMG_BASE}/{size}{poster_path}'


def backdrop_url(backdrop_path, size='original'):
    if not backdrop_path:
        return None
    return f'{_IMG_BASE}/{size}{backdrop_path}'


def fetch_real_artwork(api_key, title, year=None):
    """Convenience helper: returns (poster_url, backdrop_url) or (None, None)."""
    match = search_movie(api_key, title, year)
    if not match:
        return None, None
    return poster_url(match.get('poster_path')), backdrop_url(match.get('backdrop_path'))


def backfill_all_movies(api_key, movies, delay=0.15, on_progress=None):
    """
    Iterates a list of Movie ORM objects, looks each one up on TMDB, and
    updates .poster_url / .backdrop_url in place when a match is found.
    Caller is responsible for committing the session afterwards.
    Returns (updated_count, total_count).
    """
    updated = 0
    total = len(movies)
    for idx, movie in enumerate(movies):
        p_url, b_url = fetch_real_artwork(api_key, movie.title, movie.year)
        if p_url:
            movie.poster_url = p_url
            if b_url:
                movie.backdrop_url = b_url
            updated += 1
        if on_progress:
            on_progress(idx + 1, total, movie.title, bool(p_url))
        time.sleep(delay)  # gentle on TMDB's rate limits
    return updated, total
