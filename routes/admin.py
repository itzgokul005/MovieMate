"""
Admin dashboard data routes - port of:
  GET /api/admin/actions
  GET /api/admin/recommendations
  GET /api/analytics
from the original server.ts (including the same "seed + jitter" analytics
aggregation approach used there, so the dashboard behaves identically).
"""

import random

from flask import Blueprint, jsonify
from models import db, ActionLog, SavedRecommendation, RecommendationHistoryEntry, User, Movie

admin_bp = Blueprint('admin', __name__, url_prefix='/api')


@admin_bp.route('/admin/actions', methods=['GET'])
def get_action_logs():
    logs = ActionLog.query.order_by(ActionLog.timestamp.desc()).all()
    return jsonify([log.to_dict() for log in logs])


@admin_bp.route('/admin/recommendations', methods=['GET'])
def get_saved_recommendations():
    recs = SavedRecommendation.query.order_by(SavedRecommendation.timestamp.desc()).all()
    return jsonify([rec.to_dict() for rec in recs])


@admin_bp.route('/analytics', methods=['GET'])
def get_analytics():
    entries = RecommendationHistoryEntry.query.all()

    genre_hits = {}
    mood_hits = {}
    watch_with_hits = {}

    for item in entries:
        if item.mood:
            mood_hits[item.mood] = mood_hits.get(item.mood, 0) + 1
        if item.watch_with:
            watch_with_hits[item.watch_with] = watch_with_hits.get(item.watch_with, 0) + 1
        for g in item.genres:
            genre_hits[g] = genre_hits.get(g, 0) + 1

    genres = ['Action', 'Sci-Fi', 'Comedy', 'Thriller', 'Drama', 'Horror', 'Mystery', 'Romance']
    popular_genres = sorted(
        [
            {
                'name': name,
                'count': genre_hits.get(name, 0) + random.randint(0, 4) + (12 if name in ('Sci-Fi', 'Thriller') else 5),
            }
            for name in genres
        ],
        key=lambda x: x['count'], reverse=True,
    )

    moods = ['Happy', 'Excited', 'Relaxed', 'Romantic', 'Curious', 'Adventurous', 'Emotional', 'Stressed']
    mood_stats = sorted(
        [
            {
                'name': name,
                'count': mood_hits.get(name, 0) + random.randint(0, 2) + (8 if name in ('Curious', 'Adventurous') else 4),
            }
            for name in moods
        ],
        key=lambda x: x['count'], reverse=True,
    )

    watch_withs = ['Alone', 'Friends', 'Family', 'Partner', 'Kids']
    watch_with_stats = sorted(
        [
            {
                'name': name,
                'count': watch_with_hits.get(name, 0) + random.randint(0, 3) + (14 if name in ('Partner', 'Alone') else 6),
            }
            for name in watch_withs
        ],
        key=lambda x: x['count'], reverse=True,
    )

    total_recommendations = SavedRecommendation.query.count() + 42
    user_count = User.query.filter(User.role == 'user').count() + 11

    analytics = {
        'totalRecommendations': total_recommendations,
        'userCount': user_count,
        'popularGenres': popular_genres,
        'moodStats': mood_stats,
        'watchWithStats': watch_with_stats,
        'recentRequestsCount': len(entries),
    }

    return jsonify(analytics)
