# 🎵 Vibe Finder 2.0 — AI-Powered Music Recommender

> **Final Applied AI System** | Extended from Module 3: Music Recommender Simulation

🎬 **[Demo Walkthrough — Loom Video](YOUR_LOOM_LINK_HERE)**
### Main recommender output (3 profiles + AI vibe summaries)
![Main output] screenshots attached

### Evaluation harness (6 tests)
![Evaluator](assets/screenshot2.png)

### Unit tests
![Tests](assets/screenshot3.png)
---

## Base Project

This project extends the **Module 3: Music Recommender Simulation**, which built a weighted content-based filtering system in Python. The original system scored songs from a CSV catalog against a user's taste profile (genre, mood, energy, valence) and ranked them using a simple scoring algorithm. It demonstrated how real platforms like Spotify approach content-based recommendations without collaborative data.

---

## What Vibe Finder 2.0 Does

Vibe Finder 2.0 upgrades the original recommender into a full **agentic AI pipeline** that:

1. Validates user input with guardrails before processing
2. Scores all songs using a weighted multi-feature algorithm with **confidence scoring**
3. Passes the top recommendations to **Claude (Anthropic API)** to generate a personalized, natural-language vibe summary
4. Logs every step to `recommender.log` for full traceability
5. Ships with an **automated evaluation harness** that runs 6 predefined test cases and reports pass/fail + confidence statistics

---

## System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        VIBE FINDER 2.0                          │
│                                                                 │
│  User Preferences ──► [Guardrail Validator]                     │
│                              │                                  │
│                              ▼                                  │
│         data/songs.csv ──► [load_songs()]                       │
│                              │                                  │
│                              ▼                                  │
│                      [score_song() × N]                         │
│                    (genre/mood/energy/valence)                   │
│                              │                                  │
│                              ▼                                  │
│                   [recommend_songs() → top K]                   │
│                    + confidence scores                           │
│                              │                                  │
│            ┌─────────────────┴──────────────────┐              │
│            ▼                                    ▼               │
│   [Terminal Output]                  [LLM Explainer]            │
│  (score + reasons)               (Anthropic Claude API)         │
│                                   → vibe summary text           │
│            │                                    │               │
│            └─────────────────┬──────────────────┘              │
│                              ▼                                  │
│                    [Formatted CLI Output]                        │
│                              │                                  │
│                     [recommender.log]                           │
│                                                                 │
│  ─────────────────────────────────────────────────────────────  │
│  Evaluation: [evaluator.py] → 6 tests → pass/fail + avg conf    │
└─────────────────────────────────────────────────────────────────┘
```

![System Architecture](assets/architecture.png)

---

## Setup Instructions

### Prerequisites
- Python 3.9+
- An Anthropic API key ([get one here](https://console.anthropic.com/))

### 1. Clone and enter the repo
```bash
git clone https://github.com/YOUR_USERNAME/applied-ai-system-final.git
cd applied-ai-system-final
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Set your API key
```bash
# macOS/Linux
export ANTHROPIC_API_KEY="sk-ant-..."

# Windows (PowerShell)
$env:ANTHROPIC_API_KEY="sk-ant-..."
```

### 4. Run the recommender
```bash
python -m src.main
```

### 5. Run the evaluation harness
```bash
python -m src.evaluator
```

### 6. Run unit tests
```bash
python -m pytest tests/ -v
```

---

## Sample Interactions

### Profile 1: Happy Pop Lover

**Input:**
```python
{
  "favorite_genre": "pop",
  "favorite_mood": "happy",
  "target_energy": 0.75,
  "target_valence": 0.85,
  "target_danceability": 0.70
}
```

**Output:**
```
🎯 Top Recommendations:
  1. Levitating  —  Dua Lipa
     Score: 5.91  |  Confidence: 0.985 ✅
     Why: genre match: pop (+2.0), mood match: happy (+1.5), energy fit: 0.93, valence fit: 0.93
  2. Shape of You  —  Ed Sheeran
     Score: 5.79  |  Confidence: 0.965 ✅
     ...

🤖 AI Vibe Summary:
  Your playlist is built for good vibes and movement — high valence pop tracks
  with danceable rhythms and bright energy that match your happy, upbeat mood perfectly.
  Expect feel-good hooks and polished production throughout.
```

### Profile 2: Chill Lofi Student

**Input:**
```python
{
  "favorite_genre": "lofi",
  "favorite_mood": "chill",
  "target_energy": 0.25,
  "target_valence": 0.45
}
```

