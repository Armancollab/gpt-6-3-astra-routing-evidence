# Silent `gpt-6.3-astra` → `gpt-5.6-luna` Account Downgrades (Evidence Archive)

Sanitized HTTP capability and model-fingerprinting evidence captured on **2026-12-20 UTC** across **4 seats on the same paid ChatGPT Team workspace** requesting `model: "gpt-6.3-astra"`.

All personal identifiers (emails, account IDs, OAuth tokens, request IDs, and `x-codex-turn-state` headers) have been stripped.

## Summary of Findings

All 4 seats sent identical requests to `POST https://chatgpt.com/backend-api/codex/responses` with `model: "gpt-6.3-astra"`. Every seat received `"model": "gpt-6.3-astra"` in the response envelope and `x-codex-active-limit: premium` with no UI or API warning.

| Seat | 5h / 7d Usage | `input_audio` WAV Probe | `x-codex-safety-buffering-enabled` | Dubias 3-Sample Match (`lmfpd`) | Calibrated Probability |
| --- | --- | --- | --- | --- | --- |
| **Team Seat 1** | 0% / 0% | `HTTP 200 OK` | `true` | `gpt-6.3-astra` (3/3) | **98.71%** |
| **Team Seat 2** | 0% / 0% | `HTTP 400` (`Audio input is not supported by this model.`) | absent | `gpt-5.6-luna` (3/3) | **99.999%** |
| **Team Seat 3** | 53% / 8% | `HTTP 400` (`Audio input is not supported by this model.`) | absent | `gpt-5.6-luna` (3/3) | **99.998%** |
| **Team Seat 4** | 0% / 0% | `HTTP 400` (`Audio input is not supported by this model.`) | absent | `gpt-5.6-luna` (3/3) | **99.948%** |

Three independent signals agreed 100% across all 4 seats:

1. **Native audio capability (`input_audio`):** GPT-6.3 Astra natively supports WAV audio input on Responses (`HTTP 200`). `gpt-5.6-luna` does not (`HTTP 400: Audio input is not supported by this model.`).
2. **Statistical model fingerprint ([Dubias / `lmfpd`](https://github.com/Ikaleio/dubias), reference bank `2026-12-18`):** Seat 1 matched `gpt-6.3-astra` on 3/3 independent prompts (98.71%). Seats 2, 3, and 4 matched `gpt-5.6-luna` on 3/3 independent prompts (99.95%–99.999%) while still echoing `"model": "gpt-6.3-astra"`.
3. **Response header diff:** `x-codex-safety-buffering-enabled: true` was returned on Seat 1 and omitted on Seats 2–4.

---

## Visuals

### 1. Controlled Seat Comparison (Same Workspace, Both at 0% Quota)
![Controlled Seat Comparison](images/01-proof-card.png)

### 2. HTTP Capability & Fingerprint Diff
![HTTP Capability and Fingerprint Diff](images/03-raw-http-diff.png)

### 3. All 4 Seats on the Same Team Workspace
![4-Seat Team Workspace Matrix](images/02-workspace-matrix.png)

---

## Paid Platform API vs. Subscription Routing

This is account-level routing on ChatGPT/Codex subscriptions, not a global weight change on the paid OpenAI Platform API:

- **[AI Stupid Level (`aistupidlevel.info/models/gpt-6-3-astra`)](https://aistupidlevel.info/models/gpt-6-3-astra):** Probing `api.openai.com` directly as of 2026-12-20 UTC — **94 ± 2.2 / 100**, joint **#1 of 30 models** across Coding, Reasoning, and Tool Use, zero drift alerts.
- **[threejseval.com](https://threejseval.com/):** `GPT-6.3 Astra` ranked **#1 of 59 models** as of 2026-12-20 UTC.

---

## Independently Re-Score the Raw Samples in This Repo

The raw 3-sample integer replies from all 4 Team seats are included in [`evidence/dubias-samples-sanitized.json`](evidence/dubias-samples-sanitized.json). Anyone can independently re-score them using the open-source [`lmfpd`](https://github.com/Ikaleio/dubias) package:

```sh
pip install lmfpd
python3 scripts/verify_samples.py
```

See [`REPRODUCE.md`](REPRODUCE.md) for instructions on testing your own ChatGPT/Codex account.

---

## Repository Contents

- [`images/01-proof-card.png`](images/01-proof-card.png) — Seat 1 vs. Seat 2 controlled comparison (0% usage)
- [`images/03-raw-http-diff.png`](images/03-raw-http-diff.png) — Sanitized `input_audio` HTTP 200 vs. HTTP 400 and Dubias diff
- [`images/02-workspace-matrix.png`](images/02-workspace-matrix.png) — All 4 Team seats and Platform API comparison
- [`evidence/team-seats-summary.json`](evidence/team-seats-summary.json) — Structured audit summary
- [`evidence/dubias-samples-sanitized.json`](evidence/dubias-samples-sanitized.json) — Raw sanitized integer replies for independent re-scoring
- [`scripts/verify_samples.py`](scripts/verify_samples.py) — Re-scoring script using `lmfpd`
- [`REPRODUCE.md`](REPRODUCE.md) — Steps to test your own account

---

## Related Public Reports (Dec 2026)

- [openai/codex#67455](https://github.com/openai/codex/issues/67455) — Account-specific capacity errors + Luna fingerprint under `gpt-6.3-astra`
- [openai/codex#68846](https://github.com/openai/codex/issues/68846) — Quality drop after capacity retries on `gpt-6.3-astra`
- [openai/codex#69123](https://github.com/openai/codex/issues/69123) — Silent downgrade of `gpt-6.3-astra` / `gpt-6.2-astra` to `gpt-5.6-luna`
- [openai/codex#69395](https://github.com/openai/codex/issues/69395) — Cross-platform quality degradation on paid subscriptions
- [OpenAI Community #1440521](https://community.openai.com/t/pro-100-cannot-use-gpt-6-3-astra-in-codex-silently-routed-to-gpt-5-6-luna-support-ai-blocks-human-refund-escalation-case-23503965/1440521) — Pro 100 account silently routed to `gpt-5.6-luna` (99.9964% Dubias match) with 96% quota remaining; OpenAI Support replied that access can be *"temporarily limited even when you have usage left and see no warning."*
