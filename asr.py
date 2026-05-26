"""Whisper ASR for transcribing the learner's spoken attempt.

Uses mlx-whisper for native Apple Silicon performance. First call
downloads ~3GB model weights from HF (cached after).

Install:
    pip install mlx-whisper

Configure via env var:
    WHISPER_MODEL    default mlx-community/whisper-large-v3-mlx
                     (try whisper-medium-mlx if you want faster + smaller)
"""
import os

import mlx_whisper

MODEL_REPO = os.getenv("WHISPER_MODEL", "mlx-community/whisper-large-v3-mlx")


def transcribe(audio_path: str, language: str = "lt") -> str:
    """Transcribe Lithuanian audio. Returns the predicted text."""
    result = mlx_whisper.transcribe(
        audio_path,
        path_or_hf_repo=MODEL_REPO,
        language=language,
        # condition_on_previous_text=False can help on short utterances,
        # but defaults are usually fine for single sentences.
    )
    return result["text"].strip()
