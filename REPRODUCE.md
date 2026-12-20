# Verification & Reproduction

## 1. Re-score the archived samples in this repository

```sh
pip install lmfpd
python3 scripts/verify_samples.py
```

This loads `evidence/dubias-samples-sanitized.json` and runs the official [Dubias (`lmfpd`)](https://github.com/Ikaleio/dubias) detector locally against its public reference bank.

## 2. Check your own Codex CLI account

Requires Node.js 22+ and the official OpenAI Codex CLI:

```sh
npx lmfpd@latest --codex-cli -m gpt-6.3-astra -e low
```

## 3. Check your own ChatGPT Web account

1. Open [lm.ikale.io](https://lm.ikale.io/).
2. Copy each of the 3 integer-selection prompts into separate new conversations with `GPT-6.3 Astra` selected and tools/code execution disabled.
3. Paste the 3 replies back into the detector to compare against the reference bank.

## 4. `input_audio` capability check

Real `gpt-6.3-astra` accepts inline WAV audio (`type: "input_audio"`) on the Responses endpoint (`HTTP 200`). Silently downgraded `gpt-5.6-luna` accounts reject the same payload on `model: "gpt-6.3-astra"` with:

```json
{
  "error": {
    "code": "invalid_value",
    "message": "Audio input is not supported by this model.",
    "param": "input",
    "type": "invalid_request_error"
  }
}
```
