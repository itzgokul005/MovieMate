"""
MovieMate - SQLAlchemy Models
-----------------------------
Mirrors the original in-memory Node.js/Express data structures
(usersStore, customMovies, loggedActions, savedRecommendations,
trackRecHistory) as persistent SQLAlchemy tables.
"""

import json
import uuid
from datetime import datetime

from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()


def _gen_id(prefix: str) -> str:
    return f"{prefix}_{uuid.uuid4().hex[:12]}"


class User(db.Model, UserMixin):
    """Registered MovieMate users (incl. the built-in 'goku005' admin)."""
    __tablename__ = 'users'

    id = db.Column(db.String(64), primary_key=True, default=lambda: _gen_id('u'))
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), nullable=True)
    role = db.Column(db.String(20), nullable=False, default='user')  # 'user' | 'admin'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def set_password(self, raw_password: str):
        self.password_hash = generate_password_hash(raw_password)

    def check_password(self, raw_password: str) -> bool:
        return check_password_hash(self.password_hash, raw_password)

    def to_public_dict(self):
        return {
            'username': self.username,
            'role': self.role,
            'name': self.name,
            'email': self.email,
        }


class Movie(db.Model):
    """Curated + admin-added movies (customMovies in the original server)."""
    __tablename__ = 'movies'

    id = db.Column(db.String(64), primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    year = db.Column(db.Integer, default=2020)
    rating = db.Column(db.Float, default=7.5)
    runtime = db.Column(db.String(32), default='120 min')
    genres_json = db.Column(db.Text, default='[]')  # JSON list of strings
    description = db.Column(db.Text, default='')
    full_synopsis = db.Column(db.Text, default='')
    poster_url = db.Column(db.Text, default='')
    backdrop_url = db.Column(db.Text, default='')
    trailer_url = db.Column(db.String(255), default='')
    director = db.Column(db.String(255), default='Unknown Director')
    cast_json = db.Column(db.Text, default='[]')  # JSON list of strings
    language = db.Column(db.String(32), default='English')  # e.g. 'English', 'Tamil'
    created_by = db.Column(db.String(32), default='system')  # 'admin' | 'system'

    @property
    def genres(self):
        return json.loads(self.genres_json or '[]')

    @genres.setter
    def genres(self, value):
        self.genres_json = json.dumps(value if isinstance(value, list) else [value])

    @property
    def cast(self):
        return json.loads(self.cast_json or '[]')

    @cast.setter
    def cast(self, value):
        self.cast_json = json.dumps(value if isinstance(value, list) else [value])

    def to_dict(self, match_percentage=None, explanation=None):
        data = {
            'id': self.id,
            'title': self.title,
            'year': self.year,
            'rating': self.rating,
            'runtime': self.runtime,
            'genres': self.genres,
            'description': self.description,
            'fullSynopsis': self.full_synopsis,
            'posterUrl': self.poster_url,
            'backdropUrl': self.backdrop_url,
            'trailerUrl': self.trailer_url,
            'director': self.director,
            'cast': self.cast,
            'language': self.language,
            'createdBy': self.created_by,
        }
        if match_percentage is not None:
            data['matchPercentage'] = match_percentage
        if explanation is not None:
            data['explanation'] = explanation
        return data


class ActionLog(db.Model):
    """Audit trail of user actions (loggedActions in the original server)."""
    __tablename__ = 'action_logs'

    id = db.Column(db.String(64), primary_key=True, default=lambda: _gen_id('act'))
    username = db.Column(db.String(80), default='Guest')
    action_type = db.Column(db.String(64), default='general')
    description = db.Column(db.Text, default='')
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'actionType': self.action_type,
            'description': self.description,
            'timestamp': self.timestamp.isoformat() + 'Z',
        }


class SavedRecommendation(db.Model):
    """Persisted quiz recommendation runs (savedRecommendations in original)."""
    __tablename__ = 'saved_recommendations'

    id = db.Column(db.String(64), primary_key=True, default=lambda: _gen_id('rec_list'))
    username = db.Column(db.String(80), default='Guest')
    quiz_answers_json = db.Column(db.Text, default='{}')
    recommended_movies_json = db.Column(db.Text, default='[]')
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'quizAnswers': json.loads(self.quiz_answers_json or '{}'),
            'recommendedMovies': json.loads(self.recommended_movies_json or '[]'),
            'timestamp': self.timestamp.isoformat() + 'Z',
        }


class RecommendationHistoryEntry(db.Model):
    """Raw quiz-answer log used purely for analytics aggregation
    (trackRecHistory in the original server)."""
    __tablename__ = 'recommendation_history_entries'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    mood = db.Column(db.String(64))
    watch_with = db.Column(db.String(64))
    genres_json = db.Column(db.Text, default='[]')
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

    @property
    def genres(self):
        return json.loads(self.genres_json or '[]')


class Favorite(db.Model):
    """Optional server-side mirror of a user's favorite movies.

    NOTE: The original React app stores favorites/watchlist/profile/chat
    history exclusively in the browser's localStorage (never sent to the
    backend). This table is provided for schema completeness and future
    server-side sync, but is not required for feature parity with the
    original client-only behavior.
    """
    __tablename__ = 'favorites'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    username = db.Column(db.String(80), nullable=False)
    movie_id = db.Column(db.String(64), nullable=False)
    kind = db.Column(db.String(16), default='favorite')  # 'favorite' | 'watchlist'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class UserSettings(db.Model):
    """Optional server-side user settings/profile mirror table.

    See note on the Favorite model above regarding localStorage-first design.
    """
    __tablename__ = 'user_settings'

    username = db.Column(db.String(80), primary_key=True)
    favorite_genres_json = db.Column(db.Text, default='[]')
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
