# Verification & Reproduction

## 1. Re-score the archived samples in this repository

```sh
pip install lmfpd
python3 scripts/verify_samples.py
```

This loads `evidence/dubias-samples-sanitized.json` (Dec 20) and `evidence/dec24-silent-audio-drop.json` (Dec 24) and runs the official [Dubias (`lmfpd`)](https://github.com/Ikaleio/dubias) detector locally against its public reference bank.

## 2. Check your own Codex CLI account

Requires Node.js 22+ and the official OpenAI Codex CLI:

```sh
npx lmfpd@latest --codex-cli -m gpt-6.3-astra -e low
```

## 3. Check your own ChatGPT Web account

1. Open [lm.ikale.io](https://lm.ikale.io/).
2. Copy each of the 3 integer-selection prompts into separate new conversations with `GPT-6.3 Astra` selected and tools/code execution disabled.
3. Paste the 3 replies back into the detector to compare against the reference bank.

## 4. `input_audio` capability check (updated Dec 24, 2026)

**Important:** Checking only for `HTTP 200` vs. `HTTP 400` no longer works.

- **Dec 20–21:** Downgraded `gpt-5.6-luna` accounts rejected `input_audio` with `HTTP 400`:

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

- **As of Dec 24:** Downgraded accounts no longer return `HTTP 400`. Instead, the backend silently strips the `input_audio` attachment and returns `HTTP 200` with a normal completed response.

To avoid false "clean" results:

1. **44-byte empty WAV check:** Real `gpt-6.3-astra` tries to decode the empty WAV and returns `audio_too_short` (plus the response header `x-codex-safety-buffering-enabled: true`). A downgraded `gpt-5.6-luna` route ignores the audio completely and finishes normally (`response.completed`, e.g. `"OK"`) with `x-codex-safety-buffering-enabled` absent.
2. **Real 1-second audio check:** Send a 1-second 440 Hz tone (or short spoken clip) and ask *"Describe what you hear in the audio, or say if you received no audio."* Real `gpt-6.3-astra` describes the beep; downgraded routes reply that they received no audio.
