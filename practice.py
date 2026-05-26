"""Lithuanian practice loop:
   1. LLM generates a target sentence + grammar notes
   2. TTS speaks it (with optional replay)
   3. Learner records their attempt
   4. ASR transcribes
   5. LLM compares and gives feedback

Run:
    python practice.py
"""
from textwrap import indent

from asr import transcribe
from llm import generate_exercise, get_feedback
from recorder import record
from tts import speak


def banner(title: str) -> None:
    print(f"\n{'─' * 64}\n  {title}\n{'─' * 64}")


def show_exercise(ex: dict) -> None:
    print(f"\n  🇱🇹  {ex['lithuanian']}")
    print(f"  🇬🇧  {ex['english']}")
    print(f"\n  IPA:     {ex.get('ipa', '—')}")
    print(f"  Stress:  {ex.get('stress_notes', '—')}")
    print(f"  Grammar: {ex.get('grammar_notes', '—')}")
    vocab = ex.get("vocabulary", [])
    if vocab:
        print("  Vocab:")
        for w in vocab:
            print(f"    • {w.get('lt','')}  =  {w.get('en','')}  ({w.get('form','')})")


def practice_one(level: str, topic: str) -> None:
    banner(f"New exercise — {level}, topic: {topic}")
    ex = generate_exercise(level=level, topic=topic)
    show_exercise(ex)

    while True:
        print("\n  🔊  Playing target...")
        speak(ex["lithuanian"])

        cmd = input(
            "\n  [Enter] record  |  r = replay target  |  s = skip  |  q = quit  : "
        ).strip().lower()
        if cmd == "r":
            continue
        if cmd == "s":
            return
        if cmd == "q":
            raise KeyboardInterrupt
        break

    wav = record(duration_sec=6.0)
    print("  📝  Transcribing...")
    heard = transcribe(str(wav))
    print(f"  Whisper heard: {heard!r}")

    print("\n  🎓  Feedback:")
    fb = get_feedback(target=ex, user_transcription=heard)
    print(indent(fb, "    "))


def main() -> None:
    print("Lithuanian practice — Ctrl+C to quit anytime.")
    level = input("Level (beginner / intermediate / advanced) [beginner]: ").strip() or "beginner"
    try:
        while True:
            topic = input("\nTopic for next sentence (or 'q' to quit): ").strip()
            if topic.lower() in {"q", "quit", "exit"}:
                break
            try:
                practice_one(level=level, topic=topic)
            except Exception as e:
                print(f"  ⚠  {type(e).__name__}: {e}")
    except KeyboardInterrupt:
        print("\n  Iki pasimatymo! 👋")


if __name__ == "__main__":
    main()
