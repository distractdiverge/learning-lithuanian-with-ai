# Lithuanian Practice Loop

Local pipeline for practicing Lithuanian pronunciation and grammar on
Apple Silicon. All inference local; no API calls.

```
practice.py        ← CLI orchestrator
    │
    ├── llm.py        →  EuroLLM-9B-Instruct via OpenAI-compatible API
    ├── tts.py        →  Piper (lt_LT-aiste-medium)
    ├── recorder.py   →  sounddevice mic capture, 16 kHz mono
    └── asr.py        →  mlx-whisper large-v3
```

## One-time setup

### 1. LLM server

The code talks to any OpenAI-compatible endpoint. Pick one:

**LM Studio (easiest, you already use it)**
- Download an EuroLLM-9B-Instruct GGUF (Q5_K_M is a good balance — ~7GB)
- Load it, enable "Local Server" on port 1234, "OpenAI-compatible" mode
- Default config in `llm.py` already points here

**Ollama**
```bash
brew install ollama
ollama serve &
# Pull a EuroLLM port, or import your own GGUF via `Modelfile`
```
Then: `export LLM_BASE_URL=http://localhost:11434/v1`

**vLLM (for your future dual-3090 rig)**
```bash
vllm serve utter-project/EuroLLM-9B-Instruct --port 8000
```
Then: `export LLM_BASE_URL=http://<host>:8000/v1`

Set `LLM_MODEL` to whatever name your server uses.

### 2. Piper TTS

```bash
brew install piper-tts
mkdir -p ~/piper-voices && cd ~/piper-voices
curl -LO https://huggingface.co/rhasspy/piper-voices/resolve/main/lt/lt_LT/aiste/medium/lt_LT-aiste-medium.onnx
curl -LO https://huggingface.co/rhasspy/piper-voices/resolve/main/lt/lt_LT/aiste/medium/lt_LT-aiste-medium.onnx.json
```

Quick test:
```bash
echo "Sveiki, kaip sekasi?" | piper --model ~/piper-voices/lt_LT-aiste-medium.onnx --output_file /tmp/test.wav && afplay /tmp/test.wav
```

### 3. Python deps

```bash
cd lt_practice
uv venv && source .venv/bin/activate
uv pip install -r requirements.txt
```

First `python practice.py` run downloads ~3 GB of Whisper weights from
HuggingFace; subsequent runs use the local cache.

Grant microphone permission to your terminal in System Settings → Privacy
& Security → Microphone the first time it prompts.

## Run

```bash
python practice.py
```

Workflow per exercise:
- Pick a topic (e.g. "ordering coffee", "asking directions in Vilnius",
  "the dative case", "weather and seasons")
- See the target sentence, IPA, stress notes, grammar note, vocab
- Hear it spoken (replay as many times as you want)
- Press Enter, record your attempt (6 s by default)
- See what Whisper transcribed
- Get coaching feedback on the gap

## Extending

A few directions this naturally goes:

**Drill mode** — re-prompt the same sentence until Whisper's transcript
matches the target within some edit-distance threshold (use `rapidfuzz`).

**Conversation mode** — multi-turn dialogue where the LLM responds in
Lithuanian, TTS speaks its reply, you respond verbally, etc. Maintain a
running message history in `practice.py`.

**Voice activity detection** — replace the fixed-duration recorder with
`webrtcvad` or `silero-vad` so you don't have to time yourself.

**Phoneme-level scoring** — instead of comparing Whisper's text output,
run `espeak-ng -q --ipa` on both target and attempt and align IPA
strings. More precise than the text-level comparison currently used.

**LangGraph wrapper** — your `llm-selfhood` setup could host this as
another agent loop: turn each practice round into a graph node with
exercise generation, recording, evaluation, and adaptive difficulty
adjustment based on a running competence estimate.

**Topic from your life** — seed the topic generator with things you're
actually doing ("contractor meeting about roof inspection in Lithuanian"
is more memorable than textbook examples). The LLM handles it fine.

## Knobs (env vars)

| Var               | Default                                      |
|-------------------|----------------------------------------------|
| `LLM_BASE_URL`    | `http://localhost:1234/v1`                   |
| `LLM_MODEL`       | `eurollm-9b-instruct`                        |
| `PIPER_BIN`       | `piper`                                      |
| `PIPER_VOICE_DIR` | `~/piper-voices`                             |
| `PIPER_VOICE`     | `lt_LT-aiste-medium.onnx`                    |
| `WHISPER_MODEL`   | `mlx-community/whisper-large-v3-mlx`         |

## Notes

- 36 GB on M3 Pro comfortably runs EuroLLM-9B Q5 (~7GB) + Whisper
  large-v3 in MLX (~3GB) + Piper (negligible) simultaneously, with
  plenty of headroom for browser, terminal, etc.
- If you want faster turnaround, drop Whisper to `whisper-medium-mlx`
  (~1.5GB, still very good for clean speech) and EuroLLM-9B to Q4.
- If you want better quality, swap EuroLLM-9B for **EuroLLM-22B**
  (~14GB at Q4) — also fits, just slower per token.
