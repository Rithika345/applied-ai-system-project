"""
tests/test_recommender.py — Unit tests for core recommender logic.
Run with: python -m pytest tests/ -v
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.recommender import (
    validate_user_prefs,
    score_song,
    compute_confidence,
    recommend_songs,
    load_songs,
)

SAMPLE_SONG = {
    "title":        "Test Song",
    "artist":       "Test Artist",
    "genre":        "pop",
    "mood":         "happy",
    "energy":       0.75,
    "valence":      0.80,
    "tempo_bpm":    120,
    "danceability": 0.70,
}


# ── validate_user_prefs ────────────────────────────────────────────────────────

def test_valid_prefs_passes():
    ok, errs = validate_user_prefs({"favorite_genre": "pop", "target_energy": 0.5})
    assert ok is True
    assert errs == []


def test_invalid_genre_caught():
    ok, errs = validate_user_prefs({"favorite_genre": "kazoo"})
    assert ok is False
    assert any("kazoo" in e for e in errs)


def test_out_of_range_energy_caught():
    ok, errs = validate_user_prefs({"target_energy": 1.5})
    assert ok is False
    assert any("target_energy" in e for e in errs)


# ── score_song ─────────────────────────────────────────────────────────────────

def test_perfect_genre_and_mood_match():
    prefs         = {"favorite_genre": "pop", "favorite_mood": "happy"}
    score, reasons = score_song(prefs, SAMPLE_SONG)
    assert score == 3.5   # 2.0 genre + 1.5 mood
    assert "genre match" in reasons[0]
    assert "mood match"  in reasons[1]


def test_no_match_returns_zero():
    prefs         = {"favorite_genre": "metal", "favorite_mood": "angry"}
    score, reasons = score_song(prefs, SAMPLE_SONG)
    assert score == 0.0
    assert reasons == []


def test_energy_proximity_score():
    prefs         = {"target_energy": 0.75}   # exact match
    score, reasons = score_song(prefs, SAMPLE_SONG)
    assert score == 1.0
    assert "energy fit" in reasons[0]


# ── compute_confidence ─────────────────────────────────────────────────────────

def test_confidence_capped_at_one():
    assert compute_confidence(10.0, 5.0) == 1.0


def test_confidence_zero_on_zero_max():
    assert compute_confidence(3.0, 0.0) == 0.0


def test_confidence_proportional():
    conf = compute_confidence(2.75, 5.5)
    assert 0.0 <= conf <= 1.0


# ── recommend_songs ────────────────────────────────────────────────────────────

def test_returns_k_results():
    songs = load_songs("data/songs.csv")
    recs  = recommend_songs({"favorite_genre": "pop"}, songs, k=3)
    assert len(recs) == 3


def test_results_sorted_descending():
    songs  = load_songs("data/songs.csv")
    recs   = recommend_songs({"favorite_genre": "rock", "target_energy": 0.9}, songs, k=5)
    scores = [r["score"] for r in recs]
    assert scores == sorted(scores, reverse=True)


def test_each_result_has_required_keys():
    songs    = load_songs("data/songs.csv")
    recs     = recommend_songs({"favorite_genre": "pop"}, songs, k=2)
    required = {"title", "artist", "genre", "mood", "score", "confidence", "reasons"}
    for rec in recs:
        assert required.issubset(rec.keys())
