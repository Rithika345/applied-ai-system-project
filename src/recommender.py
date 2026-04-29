"""
recommender.py — Core scoring and ranking logic for Vibe Finder 2.0.
Extended from Module 3 with: logging, input validation, confidence scoring.
"""

import csv
import logging
import os

# ── Logging setup ──────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler("recommender.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# ── Guardrail constants ────────────────────────────────────────────────────────
VALID_GENRES = {"pop", "rock", "hip-hop", "jazz", "classical", "electronic",
                "lofi", "r&b", "country", "metal"}
VALID_MOODS  = {"happy", "sad", "energetic", "chill", "romantic",
                "angry", "melancholic", "uplifting"}
MAX_POSSIBLE_SCORE = 2.0 + 1.5 + 1.0 + 1.0  # genre + mood + energy + valence


# ── Guardrail: input validation ────────────────────────────────────────────────
def validate_user_prefs(user_prefs: dict) -> tuple:
    """
    Validate a user preference dict.
    Returns (is_valid: bool, errors: list[str]).
    """
    errors = []

    genre = user_prefs.get("favorite_genre", "")
    if genre and genre.lower() not in VALID_GENRES:
        errors.append(f"Unknown genre '{genre}'. Valid options: {sorted(VALID_GENRES)}")

    mood = user_prefs.get("favorite_mood", "")
    if mood and mood.lower() not in VALID_MOODS:
        errors.append(f"Unknown mood '{mood}'. Valid options: {sorted(VALID_MOODS)}")

    for key in ("target_energy", "target_valence", "target_danceability"):
        val = user_prefs.get(key)
        if val is not None and not (0.0 <= val <= 1.0):
            errors.append(f"'{key}' must be 0.0–1.0, got {val}")

    return len(errors) == 0, errors


# ── Load songs ─────────────────────────────────────────────────────────────────
def load_songs(filepath: str) -> list:
    """Load and parse songs from a CSV file."""
    if not os.path.exists(filepath):
        logger.error(f"Songs file not found: {filepath}")
        raise FileNotFoundError(f"Missing file: {filepath}")

    songs = []
    with open(filepath, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                row["energy"]       = float(row["energy"])
                row["valence"]      = float(row["valence"])
                row["tempo_bpm"]    = int(row["tempo_bpm"])
                row["danceability"] = float(row.get("danceability", 0.5))
                songs.append(row)
            except (ValueError, KeyError) as e:
                logger.warning(f"Skipping malformed row '{row.get('title', '?')}': {e}")

    logger.info(f"Loaded {len(songs)} songs from {filepath}")
    return songs


# ── Score a single song ────────────────────────────────────────────────────────
def score_song(user_prefs: dict, song: dict) -> tuple:
    """
    Compute a relevance score for one song.
    Returns (score: float, reasons: list[str]).
    """
    score   = 0.0
    reasons = []

    # Genre match (+2.0)
    if user_prefs.get("favorite_genre", "").lower() == song.get("genre", "").lower():
        score += 2.0
        reasons.append(f"genre match: {song['genre']} (+2.0)")

    # Mood match (+1.5)
    if user_prefs.get("favorite_mood", "").lower() == song.get("mood", "").lower():
        score += 1.5
        reasons.append(f"mood match: {song['mood']} (+1.5)")

    # Energy proximity (+up to 1.0)
    if "target_energy" in user_prefs:
        e_score = round(1.0 - abs(user_prefs["target_energy"] - song["energy"]), 3)
        score  += e_score
        reasons.append(f"energy fit: {e_score:.2f} (+{e_score:.2f})")

    # Valence proximity (+up to 1.0)
    if "target_valence" in user_prefs:
        v_score = round(1.0 - abs(user_prefs["target_valence"] - song["valence"]), 3)
        score  += v_score
        reasons.append(f"valence fit: {v_score:.2f} (+{v_score:.2f})")

    # Danceability proximity (+up to 0.5)
    if "target_danceability" in user_prefs:
        d_score = round(0.5 * (1.0 - abs(user_prefs["target_danceability"] - song["danceability"])), 3)
        score  += d_score
        reasons.append(f"danceability fit: {d_score:.2f} (+{d_score:.2f})")

    return round(score, 3), reasons


# ── Confidence scoring ─────────────────────────────────────────────────────────
def compute_confidence(score: float, max_score: float) -> float:
    """Return a 0–1 confidence value indicating match quality."""
    if max_score == 0:
        return 0.0
    return round(min(score / max_score, 1.0), 3)


# ── Rank and recommend ─────────────────────────────────────────────────────────
def recommend_songs(user_prefs: dict, songs: list, k: int = 5) -> list:
    """
    Return the top-k most relevant songs for a user preference profile.
    Each result includes score, confidence, and reasons.
    """
    is_valid, errors = validate_user_prefs(user_prefs)
    if not is_valid:
        for err in errors:
            logger.warning(f"Guardrail warning: {err}")

    max_score = MAX_POSSIBLE_SCORE
    if "target_danceability" in user_prefs:
        max_score += 0.5

    scored = []
    for song in songs:
        score, reasons = score_song(user_prefs, song)
        confidence     = compute_confidence(score, max_score)
        scored.append({
            "title":      song["title"],
            "artist":     song["artist"],
            "genre":      song["genre"],
            "mood":       song["mood"],
            "energy":     song["energy"],
            "score":      score,
            "confidence": confidence,
            "reasons":    reasons,
        })
        logger.debug(f"  '{song['title']}' → {score:.3f} (conf {confidence:.3f})")

    ranked = sorted(scored, key=lambda x: x["score"], reverse=True)[:k]
    logger.info(f"Top pick: '{ranked[0]['title']}' (score={ranked[0]['score']}, conf={ranked[0]['confidence']})")
    return ranked
