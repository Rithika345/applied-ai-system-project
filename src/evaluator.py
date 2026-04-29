"""
evaluator.py — Automated test harness for Vibe Finder 2.0.
Runs predefined profiles and prints a pass/fail + confidence summary.
"""

from src.recommender import load_songs, recommend_songs
import logging

logger = logging.getLogger(__name__)

TEST_CASES = [
    {
        "name":        "Pop profile → top result is pop",
        "prefs":       {"favorite_genre": "pop", "favorite_mood": "happy",
                        "target_energy": 0.75, "target_valence": 0.85},
        "check":       lambda recs: recs[0]["genre"].lower() == "pop",
        "description": "Genre weight should surface a pop song first",
    },
    {
        "name":        "High-energy profile → top energy ≥ 0.6",
        "prefs":       {"target_energy": 0.95, "target_valence": 0.5},
        "check":       lambda recs: recs[0]["energy"] >= 0.6,
        "description": "High energy preference should favour high-energy tracks",
    },
    {
        "name":        "Confidence scores in [0, 1]",
        "prefs":       {"favorite_genre": "pop", "target_energy": 0.8,
                        "target_valence": 0.8},
        "check":       lambda recs: all(0.0 <= r["confidence"] <= 1.0 for r in recs),
        "description": "All confidence scores must be normalised to [0, 1]",
    },
    {
        "name":        "Returns exactly k=5 recommendations",
        "prefs":       {"favorite_genre": "rock", "target_energy": 0.7},
        "check":       lambda recs: len(recs) == 5,
        "description": "recommend_songs(k=5) must return exactly 5 items",
    },
    {
        "name":        "Every result has at least one reason",
        "prefs":       {"favorite_genre": "lofi", "favorite_mood": "chill",
                        "target_energy": 0.25},
        "check":       lambda recs: all(len(r["reasons"]) > 0 for r in recs),
        "description": "Explainability: every recommendation must list a reason",
    },
    {
        "name":        "Guardrail: out-of-range energy still returns results",
        "prefs":       {"target_energy": 1.5},   # invalid — should warn, not crash
        "check":       lambda recs: len(recs) > 0,
        "description": "System should degrade gracefully on bad input",
    },
]


def run_evaluation():
    songs    = load_songs("data/songs.csv")
    passed   = 0
    failed   = 0
    all_conf = []

    print("\n" + "=" * 62)
    print("🧪  VIBE FINDER 2.0  —  Evaluation Harness")
    print("=" * 62)

    for i, test in enumerate(TEST_CASES, 1):
        try:
            recs     = recommend_songs(test["prefs"], songs, k=5)
            ok       = test["check"](recs)
            avg_conf = round(sum(r["confidence"] for r in recs) / len(recs), 3)
            all_conf.append(avg_conf)

            status = "✅ PASS" if ok else "❌ FAIL"
            passed += ok
            failed += not ok

        except Exception as exc:
            status   = f"❌ ERROR: {exc}"
            avg_conf = 0.0
            failed  += 1

        print(f"\n  Test {i}: {test['name']}")
        print(f"  Desc:   {test['description']}")
        print(f"  Result: {status}  |  Avg confidence: {avg_conf:.3f}")

    overall_conf = round(sum(all_conf) / len(all_conf), 3) if all_conf else 0.0
    print(f"\n{'=' * 62}")
    print(f"📊  {passed}/{len(TEST_CASES)} tests passed  |  "
          f"Overall avg confidence: {overall_conf}")
    if failed:
        print(f"   ⚠️  {failed} test(s) failed — see logs for details.")
    print("=" * 62 + "\n")


if __name__ == "__main__":
    run_evaluation()
