# """
# Module E — Musical Compatibility Engine
# Scores song pairs and recommends optimal play order for 3 songs.
# """
# from __future__ import annotations

# from itertools import permutations
# from typing import List, Dict, Any

# from app.config import settings

# # ---------------------------------------------------------------------------
# # Circle-of-fifths distance lookup
# # Keys ordered in circle-of-fifths positions
# # ---------------------------------------------------------------------------
# _CIRCLE_MAJOR = ["C", "G", "D", "A", "E", "B", "F#", "Db", "Ab", "Eb", "Bb", "F"]
# _CIRCLE_MINOR = ["A", "E", "B", "F#", "C#", "G#", "D#", "Bb", "F", "C", "G", "D"]

# # Normalize note names (enharmonic equivalents)
# _ENHARMONIC = {
#     "C#": "Db", "D#": "Eb", "F#": "Gb", "G#": "Ab", "A#": "Bb",
#     "Db": "Db", "Eb": "Eb", "Gb": "F#", "Ab": "Ab", "Bb": "Bb",
# }


# def _normalize_note(note: str) -> str:
#     return _ENHARMONIC.get(note, note)


# def _parse_key(key_str: str) -> tuple[str, str]:
#     """Parse 'C major' → ('C', 'major'). Returns ('C', 'major') on failure."""
#     parts = key_str.strip().split()
#     if len(parts) >= 2:
#         return _normalize_note(parts[0]), parts[1].lower()
#     return "C", "major"


# def _circle_distance(key_a: str, key_b: str) -> int:
#     """
#     Minimum distance between two keys on the extended circle of fifths.
#     Both major and relative minor relationships are considered.
#     Returns 0 (identical) to 6 (tritone apart).
#     """
#     note_a, mode_a = _parse_key(key_a)
#     note_b, mode_b = _parse_key(key_b)

#     circles = {
#         "major": _CIRCLE_MAJOR,
#         "minor": _CIRCLE_MINOR,
#     }

#     def pos(note: str, mode: str) -> int:
#         circle = circles.get(mode, _CIRCLE_MAJOR)
#         try:
#             return circle.index(_normalize_note(note))
#         except ValueError:
#             return 0  # fallback

#     pos_a = pos(note_a, mode_a)
#     pos_b = pos(note_b, mode_b)

#     dist = abs(pos_a - pos_b)
#     return min(dist, 12 - dist)  # wraparound


# # ---------------------------------------------------------------------------
# # Individual component scorers (all return 0–100)
# # ---------------------------------------------------------------------------

# def bpm_compatibility(bpm_a: float, bpm_b: float) -> float:
#     """
#     Score BPM compatibility.
#     Identical BPMs → 100. Each 1% difference reduces score.
#     Halving/doubling (harmonic mixing) also scores well.
#     """
#     if bpm_a <= 0 or bpm_b <= 0:
#         return 50.0

#     ratio = bpm_a / bpm_b
#     # Allow harmonic ratios: 0.5×, 1×, 2×
#     harmonic_ratios = [0.5, 1.0, 2.0]
#     best = min(abs(ratio - hr) / hr for hr in harmonic_ratios)
#     # best=0 → score=100; best=0.08 (8% limit) → score ~0
#     score = max(0.0, 100.0 - (best * 1200))
#     return round(score, 2)


# def key_compatibility(key_a: str, key_b: str) -> float:
#     """
#     Score key compatibility using circle-of-fifths distance.
#     Distance 0 → 100, distance 6 → 10.
#     """
#     dist = _circle_distance(key_a, key_b)
#     # Same key gets bonus for same mode
#     note_a, mode_a = _parse_key(key_a)
#     note_b, mode_b = _parse_key(key_b)
#     same_mode_bonus = 5 if mode_a == mode_b else 0

#     scores = {0: 100, 1: 88, 2: 75, 3: 60, 4: 42, 5: 25, 6: 10}
#     base = scores.get(dist, 10)
#     return round(min(100.0, base + same_mode_bonus), 2)


