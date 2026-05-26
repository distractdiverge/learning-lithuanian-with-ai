"""Piper TTS wrapper for Lithuanian.

Piper is a fast neural TTS that runs comfortably on Apple Silicon.
Recommended voice: lt_LT-aiste-medium (good female Lithuanian voice).

Install:
    brew install piper-tts
    # then download voice files (see README)

Configure via env vars:
    PIPER_BIN        default 'piper'
    PIPER_VOICE_DIR  default ~/piper-voices
    PIPER_VOICE      default lt_LT-aiste-medium.onnx
"""
import os
import subprocess
import tempfile
from pathlib import Path

PIPER_BIN = os.getenv("PIPER_BIN", "piper")
PIPER_VOICE = os.getenv("PIPER_VOICE", "lt_LT-aiste-medium.onnx")
PIPER_VOICE_DIR = Path(os.getenv("PIPER_VOICE_DIR", "~/piper-voices")).expanduser()


def speak(text: str, play: bool = True) -> Path:
    """Synthesize speech to a temp WAV file and optionally play it."""
    fd, wav_path = tempfile.mkstemp(suffix=".wav")
    os.close(fd)
    wav = Path(wav_path)
    voice_path = PIPER_VOICE_DIR / PIPER_VOICE

    if not voice_path.exists():
        raise FileNotFoundError(
            f"Voice not found: {voice_path}\n"
            f"See README for download instructions."
        )

    subprocess.run(
        [PIPER_BIN, "--model", str(voice_path), "--output_file", str(wav)],
        input=text.encode("utf-8"),
        check=True,
        capture_output=True,
    )
    if play:
        # afplay ships with macOS; on Linux swap for 'aplay' or 'paplay'
        subprocess.run(["afplay", str(wav)], check=True)
    return wav
