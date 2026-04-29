"""
main.py — CLI entrypoint for Vibe Finder 2.0.
Runs three user profiles and displays AI-generated vibe summaries.
"""

from src.recommender import load_songs, recommend_songs
from src.llm_explainer import generate_vibe_summary

USER_PROFILES = {
    "Happy Pop Lover": {
        "favorite_genre":      "pop",
        "favorite_mood":       "happy",
        "target_energy":       0.75,
        "target_valence":      0.85,
        "target_danceability": 0.70,
    },
    "Chill Lofi Student": {
        "favorite_genre":  "lofi",
        "favorite_mood":   "chill",
        "target_energy":   0.25,
        "target_valence":  0.45,
    },
    "High-Energy Rock Fan": {
        "favorite_genre": "rock",
        "favorite_mood":  "energetic",
        "target_energy":  0.90,
        "target_valence": 0.55,
    },
}


def run(use_llm: bool = True):
    songs = load_songs("data/songs.csv")

    print("\n" + "=" * 62)
    print("🎵  VIBE FINDER 2.0  —  AI-Powered Music Recommender")
    print("=" * 62)

    for name, prefs in USER_PROFILES.items():
        print(f"\n{'─' * 62}")
        print(f"👤  Profile: {name}")
        prefs_display = "  |  ".join(f"{k}={v}" for k, v in prefs.items())
        print(f"    {prefs_display}")
        print(f"{'─' * 62}")

        recs = recommend_songs(prefs, songs, k=5)

        print("\n🎯  Top Recommendations:")
        for i, r in enumerate(recs, 1):
            flag = "✅" if r["confidence"] >= 0.5 else "⚠️ "
            print(f"  {i}. {r['title']}  —  {r['artist']}")
            print(f"     Score: {r['score']}  |  Confidence: {r['confidence']} {flag}")
            print(f"     Why:   {', '.join(r['reasons'])}")

        if use_llm:
            print("\n🤖  AI Vibe Summary:")
            summary = generate_vibe_summary(prefs, recs)
            # Indent each line of the summary
            for line in summary.split("\n"):
                print(f"    {line}")

    print("\n" + "=" * 62)
    print("✅  Done! Check recommender.log for full trace.")
    print("=" * 62 + "\n")


if __name__ == "__main__":
    run()
