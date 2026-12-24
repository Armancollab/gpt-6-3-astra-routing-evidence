# Silent `gpt-6.3-astra` → `gpt-5.6-luna` Account Downgrades (Evidence Archive)

Sanitized HTTP capability and model-fingerprinting evidence showing paid ChatGPT Plus and Team accounts requesting `model: "gpt-6.3-astra"` being silently routed to `gpt-5.6-luna` without warning.

All personal identifiers (emails, account IDs, OAuth tokens, request IDs, and `x-codex-turn-state` headers) have been stripped.

---

## Update (December 24, 2026 UTC): Audio probes now return HTTP 200, but downgraded accounts are still `gpt-5.6-luna`

A few days ago, you could catch a downgraded `gpt-6.3-astra` account in one quick request: send a small WAV audio clip, and downgraded `gpt-5.6-luna` accounts rejected it with `HTTP 400: Audio input is not supported by this model.`

On **December 24, 2026**, that `HTTP 400` error stopped showing up. Accounts that had been failing the audio test suddenly returned `HTTP 200 OK`, making audio-based checkers report them as "clean" — even though their output quality was still noticeably worse than real `gpt-6.3-astra`.

At first, we thought OpenAI might have switched downgraded accounts from `gpt-5.6-luna` to `gpt-6-luna`. We tested **6 paid accounts** (3 Team seats and 3 Plus accounts) using three checks: a real 1-second beep WAV, the 44-byte empty WAV, and the [Dubias (`lmfpd`)](https://github.com/Ikaleio/dubias) fingerprint test against the **2026-12-22** reference bank (which includes `gpt-6.3-astra`, `gpt-6-luna`, and `gpt-5.6-luna`).

Here is what we found:

1. **It is still `gpt-5.6-luna`, not `gpt-6-luna`.** Every downgraded account with a full 3-sample fingerprint matched **`gpt-5.6-luna` at 99.99%–100.00%**, while **`gpt-6-luna` scored 0.00%–0.01%**. Zero accounts matched `gpt-6-luna`.
2. **OpenAI did not add audio support — they silently drop the audio and return `HTTP 200`.** When we sent a real 1-second 440 Hz beep WAV and asked *"Describe what you hear in the audio, or say if you received no audio"*:
   - A clean `gpt-6.3-astra` account actually heard the clip and answered: **`"A short, steady, high-pitched electronic beep that cuts off abruptly."`**
   - Downgraded accounts — and explicit `gpt-5.6-luna` and `gpt-6-luna` control requests — all returned `HTTP 200` and answered: **`"I received no audio."`**
3. **Why audio testers got fooled, and how to still spot it.** On the 44-byte empty WAV, real `gpt-6.3-astra` actually tries to read the audio and returns **`audio_too_short`** (along with the header `x-codex-safety-buffering-enabled: true`). Downgraded `gpt-5.6-luna` throws the audio away before the model sees it, so it never notices the file is empty and just replies **`"OK"`** with that header missing. Any checker that treats a normal `HTTP 200` `"OK"` response as clean now false-positives every downgraded account.
4. **Accounts can flip mid-session.** `Plus Account 2` tested completely clean at 11:46 UTC (`audio_too_short`, `x-codex-safety-buffering-enabled: true`, **98.82% `gpt-6.3-astra`**, 9–26 reasoning tokens). Four minutes later at 11:50 UTC, the same account flipped to silent audio drop (`"I received no audio."`, header missing, 79–849 reasoning tokens, **99.99% `gpt-5.6-luna`** vs. **0.01% `gpt-6-luna`**).

![December 24 silent audio drop and live mid-test flip](images/06-silent-audio-drop-2026-12-24.png)

### Real 1-second 440 Hz beep test

All five requests sent the exact same 1-second 440 Hz sine-wave WAV with `instructions: "Describe what you hear in the audio, or say if you received no audio."`

| Test | Requested Model | HTTP | `x-codex-safety-buffering-enabled` | 44-byte Empty WAV | Reply to 1-second Beep |
| --- | --- | --- | --- | --- | --- |
| **Clean Plus Account 1** | `gpt-6.3-astra` | `200` | `true` | `audio_too_short` | *"A short, steady, high-pitched electronic beep that cuts off abruptly."* |
| **Degraded Team Seat 1** | `gpt-6.3-astra` | `200` | absent | `response.completed` (`OK`) | *"I received no audio."* |
| **Plus Account 2 (after flip)** | `gpt-6.3-astra` | `200` | absent | `response.completed` (`OK`) | *"I received no audio."* |
| **Control: `gpt-5.6-luna`** | `gpt-5.6-luna` | `200` | absent | `response.completed` (`OK`) | *"I received no audio."* |
| **Control: `gpt-6-luna`** | `gpt-6-luna` | `200` | absent | `response.completed` (`OK`) | *"I received no audio."* |

### All 6 paid accounts tested (December 24, 2026, 11:45–11:54 UTC)

| Account | Plan | 44-byte WAV (Pass 1) | `safety-buffering` | Dubias Match (`lmfpd`, Dec 22 bank) | `gpt-6-luna` Prob / Score | Reasoning Tokens (`low`) | Pass 2 (7 min later) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **Plus Account 1** | Plus | `audio_too_short` | `true` | **`gpt-6.3-astra`** (99.75%, 3/3) | 0.00% | 15, 19, 9 | Clean (`audio_too_short`) |
| **Plus Account 2** | Plus | `audio_too_short` | `true` | Pass 1: **`gpt-6.3-astra`** (98.82%)<br>Post-flip: **`gpt-5.6-luna`** (99.99%) | 0.01% (post-flip) | Pass 1: 26, 15, 9<br>Post: 79, 849, 102 | **Flipped** (`OK`, header absent) |
| **Plus Account 3** | Plus | `completed` (`OK`) | absent | **`gpt-5.6-luna`** (100.00%, 3/3) | 0.00% | 150, 103, 219 | Degraded (`OK`, header absent) |
| **Team Seat 1** | Team | `completed` (`OK`) | absent | **`gpt-5.6-luna`** (100.00%, 3/3) | 0.00% | 90, 119, 86 | Degraded (`OK`, header absent) |
| **Team Seat 2** | Team | `completed` (`OK`) | absent | **`gpt-5.6-luna`** (100.00%, 3/3) | 0.00% | 125, 151, 65 | Degraded (`OK`, header absent) |
| **Team Seat 3** | Team | `completed` (`OK`) | absent | **`gpt-5.6-luna`** (partial 2/3, 4.24) | score 2.24 | 88, 106 | Degraded (`OK`, header absent) |

All raw sanitized integer replies for these 6 accounts and the mid-test flip are in [`evidence/dec24-silent-audio-drop.json`](evidence/dec24-silent-audio-drop.json) and can be re-scored directly with `python3 scripts/verify_samples.py`.

---

## Original Audit (December 20, 2026 UTC): 4 Seats on the Same Team Workspace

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

## Does rolling back Codex CLI restore audio support?

**December 21, 2026 UTC**

We saw reports that rolling back to Codex CLI `0.177.4` fixed the issue. We tested the official `0.177.4` and `0.179.0` releases across two ChatGPT Plus accounts. **Rolling back did not restore audio support in our tests.**

We requested `gpt-6.3-astra` with medium reasoning effort. We used the same prompts, started a fresh session for each task and varied which version ran first.

### Audio results

We added the same 44-byte WAV to requests generated by each release. We tested each combination twice. Both runs gave the same result.

| Audio response | 0.177.4 | 0.179.0 |
| --- | --- | --- |
| Audio recognized | HTTP 200 | HTTP 200 |
| Audio rejected | HTTP 400 | HTTP 400 |

The first account returned `audio_too_short`. The second returned `Audio input is not supported by this model.` We use these responses to label the results below. The audio check alone cannot identify the model that served a request.

### Reasoning tokens on the same scheduling task

On task A, both accounts gave the correct answer. With `0.177.4`, the account that rejected audio used 1,643 reasoning tokens compared with 69 on the other account. With `0.179.0`, the counts were 1,315 and 66. That is about **20 to 24 times as many reasoning tokens** on the same task.

![Reported reasoning tokens for scheduling tasks A, B and C by CLI version and audio response](images/04-reasoning-token-comparison.png)

### Time to solve the scheduling tasks

| CLI / task | Audio 200 | Audio 400 |
| --- | ---: | ---: |
| 0.177.4 / A | 6.4 s | 34.9 s |
| 0.177.4 / B | 6.7 s | 44.3 s |
| 0.177.4 / C | 5.6 s | 37.8 s |
| 0.179.0 / A | 4.8 s | 28.1 s |
| 0.179.0 / B | 7.7 s | Timeout at 60.4 s |
| 0.179.0 / C | 6.3 s | 45.1 s |

We repeated task B on the account that timed out. Both versions answered correctly. The retry took 43.2 seconds on `0.179.0` and 45.0 seconds on `0.177.4`.

![First attempt times for the same scheduling prompts across both CLI releases](images/05-cli-version-comparison.png)

### Python bug fix

Each run produced a fix for the same two Python files. Every fix passed all 500 test cases.

| Codex CLI | Audio probe | Reasoning tokens | Time |
| --- | --- | ---: | ---: |
| 0.177.4 | HTTP 200 | 9 | 8.5 s |
| 0.177.4 | HTTP 400 | 1,034 | 27.9 s |
| 0.179.0 | HTTP 200 | 0 | 8.0 s |
| 0.179.0 | HTTP 400 | 1,394 | 34.9 s |

See the [benchmark results (CSV)](evidence/cli-version-comparison.csv) and [reasoning token comparisons (JSON)](evidence/reasoning-token-analysis.json). In the CSV, `logic` marks the scheduling tasks and `patch` marks the Python fix. A blank token count means the request timed out.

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

The raw integer replies from both the Dec 20 Team seats ([`evidence/dubias-samples-sanitized.json`](evidence/dubias-samples-sanitized.json)) and the Dec 24 6-account audit + mid-test flip ([`evidence/dec24-silent-audio-drop.json`](evidence/dec24-silent-audio-drop.json)) are included in this repo. Anyone can independently re-score them using the open-source [`lmfpd`](https://github.com/Ikaleio/dubias) package:

```sh
pip install lmfpd
python3 scripts/verify_samples.py
```

See [`REPRODUCE.md`](REPRODUCE.md) for instructions on testing your own ChatGPT/Codex account.

---

## Repository Contents

- [`images/06-silent-audio-drop-2026-12-24.png`](images/06-silent-audio-drop-2026-12-24.png) — Dec 24 silent audio drop (1s beep test) and live mid-test flip (`gpt-6.3-astra` → `gpt-5.6-luna`)
- [`evidence/dec24-silent-audio-drop.json`](evidence/dec24-silent-audio-drop.json) — Dec 24 sanitized 6-account audit, 1s beep test, and mid-test flip samples
- [`images/01-proof-card.png`](images/01-proof-card.png) — Seat 1 vs. Seat 2 controlled comparison (0% usage)
- [`images/03-raw-http-diff.png`](images/03-raw-http-diff.png) — Sanitized `input_audio` HTTP 200 vs. HTTP 400 and Dubias diff
- [`images/02-workspace-matrix.png`](images/02-workspace-matrix.png) — All 4 Team seats and Platform API comparison
- [`images/04-reasoning-token-comparison.png`](images/04-reasoning-token-comparison.png) — Dec 21 reasoning token comparison across Codex CLI versions
- [`images/05-cli-version-comparison.png`](images/05-cli-version-comparison.png) — Dec 21 task completion time comparison across Codex CLI versions
- [`evidence/team-seats-summary.json`](evidence/team-seats-summary.json) — Dec 20 structured audit summary
- [`evidence/dubias-samples-sanitized.json`](evidence/dubias-samples-sanitized.json) — Dec 20 raw sanitized integer replies for independent re-scoring
- [`evidence/cli-version-comparison.csv`](evidence/cli-version-comparison.csv) — Dec 21 Codex CLI rollback benchmark results
- [`evidence/reasoning-token-analysis.json`](evidence/reasoning-token-analysis.json) — Dec 21 reasoning token comparisons
- [`scripts/verify_samples.py`](scripts/verify_samples.py) — Re-scoring script using `lmfpd`
- [`REPRODUCE.md`](REPRODUCE.md) — Steps to test your own account

---

## Related Public Reports (Dec 2026)

- [openai/codex#67455](https://github.com/openai/codex/issues/67455) — Account-specific capacity errors + Luna fingerprint under `gpt-6.3-astra`
- [openai/codex#68846](https://github.com/openai/codex/issues/68846) — Quality drop after capacity retries on `gpt-6.3-astra`
- [openai/codex#69123](https://github.com/openai/codex/issues/69123) — Silent downgrade of `gpt-6.3-astra` / `gpt-6.2-astra` to `gpt-5.6-luna`
- [openai/codex#69395](https://github.com/openai/codex/issues/69395) — Cross-platform quality degradation on paid subscriptions
- [OpenAI Community #1440521](https://community.openai.com/t/pro-100-cannot-use-gpt-6-3-astra-in-codex-silently-routed-to-gpt-5-6-luna-support-ai-blocks-human-refund-escalation-case-23503965/1440521) — Pro 100 account silently routed to `gpt-5.6-luna` (99.9964% Dubias match) with 96% quota remaining; OpenAI Support replied that access can be *"temporarily limited even when you have usage left and see no warning."*
