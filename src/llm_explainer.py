"""
llm_explainer.py — AI-powered vibe summary using the Anthropic API.
This is the "agentic" layer: takes scored recommendations → generates
a personalized, natural-language explanation for the user.
"""

import logging
import anthropic

logger = logging.getLogger(__name__)


def generate_vibe_summary(user_prefs: dict, recommendations: list) -> str:
    """
    Call Claude to generate a friendly, personalized vibe summary
    for the top recommendations.

    Args:
        user_prefs:      User preference dict (genre, mood, energy, etc.)
        recommendations: Ranked list of dicts from recommend_songs()

    Returns:
        A natural-language string explaining the recommendations.
    """
    client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY from env

    prefs_text = "\n".join(f"  - {k}: {v}" for k, v in user_prefs.items())
    recs_text  = "\n".join(
        f"  {i+1}. '{r['title']}' by {r['artist']} "
        f"(genre={r['genre']}, mood={r['mood']}, "
        f"energy={r['energy']}, score={r['score']}, confidence={r['confidence']})"
        for i, r in enumerate(recommendations[:3])
    )

    low_conf_warnings = [
        f"'{r['title']}'" for r in recommendations if r["confidence"] < 0.5
    ]

    prompt = f"""You are a friendly music recommendation assistant for Vibe Finder 2.0.

User taste profile:
{prefs_text}

Top recommended songs:
{recs_text}

Write a 2-3 sentence vibe summary explaining WHY these songs match this user's taste.
Be specific about musical qualities (energy, mood, genre fit). Keep it conversational and fun.
{f"Then add one line: '⚠️ Low-confidence picks: {', '.join(low_conf_warnings)} — these may not perfectly match your vibe.'" if low_conf_warnings else ""}
Only output the summary text, nothing else."""

    try:
        message = client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=300,
            messages=[{"role": "user", "content": prompt}]
        )
        summary = message.content[0].text.strip()
        logger.info("LLM vibe summary generated successfully.")
        return summary

    except anthropic.AuthenticationError:
        logger.error("Invalid ANTHROPIC_API_KEY — check your environment variable.")
        return "⚠️  LLM summary unavailable: invalid API key."
    except Exception as e:
        logger.error(f"LLM explanation failed: {e}")
        return f"⚠️  LLM summary unavailable: {e}"