**Output:**
```
🎯 Top Recommendations:
  1. Rainy Day Lofi  —  Lo-Fi Boy
     Score: 4.95  |  Confidence: 0.89 ✅
     Why: genre match: lofi (+2.0), mood match: chill (+1.5), energy fit: 0.95
  2. Lo-Fi Study Session  —  Chillhop Essentials
     Score: 4.88  |  Confidence: 0.88 ✅
     ...

🤖 AI Vibe Summary:
  These tracks are perfectly suited for deep focus or winding down —
  ultra-low energy, mellow valence, and slow tempos designed to reduce cognitive load
  rather than stimulate it. Ideal background music for studying or late-night relaxing.
```

### Profile 3: Evaluation Harness

**Command:** `python -m src.evaluator`

```
🧪 VIBE FINDER 2.0 — Evaluation Harness
══════════════════════════════════════════

  Test 1: Pop profile → top result is pop
  Result: ✅ PASS  |  Avg confidence: 0.921

  Test 2: High-energy profile → top energy ≥ 0.6
  Result: ✅ PASS  |  Avg confidence: 0.784

  Test 3: Confidence scores in [0, 1]
  Result: ✅ PASS  |  Avg confidence: 0.942

  Test 4: Returns exactly k=5 recommendations
  Result: ✅ PASS  |  Avg confidence: 0.875

  Test 5: Every result has at least one reason
  Result: ✅ PASS  |  Avg confidence: 0.867

  Test 6: Guardrail: out-of-range energy still returns results
  Result: ✅ PASS  |  Avg confidence: 0.611

📊  6/6 tests passed  |  Overall avg confidence: 0.833
```

---

## AI Feature: Agentic Workflow

The core AI feature is a **two-stage agentic pipeline**:

1. **Stage 1 (deterministic):** The Python recommender scores and ranks songs using weighted math
2. **Stage 2 (generative):** The top-k results are passed to Claude (Anthropic API) which reasons about *why* they fit the user and generates a natural-language explanation

This means the LLM doesn't just answer a question — it acts as an **explanation agent** that interprets the algorithm's output and communicates it meaningfully to the user. The LLM also flags low-confidence recommendations automatically.

---

## Design Decisions

**Why content-based filtering over collaborative?**
No user behavior data needed. Simpler to reason about, easier to explain, and free from cold-start problems.

**Why add an LLM layer on top of the algorithm?**
The scoring logic produces numbers. Humans respond to narrative. The LLM bridges that gap without replacing the deterministic recommender — it adds explainability, not decisions.

**Why separate evaluator.py from tests/?**
Unit tests (`pytest`) verify individual functions in isolation. The evaluator runs end-to-end scenarios and measures *system behavior* — these are complementary, not redundant.

**Trade-offs:**
- Weighting genre at +2.0 vs mood at +1.5 is arbitrary. A production system would learn weights from click data.
- Adding an LLM call per profile adds ~1-2 seconds latency. For batch use, this is fine; for real-time, caching would be needed.

---

## Testing Summary

| Test | Result | Notes |
|------|--------|-------|
| Unit tests (pytest) | 11/11 pass | All core functions verified in isolation |
| Evaluation harness | 6/6 pass | End-to-end profiles all behave as expected |
| Adversarial profile (out-of-range energy) | ✅ Graceful | Logs warning, continues with partial scoring |
| Low-confidence detection | ✅ Working | LLM correctly flags sub-0.5 confidence recs |

**Avg confidence across evaluation:** 0.833

The system struggled slightly when a user profile had no feature overlap with any song in the catalog (e.g., requesting a genre not in the CSV) — confidence scores dropped to 0.2–0.3. This is expected behavior, not a bug.

---

## Reflection

This project taught me that **the gap between "it works" and "it's trustworthy" is entirely about explainability and testing**. The Module 3 recommender worked — but you had to trust the numbers. Adding logging, confidence scores, and an LLM explanation layer made the same system feel transparent and auditable.

The most surprising result: confidence scores revealed that the "Chill Lofi" profile consistently outperformed "Happy Pop" in match quality, not because the algorithm favored it, but because the lofi genre cluster in the dataset was tightly aligned with low energy/low valence preferences.

---

## Repo Structure

```
applied-ai-system-final/
├── src/
│   ├── __init__.py
│   ├── recommender.py   # Core scoring logic, guardrails, confidence
│   ├── llm_explainer.py # Anthropic API — natural language vibe summaries
│   ├── main.py          # CLI entrypoint
│   └── evaluator.py     # Test harness (stretch feature)
├── tests/
│   └── test_recommender.py
├── data/
│   └── songs.csv        # 20-song catalog
├── assets/
│   └── architecture.png
├── model_card.md
├── requirements.txt
└── README.md
```