# def energy_compatibility(energy_a: float, energy_b: float) -> float:
#     """
#     Score energy compatibility.
#     Slight energy increase (target slightly higher) is ideal for DJ transitions.
#     Large differences score lower.
#     """
#     diff = abs(energy_a - energy_b)
#     # Normalize: 0 diff → 100, 1.0 diff → 0
#     score = max(0.0, 100.0 - diff * 100.0)
#     return round(score, 2)


# def transition_suitability(analysis_a: dict, analysis_b: dict) -> float:
#     """
#     Heuristic transition suitability: considers BPM proximity,
#     beat regularity (how evenly spaced the beats are),
#     and key distance.
#     """
#     bpm_score = bpm_compatibility(analysis_a["bpm"], analysis_b["bpm"])
#     key_score = key_compatibility(analysis_a["estimated_key"], analysis_b["estimated_key"])

#     # Beat regularity: std of inter-beat intervals, normalized
#     def _regularity(beats: list) -> float:
#         if len(beats) < 4:
#             return 0.5
#         intervals = [beats[i + 1] - beats[i] for i in range(len(beats) - 1)]
#         mean_interval = sum(intervals) / len(intervals)
#         if mean_interval == 0:
#             return 0.5
#         cv = (sum((x - mean_interval) ** 2 for x in intervals) / len(intervals)) ** 0.5 / mean_interval
#         return max(0.0, 1.0 - cv)

#     reg_a = _regularity(analysis_a.get("beat_positions", []))
#     reg_b = _regularity(analysis_b.get("beat_positions", []))
#     regularity_score = (reg_a + reg_b) / 2 * 100

#     score = 0.4 * bpm_score + 0.35 * key_score + 0.25 * regularity_score
#     return round(score, 2)


# def score_pair(analysis_a: dict, analysis_b: dict) -> Dict[str, float]:
#     """
#     Calculate weighted compatibility score between two songs.
#     Returns component scores and weighted total.
#     """
#     bpm = bpm_compatibility(analysis_a["bpm"], analysis_b["bpm"])
#     key = key_compatibility(analysis_a["estimated_key"], analysis_b["estimated_key"])
#     energy = energy_compatibility(analysis_a["energy_score"], analysis_b["energy_score"])
#     transition = transition_suitability(analysis_a, analysis_b)

#     w_bpm = settings.bpm_weight
#     w_key = settings.key_weight
#     w_energy = settings.energy_weight
#     w_trans = settings.transition_weight

#     total = (w_bpm * bpm + w_key * key + w_energy * energy + w_trans * transition)

#     return {
#         "bpm": bpm,
#         "key": key,
#         "energy": energy,
#         "transition": transition,
#         "total": round(total, 2),
#     }


# def recommend_order(analyses: List[dict]) -> Dict[str, Any]:
#     """
#     Evaluate all permutations of 2–3 songs and return the best order.
#     For 2 songs: score = single pair score (2 permutations).
#     For 3 songs: score = average of sequential pair scores (6 permutations).
#     """
#     n = len(analyses)
#     if n not in (2, 3):
#         raise ValueError("2 or 3 analyses required.")

#     best_order = None
#     best_score = -1.0
#     all_perms = []

#     for perm in permutations(range(n)):
#         if n == 2:
#             a, b = perm
#             sc = score_pair(analyses[a], analyses[b])["total"]
#             avg_score = sc
#             pair_scores_map = {
#                 f"{analyses[a]['song_id']}-{analyses[b]['song_id']}": sc,
#             }
#         else:
#             a, b, c = perm
#             score_ab = score_pair(analyses[a], analyses[b])["total"]
#             score_bc = score_pair(analyses[b], analyses[c])["total"]
#             avg_score = (score_ab + score_bc) / 2
#             pair_scores_map = {
#                 f"{analyses[a]['song_id']}-{analyses[b]['song_id']}": score_ab,
#                 f"{analyses[b]['song_id']}-{analyses[c]['song_id']}": score_bc,
#             }

#         perm_data = {
#             "order": [analyses[idx]["song_id"] for idx in perm],
#             "score": round(avg_score, 2),
#             "pair_scores": pair_scores_map,
#         }
#         all_perms.append(perm_data)

#         if avg_score > best_score:
#             best_score = avg_score
#             best_order = perm_data["order"]

