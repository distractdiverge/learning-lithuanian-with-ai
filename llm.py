"""LLM client for Lithuanian practice exercises and feedback.

Talks to any OpenAI-compatible endpoint — LM Studio, Ollama, vLLM,
llama.cpp server, etc. Defaults to LM Studio on :1234.

Configure via env vars:
    LLM_BASE_URL   default http://localhost:1234/v1
    LLM_MODEL      default eurollm-9b-instruct
"""
import json
import os
import re

from openai import OpenAI

LLM_BASE_URL = os.getenv("LLM_BASE_URL", "http://localhost:1234/v1")
LLM_MODEL = os.getenv("LLM_MODEL", "eurollm-9b-instruct")

client = OpenAI(base_url=LLM_BASE_URL, api_key="not-needed")


def _extract_json(text: str) -> dict:
    """Robust-ish JSON extraction from possibly-noisy LLM output."""
    text = text.strip()
    # strip markdown fences if present
    fenced = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.DOTALL)
    if fenced:
        return json.loads(fenced.group(1))
    # otherwise grab the outermost braces
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end == -1:
        raise ValueError(f"No JSON object found in response:\n{text}")
    return json.loads(text[start : end + 1])


def generate_exercise(level: str = "beginner", topic: str = "everyday greetings") -> dict:
    """Ask the LLM for one Lithuanian sentence to practice."""
    system = (
        "You are a Lithuanian language tutor. Generate exactly one short, "
        "natural Lithuanian sentence appropriate for the learner. Respond "
        "ONLY with valid JSON — no markdown fences, no commentary."
    )
    user = f"""Generate a {level}-level Lithuanian practice sentence about: {topic}

Required JSON schema:
{{
  "lithuanian": "the target sentence",
  "english": "English translation",
  "ipa": "IPA transcription",
  "stress_notes": "which syllables carry stress; pitch accent if relevant",
  "grammar_notes": "1-2 sentences on the main grammatical feature",
  "vocabulary": [
    {{"lt": "word", "en": "meaning", "form": "e.g. nominative singular | dative | 1sg present"}}
  ]
}}"""

    resp = client.chat.completions.create(
        model=LLM_MODEL,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        temperature=0.7,
    )
    return _extract_json(resp.choices[0].message.content)


def get_feedback(target: dict, user_transcription: str) -> str:
    """Compare ASR transcription of the learner's attempt to the target."""
    system = (
        "You are a Lithuanian pronunciation coach. The learner attempted to "
        "say a target sentence. The ASR transcription of what they said may "
        "contain errors that reflect actual mispronunciation — substitutions, "
        "missing palatalization, wrong stress, schwa-ing of unstressed vowels. "
        "Compare target vs heard and give specific, kind feedback on the most "
        "likely pronunciation issues. Be concise: 3–5 short lines."
    )
    user = f"""Target Lithuanian: {target['lithuanian']}
Target IPA: {target.get('ipa', '')}
Stress notes: {target.get('stress_notes', '')}

Whisper transcribed the learner's attempt as: {user_transcription}

Give feedback."""

    resp = client.chat.completions.create(
        model=LLM_MODEL,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        temperature=0.4,
    )
    return resp.choices[0].message.content.strip()
