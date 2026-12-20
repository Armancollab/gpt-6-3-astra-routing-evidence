#!/usr/bin/env python3
"""Re-score the sanitized Dubias integer samples in evidence/dubias-samples-sanitized.json."""
import json
import os
import lmfpd

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE, "evidence", "dubias-samples-sanitized.json")

with open(DATA_PATH, "r", encoding="utf-8") as f:
    payload = json.load(f)

sources = [
    *lmfpd.DEFAULT_DATA_URLS,
    "https://cdn.jsdelivr.net/npm/lmfpd-data@latest/",
    "https://unpkg.com/lmfpd-data@latest/",
    "https://raw.githubusercontent.com/Ikaleio/dubias/main/data/",
]
detector = lmfpd.load(source=sources)
print(f"Dubias reference bank built_at: {detector.built_at}\n")

for seat in payload["seats"]:
    samples = [
        {"expected_count": s["expected_count"], "text": s["text"]}
        for s in seat["dubias_samples"]
    ]
    res = detector.analyze(samples)
    per = [detector.analyze([s]) for s in samples]
    per_str = ", ".join(f"{a['prediction']}:{a['ranking_score']:.2f}" for a in per)
    prob = res.get("probability")
    prob_pct = f"{prob * 100:.3f}%" if prob is not None else "n/a"
    print(
        f"{seat['seat']:12s} | 5h={seat['primary_5h_used_pct']:2d}% 7d={seat['secondary_7d_used_pct']:2d}% | "
        f"input_audio={seat['input_audio_probe']['http_status']} | "
        f"match={res['prediction']:14s} ({prob_pct:8s}) | per_sample=[{per_str}]"
    )
