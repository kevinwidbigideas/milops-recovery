"""
engine/cbr.py
Case-Based Reasoning — 현재 상황과 유사한 과거 Battle 탐색
"""

import numpy as np
from sklearn.metrics.pairwise import cosine_similarity


def find_similar_battles(mission_completion: float,
                         combat_effectiveness: float,
                         resource_level: float,
                         relative_advantage: float,
                         sustainable_days: float,
                         posture,
                         battle_history: list,
                         top_k: int = 3) -> list:
    """
    현재 상태 벡터와 과거 Battle 벡터들의 코사인 유사도 계산
    """
    if not battle_history:
        return []

    from core.ontology import Posture

    current_vector = np.array([[
        mission_completion,
        combat_effectiveness,
        resource_level,
        relative_advantage,
        min(sustainable_days / 30, 1.0),
        1.0 if posture == Posture.OFFENSIVE else 0.0,
        1.0 if posture == Posture.DEFENSIVE else 0.0,
        1.0 if posture == Posture.DELAY else 0.0,
    ]])

    similarities = []
    for battle in battle_history:
        past_vector = np.array([[
            battle.get("mission_completion", 0),
            battle.get("combat_effectiveness", 0),
            battle.get("resource_level", 0),
            battle.get("relative_advantage", 0),
            min(battle.get("sustainable_days", 7) / 30, 1.0),
            1.0 if battle.get("posture") == "Offensive" else 0.0,
            1.0 if battle.get("posture") == "Defensive" else 0.0,
            1.0 if battle.get("posture") == "Delay" else 0.0,
        ]])

        sim = cosine_similarity(current_vector, past_vector)[0][0]
        similarities.append({
            "similarity":       round(float(sim) * 100, 1),
            "battle_id":        battle.get("battle_id"),
            "date":             battle.get("date"),
            "posture":          battle.get("posture"),
            "decision_made":    battle.get("decision"),
            "outcome":          battle.get("outcome"),
            "mission_achieved": battle.get("mission_achieved"),
            "loss_rate":        battle.get("loss_rate"),
        })

    return sorted(similarities, key=lambda x: x["similarity"], reverse=True)[:top_k]
