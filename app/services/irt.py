"""
Adaptive algorithm using a simplified 1-Parameter IRT (Rasch) model.

Rasch model:   P(correct | θ, b) = 1 / (1 + exp(-(θ - b)))

Where:
  θ (theta)  = student ability score  (mapped to 0-1 scale, internally -3 to 3)
  b          = item difficulty        (same scale as θ)

After each response we update θ with a Newton-Raphson step:
  θ_new = θ + (observed - expected) / Fisher_information
"""

import math
from typing import List
from app.models.schemas import ResponseRecord

# ── Scale helpers ─────────────────────────────────────────────────────────────
# Our UI uses [0, 1] for both ability and difficulty.
# IRT math is easier on [-3, 3], so we map back and forth.

_SCALE = 6.0   # range width


def _to_irt(x: float) -> float:
    """[0,1] → [-3, 3]"""
    return x * _SCALE - (_SCALE / 2)


def _from_irt(theta: float) -> float:
    """[-3, 3] → [0, 1], clamped"""
    return max(0.0, min(1.0, (theta + _SCALE / 2) / _SCALE))


# ── Core IRT functions ────────────────────────────────────────────────────────

def p_correct(theta: float, b: float) -> float:
    """Rasch probability of a correct response."""
    return 1.0 / (1.0 + math.exp(-(theta - b)))


def fisher_info(theta: float, b: float) -> float:
    """Fisher information at (θ, b)."""
    p = p_correct(theta, b)
    return p * (1.0 - p)


# ── Ability update ────────────────────────────────────────────────────────────

def update_ability(
    current_ability: float,
    question_difficulty: float,
    is_correct: bool,
    learning_rate: float = 1.0,
) -> float:
    """
    One Newton-Raphson step on the log-likelihood.

    Returns a new ability score in [0, 1].
    """
    theta = _to_irt(current_ability)
    b = _to_irt(question_difficulty)

    observed = 1.0 if is_correct else 0.0
    expected = p_correct(theta, b)
    info = fisher_info(theta, b)

    # Avoid division-by-zero at extreme ability values
    if info < 1e-6:
        info = 1e-6

    delta = learning_rate * (observed - expected) / info
    # Dampen large jumps — cap at ±1.0 on the IRT scale
    delta = max(-1.0, min(1.0, delta))

    theta_new = theta + delta
    return _from_irt(theta_new)


# ── Next difficulty selection ─────────────────────────────────────────────────

def next_difficulty(
    current_ability: float,
    is_correct: bool,
    step: float = 0.1,
    min_diff: float = 0.1,
    max_diff: float = 1.0,
) -> float:
    """
    Heuristic targeting: aim for a difficulty equal to the student's current
    ability (maximises Fisher information).  We nudge ±step first and then
    converge toward θ over time.
    """
    if is_correct:
        target = min(current_ability + step, max_diff)
    else:
        target = max(current_ability - step, min_diff)

    # Blend toward the ability score for faster convergence
    blended = 0.7 * target + 0.3 * current_ability
    return round(max(min_diff, min(max_diff, blended)), 2)


# ── Session performance summary ───────────────────────────────────────────────

def summarise_performance(responses: List[ResponseRecord]) -> dict:
    """Aggregate stats used when building the AI study plan."""
    if not responses:
        return {}

    total = len(responses)
    correct = sum(1 for r in responses if r.is_correct)

    topic_stats: dict = {}
    for r in responses:
        t = r.topic
        if t not in topic_stats:
            topic_stats[t] = {"correct": 0, "total": 0, "difficulties": []}
        topic_stats[t]["total"] += 1
        topic_stats[t]["difficulties"].append(r.difficulty)
        if r.is_correct:
            topic_stats[t]["correct"] += 1

    # Compute accuracy and average difficulty per topic
    for t, s in topic_stats.items():
        s["accuracy"] = round(s["correct"] / s["total"], 2)
        s["avg_difficulty"] = round(
            sum(s["difficulties"]) / len(s["difficulties"]), 2
        )
        del s["difficulties"]

    weak_topics = [
        t for t, s in topic_stats.items() if s["accuracy"] < 0.5
    ]

    return {
        "total_questions": total,
        "correct_answers": correct,
        "overall_accuracy": round(correct / total, 2),
        "topic_stats": topic_stats,
        "weak_topics": weak_topics,
    }