#     all_perms.sort(key=lambda x: x["score"], reverse=True)

#     return {
#         "order": best_order,
#         "score": round(best_score, 2),
#         "all_permutations": all_perms,
#     }

"""
Module E — Musical Compatibility Engine
Scores song pairs and recommends optimal play order for 2 or more songs.
"""

from __future__ import annotations

from itertools import permutations
from typing import List, Dict, Any

from app.config import settings

# ---------------------------------------------------------------------------
# Circle-of-fifths distance lookup
# ---------------------------------------------------------------------------
_CIRCLE_MAJOR = ["C", "G", "D", "A", "E", "B", "F#", "Db", "Ab", "Eb", "Bb", "F"]
_CIRCLE_MINOR = ["A", "E", "B", "F#", "C#", "G#", "D#", "Bb", "F", "C", "G", "D"]

_ENHARMONIC = {
    "C#": "Db",
    "D#": "Eb",
    "F#": "Gb",
    "G#": "Ab",
    "A#": "Bb",
    "Db": "Db",
    "Eb": "Eb",
    "Gb": "F#",
    "Ab": "Ab",
    "Bb": "Bb",
}


def _normalize_note(note: str) -> str:
    return _ENHARMONIC.get(note, note)


def _parse_key(key_str: str) -> tuple[str, str]:
    """Parse 'C major' -> ('C', 'major'). Returns ('C', 'major') on failure."""
    parts = key_str.strip().split()
    if len(parts) >= 2:
        return _normalize_note(parts[0]), parts[1].lower()
    return "C", "major"


def _circle_distance(key_a: str, key_b: str) -> int:
    """Minimum distance between two keys on the extended circle of fifths (0..6)."""
    note_a, mode_a = _parse_key(key_a)
    note_b, mode_b = _parse_key(key_b)

    circles = {
        "major": _CIRCLE_MAJOR,
        "minor": _CIRCLE_MINOR,
    }

    def pos(note: str, mode: str) -> int:
        circle = circles.get(mode, _CIRCLE_MAJOR)
        try:
            return circle.index(_normalize_note(note))
        except ValueError:
            return 0

    pos_a = pos(note_a, mode_a)
    pos_b = pos(note_b, mode_b)

    dist = abs(pos_a - pos_b)
    return min(dist, 12 - dist)


# ---------------------------------------------------------------------------
# Individual component scorers (all return 0-100)
# ---------------------------------------------------------------------------


def bpm_compatibility(bpm_a: float, bpm_b: float) -> float:
    if bpm_a <= 0 or bpm_b <= 0:
        return 50.0

    ratio = bpm_a / bpm_b
    harmonic_ratios = [0.5, 1.0, 2.0]
    best = min(abs(ratio - hr) / hr for hr in harmonic_ratios)
    score = max(0.0, 100.0 - (best * 1200))
    return round(score, 2)


def key_compatibility(key_a: str, key_b: str) -> float:
    dist = _circle_distance(key_a, key_b)
    note_a, mode_a = _parse_key(key_a)
    note_b, mode_b = _parse_key(key_b)
    same_mode_bonus = 5 if mode_a == mode_b else 0

    scores = {0: 100, 1: 88, 2: 75, 3: 60, 4: 42, 5: 25, 6: 10}
    base = scores.get(dist, 10)
    return round(min(100.0, base + same_mode_bonus), 2)


def energy_compatibility(energy_a: float, energy_b: float) -> float:
    diff = abs(energy_a - energy_b)
    score = max(0.0, 100.0 - diff * 100.0)
    return round(score, 2)


def transition_suitability(analysis_a: dict, analysis_b: dict) -> float:
    bpm_score = bpm_compatibility(analysis_a["bpm"], analysis_b["bpm"])
    key_score = key_compatibility(
        analysis_a["estimated_key"], analysis_b["estimated_key"]
    )

    def _regularity(beats: list) -> float:
        if len(beats) < 4:
            return 0.5
        intervals = [beats[i + 1] - beats[i] for i in range(len(beats) - 1)]
        mean_interval = sum(intervals) / len(intervals)
        if mean_interval == 0:
            return 0.5
        cv = (
            sum((x - mean_interval) ** 2 for x in intervals) / len(intervals)
        ) ** 0.5 / mean_interval
        return max(0.0, 1.0 - cv)

    reg_a = _regularity(analysis_a.get("beat_positions", []))
    reg_b = _regularity(analysis_b.get("beat_positions", []))
    regularity_score = (reg_a + reg_b) / 2 * 100

    score = 0.4 * bpm_score + 0.35 * key_score + 0.25 * regularity_score
    return round(score, 2)


