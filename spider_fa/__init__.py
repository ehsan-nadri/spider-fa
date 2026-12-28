"""Offline Persian WAV transcription and evaluation."""
import json
from pathlib import Path
import re
import wave

MODEL = "vosk-model-small-fa-0.42"


def normalize(text):
    """Fold common Arabic letter variants and whitespace without changing ZWNJ."""
    text = text.translate(str.maketrans("يك", "یک", "ـ"))
    return " ".join(re.sub(r"[\u064b-\u065f\u0670]", "", text).split())


def score(reference, hypothesis):
    """Word error rate using whitespace tokens after Persian normalization."""
    ref, hyp = normalize(reference).split(), normalize(hypothesis).split()
    if not ref:
        raise ValueError("Reference must contain words")
    row = list(range(len(hyp) + 1))
    for i, word in enumerate(ref, 1):
        diagonal, row[0] = row[0], i
        for j, candidate in enumerate(hyp, 1):
            old = row[j]
            row[j] = min(old + 1, row[j - 1] + 1, diagonal + (word != candidate))
            diagonal = old
    return {"word_edits": row[-1], "reference_words": len(ref), "wer": row[-1] / len(ref)}


def decode(audio, recognizer):
    """Consume an open WAV and a Vosk-compatible streaming recognizer."""
    if (audio.getnchannels(), audio.getsampwidth(), audio.getframerate(),
            audio.getcomptype()) != (1, 2, 16000, "NONE"):
        raise ValueError("Expected 16 kHz mono 16-bit PCM WAV")
    segments = []
    start = samples = 0

    def append(payload):
        nonlocal start
        end = samples // 16
        text = json.loads(payload)["text"]
        if not isinstance(text, str):
            raise ValueError("Invalid recognizer text")
        if text.strip():
            segments.append({"from_ms": start, "to_ms": end,
                             "speaker": None, "text": text.strip()})
        start = end

    while block := audio.readframes(1600):
        if len(block) % 2:
            raise ValueError("Incomplete PCM sample")
        samples += len(block) // 2
        if recognizer.AcceptWaveform(block):
            append(recognizer.Result())
    if not samples or samples != audio.getnframes():
        raise ValueError("Empty or truncated WAV")
    append(recognizer.FinalResult())
    raw = "\n".join(s["text"] for s in segments)
    return {"schema": "net/1", "language": "fa", "source": "wav",
            "engine": "vosk", "model": MODEL, "duration_ms": samples // 16,
            "raw_transcript": raw, "normalized_text": normalize(raw),
            "segments": segments}


def transcribe(path, model_dir=Path("models") / MODEL):
    from vosk import KaldiRecognizer, Model, SetLogLevel

    model_dir = Path(model_dir)
    if model_dir.name != MODEL or not (model_dir / "am/final.mdl").is_file():
        raise ValueError(f"Missing {MODEL}. Run python tools/download_model.py")
    SetLogLevel(-1)
    with wave.open(str(path), "rb") as audio:
        return decode(audio, KaldiRecognizer(Model(str(model_dir)), 16000))
