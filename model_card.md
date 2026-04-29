# Model Card — Vibe Finder 2.0

---

## Model Name
**Vibe Finder 2.0** — AI-Powered Content-Based Music Recommender with LLM Explanation Layer

---

## Goal / Task
Predict and rank which songs from a catalog will best match a user's stated musical taste profile (genre, mood, energy, valence, danceability). Generate a natural-language explanation of the recommendations using a large language model.

---

## Data Used
- **Source:** Custom CSV catalog (`data/songs.csv`) — 20 songs manually curated to span pop, rock, lofi, hip-hop, and r&b
- **Features per song:** title, artist, genre, mood, energy (0–1), valence (0–1), tempo_bpm, danceability (0–1)
- **Limitations:** 20 songs is far too small for a real-world system. Genre and mood labels are assigned manually and are subjective (e.g., "Hotel California" could be "melancholic" or "nostalgic").

---

## Algorithm Summary
1. **Input validation:** Checks that genre, mood, and numeric features are in valid ranges before scoring begins.
2. **Scoring:** Each song receives points based on:
   - +2.0 for matching the user's favorite genre
   - +1.5 for matching the user's favorite mood
   - +up to 1.0 for energy proximity (1 − |user_target − song_energy|)
   - +up to 1.0 for valence proximity
   - +up to 0.5 for danceability proximity (optional)
3. **Ranking:** Songs are sorted by total score; top-k are returned.
4. **Confidence:** Each result is assigned a confidence score (0–1) = score / max_possible_score.
5. **LLM layer:** Top 3 recommendations + user profile are sent to Claude (Anthropic API) which generates a 2–3 sentence vibe summary and flags low-confidence items.

---

## Observed Behavior / Biases

- **Genre dominance:** At +2.0, genre is the heaviest weight. A song that matches genre but has the wrong mood and energy can still outrank a mood-perfect song from a different genre. This creates a mild "filter bubble" — users with niche genre preferences (like lofi) will almost always see only their genre in the top results.
- **Dataset skew:** Pop has the most songs (8/20). Pop-preferring users will have more variety in their top-5, while hip-hop users only have 4 candidates to rank.
- **Mood subjectivity:** Mood labels are hand-assigned and don't capture nuance. "Energetic" covers both "Thunderstruck" (angry, intense) and "Levitating" (euphoric, danceable) — these are not the same vibe.
- **LLM hallucination risk:** The Anthropic API call grounds its explanation in the provided song data, but may occasionally describe musical qualities not present in the CSV (e.g., "melodic guitar work" when that field doesn't exist). The algorithm output is authoritative; the LLM layer is explanatory only.

---

## Evaluation Process

- Tested 3 distinct user profiles: Happy Pop Lover, Chill Lofi Student, High-Energy Rock Fan
- Ran 6 automated test cases in `evaluator.py` covering: genre correctness, energy ordering, confidence normalization, output count, explainability, and graceful degradation
- Ran 11 unit tests in `tests/test_recommender.py`
- Conducted manual review: compared top recommendations to personal intuition for each profile
- Results: 6/6 evaluator tests passed; 11/11 unit tests passed; avg confidence 0.833

**Profile comparison:**
- *Happy Pop Lover vs. High-Energy Rock Fan:* Both had high confidence (0.92 vs. 0.87) but returned completely different catalogs. The rock profile surfaced AC/DC, Nirvana, Journey; the pop profile surfaced Dua Lipa, Ed Sheeran, Miley Cyrus. This makes intuitive sense — the genre weight is doing its job.
- *Chill Lofi vs. High-Energy Rock:* Dramatically different energy distributions. Lofi top-5 averaged 0.21 energy; rock top-5 averaged 0.74. This confirms the energy proximity scoring is functioning correctly.

---

## Intended Use
- Educational demonstration of content-based recommendation algorithms
- Prototype for exploring how LLMs can add natural-language explainability to deterministic ML pipelines
- Portfolio artifact showing agentic AI system design

## Non-Intended Use
- Production music recommendation (dataset is too small and static)
- Replacing human music curation or personalization at scale
- Any use case requiring real user behavioral data or licensing metadata

---

## Ideas for Improvement
1. **Expand the dataset:** Integrate the Spotify API to pull real track audio features for thousands of songs.
2. **Learn weights from feedback:** Instead of hard-coded weights (+2.0 genre, +1.5 mood), train a lightweight model on user rating data to optimize weights per user segment.
3. **Add collaborative filtering:** Combine content-based scores with "users who liked X also liked Y" signals to break genre filter bubbles.
4. **LLM grounding improvement:** Add a retrieval step so the LLM has access to real song metadata (lyrics, production style) before generating the vibe summary.

---

## AI Collaboration Reflection

**Helpful suggestion:** When designing the confidence scoring formula, I asked Claude to critique my initial approach of using raw scores as confidence indicators. It correctly pointed out that raw scores aren't bounded and therefore not interpretable — and suggested normalizing against the maximum possible score. That change made the confidence metric actually meaningful and is now a core part of the system.

**Flawed suggestion:** Claude initially suggested using a sigmoid function for the energy proximity score instead of a linear `1 - |diff|` approach, arguing it would "penalize extreme mismatches more harshly." The math was correct, but applying a sigmoid to a proximity score that only ranges from 0–1 added complexity without measurable benefit for a dataset this small. I reverted to the linear formula after testing showed no difference in ranking outcomes.

**What surprised me about testing:** The guardrail test (out-of-range energy: 1.5) passed not because the system rejected the input and stopped, but because the proximity scoring still produced valid partial results — just with a low confidence score. This taught me that "graceful degradation" in a recommendation system looks different from a hard error — the system should always return something, just with an honest signal about quality.

---

## Personal Reflection

The biggest learning moment was realizing that **a recommender isn't just an algorithm — it's a communication problem**. The Module 3 version printed numbers. Vibe Finder 2.0 tells a story. Adding the LLM explanation layer didn't change any recommendations, but it changed how those recommendations *feel* to a user. That gap — between correct and comprehensible — is where most of real-world AI engineering lives.

Using AI tools helped most during the architecture design phase, when I needed to think through how the LLM layer should interact with the deterministic scoring system. But I had to double-check every suggestion involving math or algorithm design — Claude's code suggestions were often elegant but occasionally over-engineered for the actual problem size. The discipline of asking "does this change actually matter at 20 songs?" saved me from two premature optimizations.

If I extended this further, I'd want to add a real feedback loop: after the user listens, they rate the vibe summary accuracy (not the songs), which trains the LLM prompt to improve its explanations over time.