def score_pair(analysis_a: dict, analysis_b: dict) -> Dict[str, float]:
    bpm = bpm_compatibility(analysis_a["bpm"], analysis_b["bpm"])
    key = key_compatibility(analysis_a["estimated_key"], analysis_b["estimated_key"])
    energy = energy_compatibility(
        analysis_a["energy_score"], analysis_b["energy_score"]
    )
    transition = transition_suitability(analysis_a, analysis_b)

    w_bpm = settings.bpm_weight
    w_key = settings.key_weight
    w_energy = settings.energy_weight
    w_trans = settings.transition_weight

    total = w_bpm * bpm + w_key * key + w_energy * energy + w_trans * transition

    return {
        "bpm": bpm,
        "key": key,
        "energy": energy,
        "transition": transition,
        "total": round(total, 2),
    }


def recommend_order(analyses: List[dict]) -> Dict[str, Any]:
    """
    Find optimal play order for 2 or more songs.
    - Up to 8 songs: evaluates all N! permutations using precomputed pair matrix.
    - More than 8 songs: uses multi-start greedy + 2-opt optimization.
    """
    n = len(analyses)
    if n < 2:
        raise ValueError("At least 2 analyses required.")

    # Precompute N x N pairwise score matrix once
    pair_matrix = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            if i != j:
                pair_matrix[i][j] = score_pair(analyses[i], analyses[j])["total"]

    def _build_perm_entry(idx_seq: List[int]) -> Dict[str, Any]:
        total = 0.0
        pair_scores_map = {}
        for k in range(len(idx_seq) - 1):
            u, v = idx_seq[k], idx_seq[k + 1]
            sc = pair_matrix[u][v]
            total += sc
            pair_scores_map[f"{analyses[u]['song_id']}-{analyses[v]['song_id']}"] = sc
        avg_score = total / (len(idx_seq) - 1)
        return {
            "order": [analyses[idx]["song_id"] for idx in idx_seq],
            "score": round(avg_score, 2),
            "pair_scores": pair_scores_map,
        }

    all_perms: List[Dict[str, Any]] = []

    if n <= 8:
        for perm in permutations(range(n)):
            all_perms.append(_build_perm_entry(list(perm)))
    else:
        # Multi-start greedy + 2-opt local search for large tracklists (9+ songs)
        seen_orders = set()
        for start in range(n):
            visited = [start]
            unvisited = set(range(n)) - {start}
            while unvisited:
                curr = visited[-1]
                nxt = max(unvisited, key=lambda cand: pair_matrix[curr][cand])
                visited.append(nxt)
                unvisited.remove(nxt)

            # 2-opt refinement
            improved = True
            while improved:
                improved = False
                for i in range(1, n - 1):
                    for j in range(i + 1, n):
                        candidate = (
                            visited[:i] + visited[i : j + 1][::-1] + visited[j + 1 :]
                        )
                        old_score = sum(
                            pair_matrix[visited[k]][visited[k + 1]]
                            for k in range(n - 1)
                        )
                        new_score = sum(
                            pair_matrix[candidate[k]][candidate[k + 1]]
                            for k in range(n - 1)
                        )
                        if new_score > old_score:
                            visited = candidate
                            improved = True

            key_tuple = tuple(visited)
            if key_tuple not in seen_orders:
                seen_orders.add(key_tuple)
                all_perms.append(_build_perm_entry(visited))

    all_perms.sort(key=lambda x: x["score"], reverse=True)
    top_perms = all_perms[:20]  # keep response payload lightweight
    best = top_perms[0]

    return {
        "order": best["order"],
        "score": best["score"],
        "all_permutations": top_perms,
    }
