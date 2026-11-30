"""AI feature: turns study notes into multiple-choice practice questions.

Uses the Google Gemini API (free tier) through its REST endpoint, so no extra
Python packages are needed. If no API key is set, a clearly-labeled offline
"demo mode" is used so the rest of the app can still be tried.
"""
import json
import os
import random
import re
import urllib.error
import urllib.request

GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"

PROMPT = """You are a helpful study assistant. Read the student's notes below and write
exactly {n} multiple-choice practice questions that test understanding of the notes.

Rules:
- Each question has exactly 4 answer choices, with exactly one correct answer.
- Base every question only on the notes.
- Give a 1-2 sentence explanation of why the correct answer is right.
- Respond with ONLY a JSON array, no other text, in this format:
[{{"question": "...", "choices": ["A", "B", "C", "D"], "answer": 0, "explanation": "..."}}]
where "answer" is the index (0-3) of the correct choice.

NOTES:
\"\"\"
{notes}
\"\"\"
"""


class AIError(Exception):
    pass


def generate_questions(notes, n=5):
    """Return (questions, source_label)."""
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key or api_key == "your-api-key-here":
        return _demo_questions(notes, n), "demo mode (no API key)"
    model = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")
    text = _call_gemini(api_key, model, PROMPT.format(n=n, notes=notes))
    return _parse_questions(text, n), model


def _call_gemini(api_key, model, prompt):
    body = json.dumps(
        {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": 0.7, "responseMimeType": "application/json"},
        }
    ).encode()
    req = urllib.request.Request(
        GEMINI_URL.format(model=model),
        data=body,
        headers={"Content-Type": "application/json", "x-goog-api-key": api_key},
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = json.loads(resp.read())
    except urllib.error.HTTPError as e:
        detail = e.read().decode(errors="ignore")[:300]
        raise AIError(f"Gemini API error {e.code}: {detail}") from e
    except urllib.error.URLError as e:
        raise AIError(f"Could not reach Gemini API: {e.reason}") from e
    try:
        return data["candidates"][0]["content"]["parts"][0]["text"]
    except (KeyError, IndexError) as e:
        raise AIError("Gemini returned an empty response. Try again or shorten the notes.") from e


def _parse_questions(text, n):
    """Pull the JSON array out of the model's reply and validate every question."""
    text = text.strip()
    text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text)  # strip markdown fences if present
    start, end = text.find("["), text.rfind("]")
    if start == -1 or end == -1:
        raise AIError("The AI response was not in the expected format. Please try again.")
    try:
        raw = json.loads(text[start : end + 1])
    except json.JSONDecodeError as e:
        raise AIError("The AI response could not be read as JSON. Please try again.") from e

    questions = []
    for q in raw:
        try:
            choices = [str(c) for c in q["choices"]]
            answer = int(q["answer"])
            if len(choices) != 4 or not 0 <= answer < 4:
                continue
            questions.append(
                {
                    "question": str(q["question"]).strip(),
                    "choices": choices,
                    "answer": answer,
                    "explanation": str(q.get("explanation", "")).strip(),
                }
            )
        except (KeyError, TypeError, ValueError):
            continue  # skip malformed questions instead of crashing
    if not questions:
        raise AIError("The AI did not return any valid questions. Please try again.")
    return questions[:n]


def _demo_questions(notes, n):
    """Offline fallback (NOT real AI): fill-in-the-blank questions from note sentences.
    Only here so the app can be tried before an API key is set up."""
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", notes) if len(s.split()) >= 6]
    words = sorted({w for w in re.findall(r"[A-Za-z]{5,}", notes)}, key=str.lower)
    questions = []
    for s in sentences[:n]:
        candidates = [w for w in re.findall(r"[A-Za-z]{5,}", s)]
        if not candidates:
            continue
        target = max(candidates, key=len)
        distractors = random.sample([w for w in words if w.lower() != target.lower()] or ["none"], k=min(3, max(1, len(words) - 1)))
        while len(distractors) < 3:
            distractors.append("(none of these)")
        choices = distractors[:3] + [target]
        random.shuffle(choices)
        questions.append(
            {
                "question": "Fill in the blank: " + s.replace(target, "_____", 1),
                "choices": choices,
                "answer": choices.index(target),
                "explanation": f'The original sentence in your notes uses "{target}". (Demo mode — add an API key for real AI questions.)',
            }
        )
    if not questions:
        raise AIError("Demo mode needs a few full sentences of notes. (Add an API key for real AI.)")
    return questions
