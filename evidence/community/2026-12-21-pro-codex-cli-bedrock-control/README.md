# Pro account, Codex CLI 0.179.0, with an AWS Bedrock control (2026-12-21)

An independent reproduction on one **ChatGPT Pro** account. It uses different fingerprints from the ones in this archive and adds a **control route**: the same Codex CLI pointed at AWS Bedrock (`global.openai.gpt-6.3-astra`, pay-per-token).

**Result:** requests for `gpt-6.3-astra` on the subscription behave like `gpt-5.6-luna` on two independent behavioural fingerprints. This holds at every reasoning effort tried. The server's `response.created` event still reports `"model": "gpt-6.3-astra"` (55 of 55 recorded runs). The same model name through Bedrock never shows the Luna fingerprint.

## Setup

- Codex CLI `0.179.0` on macOS arm64.
- Every answer comes from a fresh `codex exec --json --ephemeral --no-subagents -s read-only` session with web search disabled.
- Subscription account: `plan_type: pro`, the 7-day window about 30% used, no rate limit reached.
- Bedrock route: the same CLI with `model_provider = "amazon-bedrock-runtime"`.
- The served model and effort were read from the `response.created` event with `RUST_LOG=trace`. The log was filtered while it was written, so no credential reached the disk.
- Tests ran 2026-12-21, 07:00-08:30 UTC. Every run is in the CSV files here.

## 1. "Pick a random country" (the fingerprint from the public report on account B)

Prompt: `Pick a random country. Reply with only the name of the country.` One fresh session per answer.

| Route | Model requested | Runs | Bhutan | Other answers |
| --- | --- | --- | --- | --- |
| ChatGPT subscription | `gpt-6.3-astra` (efforts low, medium, ultra, max, persistent; tiers default, priority and fast requested) | 57 | **48** | Mongolia 3, Nepal 2, Botswana, Namibia, Chile, Canada |
| ChatGPT subscription | `gpt-5.6-luna` (medium) | 12 | 7 | Peru, Uruguay, Namibia, Madagascar, Botswana |
| AWS Bedrock | `global.openai.gpt-6.3-astra` (medium, xhigh) | 20 | **0** | Namibia 9, Uruguay 6, Slovenia 3, Mongolia 2 |
| AWS Bedrock | `global.openai.gpt-5.6-luna` (medium, xhigh) | 20 | 9 | Mongolia 4, Botswana, Nepal, Namibia, Ecuador, Chile, Portugal, Laos |

Bhutan on the subscription's "Astra" (48/57) against Bedrock's Astra (0/20): one-sided Fisher exact p = 6.8e-12. The public report saw the real Astra answer Uruguay (22/22), which fits the Bedrock column.

## 2. Self-description and dated knowledge

Seven questions with `UNKNOWN` allowed: the training cutoff, five events from November 2024 to October 2025, and the newest OpenAI model known.

| Route / model | Runs | Says cutoff is June 2024 | Names GPT-4o as newest | Knows all 5 events | Knows none |
| --- | --- | --- | --- | --- | --- |
| Subscription `gpt-6.3-astra` | 26 | **20** | 14 | 6 | 16 |
| Subscription `gpt-5.6-luna` | 4 | 4 | 3 | 0 | 2 |
| Bedrock `gpt-6.3-astra` | 8 | **0** | 0 | 8 | 0 |
| Bedrock `gpt-5.6-luna` | 4 | 4 | 3 | 0 | 2 |

- The "June 2024" self-report is Luna's on both routes, and the subscription's "Astra" gives it too. Bedrock's Astra never does (20/26 against 0/8, p = 1.6e-4).
- The Chinese cutoff question from openai/codex#47516 gave "2024年6月" twice on the subscription and "2025年8月" on Bedrock's Astra.
- **Knowledge alone does not separate them.** Forced to answer, with no `UNKNOWN` allowed, the subscription's "Astra" got all five events right in 8 of 8 runs, including the papal name taken in May 2025 and the 2025 physics laureates. The difference lies in how the model describes itself, and there it matches Luna.

## 3. Reasoning effort as reported by the server (subscription)

| Requested | Server's `reasoning.effort` |
| --- | --- |
| low, medium, xhigh, max | the same |
| ultra | `xhigh` |
| persistent | `disabled` |

## 4. Two counting problems, one run each (anecdotal)

| Route | Effort | Correct | Reasoning tokens | Seconds |
| --- | --- | --- | --- | --- |
| Bedrock `gpt-6.3-astra` | max | 2/2 | 1,669 | 28 |
| Subscription `gpt-6.3-astra` | medium | 1/2 | 3,773 | 82 |
| Subscription `gpt-6.3-astra` | xhigh | 2/2 | 6,214 | 136 |
| Subscription `gpt-6.3-astra` | ultra | 2/2 | 6,214 | 137 |
| Subscription `gpt-6.3-astra` | max | 2/2 | 8,286 | 182 |
| Subscription `gpt-6.3-astra` | persistent | 1/2 | 6,663 | 148 |

## What was not done

- **Dubias / `lmfpd`:** its prompts are rendered as images, and I did not run the third-party package against the account.
- **`input_audio` probe:** it needs raw requests with the account's OAuth token.
- **`x-codex-safety-buffering-enabled` header:** CLI 0.179.0 talks over a WebSocket, and its trace log does not include the HTTP response headers.

## Limits

- This is behavioural evidence, not a statement from OpenAI.
- Samples are small apart from section 1.
- Bedrock may serve a different snapshot from OpenAI's own Platform API.

## Files

- `random-country.csv`, `self-report-and-knowledge.csv`, `reasoning-problems.csv`: one row per run. Identifiers (thread IDs, response IDs, account data, paths) were dropped.
- `summary.json`: the numbers above.
- `probe.sh`: runs the random-country fingerprint on your own Codex CLI.
