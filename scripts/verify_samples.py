#!/usr/bin/env python3
"""Re-score the sanitized Dubias integer samples in evidence/."""
import json
import os
import lmfpd

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEC20_PATH = os.path.join(BASE, "evidence", "dubias-samples-sanitized.json")
DEC24_PATH = os.path.join(BASE, "evidence", "dec24-silent-audio-drop.json")

sources = [
    *lmfpd.DEFAULT_DATA_URLS,
    "https://cdn.jsdelivr.net/npm/lmfpd-data@latest/",
    "https://unpkg.com/lmfpd-data@latest/",
    "https://raw.githubusercontent.com/Ikaleio/dubias/main/data/",
]
detector = lmfpd.load(source=sources)
print(f"Dubias reference bank built_at: {detector.built_at}\n")

print("=== 2026-12-20 UTC: Same Team Workspace (4 Seats) ===")
with open(DEC20_PATH, "r", encoding="utf-8") as f:
    dec20 = json.load(f)

for seat in dec20["seats"]:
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
        f"{seat['seat']:14s} | 5h={seat['primary_5h_used_pct']:2d}% 7d={seat['secondary_7d_used_pct']:2d}% | "
        f"input_audio={seat['input_audio_probe']['http_status']} | "
        f"match={res['prediction']:14s} ({prob_pct:8s}) | per_sample=[{per_str}]"
    )

if os.path.exists(DEC24_PATH):
    print("\n=== 2026-12-24 UTC: Silent Audio Drop Check (6 Paid Accounts) ===")
    with open(DEC24_PATH, "r", encoding="utf-8") as f:
        dec24 = json.load(f)

    def model_prob_str(res, target):
        for r in res.get("results", []):
            if r["model"] == target:
                if r.get("probability") is not None:
                    return f"{r['probability'] * 100:.3f}%"
                return f"score {r['score']:.2f}"
        return "0.000%" if res.get("probability") is not None else "n/a"

    for acct in dec24["accounts"]:
        samples = [
            {"expected_count": s["expected_count"], "text": s["text"]}
            for s in acct["dubias_samples"]
        ]
        res = detector.analyze(samples)
        prob = res.get("probability")
        prob_pct = f"{prob * 100:.3f}%" if prob is not None else f"partial ({len(samples)}/3)"
        wav = acct["pass1_44b_wav"]["result"]
        sbuf = "true" if acct["pass1_44b_wav"]["safety_buffering_header_present"] else "absent"
        luna6 = model_prob_str(res, "gpt-6-luna")
        print(
            f"{acct['account']:14s} ({acct['plan_type']:4s}) | 44B={wav:18s} | sbuf={sbuf:6s} | "
            f"match={res['prediction']:14s} ({prob_pct:13s}) | gpt-6-luna={luna6}"
        )

    flip = dec24.get("mid_test_flip")
    if flip:
        after_samples = [
            {"expected_count": s["expected_count"], "text": s["text"]}
            for s in flip["after"]["dubias_samples"]
        ]
        res = detector.analyze(after_samples)
        prob = res.get("probability")
        prob_pct = f"{prob * 100:.3f}%" if prob is not None else "partial"
        luna6 = model_prob_str(res, "gpt-6-luna")
        print(
            f"\nMid-test flip ({flip['account']}, {flip['after_utc']}): "
            f"44B={flip['after']['wav_44b_result']} | sbuf=absent | "
            f"match={res['prediction']} ({prob_pct}) | gpt-6-luna={luna6}"
        )
