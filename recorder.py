"""Simple fixed-duration mic capture at Whisper-native 16kHz mono."""
import tempfile
from pathlib import Path

import sounddevice as sd
import soundfile as sf

SAMPLE_RATE = 16000  # Whisper's native sample rate


def record(duration_sec: float = 6.0) -> Path:
    """Record from the default mic, write to a WAV file, return its path."""
    print(f"  🎙  Recording for {duration_sec:.1f}s — speak now...")
    audio = sd.rec(
        int(duration_sec * SAMPLE_RATE),
        samplerate=SAMPLE_RATE,
        channels=1,
        dtype="float32",
    )
    sd.wait()
    fd, wav_path = tempfile.mkstemp(suffix=".wav")
    import os
    os.close(fd)
    out = Path(wav_path)
    sf.write(out, audio, SAMPLE_RATE)
    return out
