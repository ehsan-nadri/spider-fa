import io
import json
from pathlib import Path
import tempfile
import unittest
import wave

from jsonschema import Draft202012Validator
from spider_fa import MODEL, decode, normalize, score, transcribe

schema = json.loads(Path("schema.json").read_text(encoding="utf-8"))
validator = Draft202012Validator(schema)


class Fake:
    def AcceptWaveform(self, block):
        return True

    def Result(self):
        return '{"text": "سلام"}'

    def FinalResult(self):
        return '{"text": "كي"}'


def wav(rate=16000, frames=3200):
    stream = io.BytesIO()
    with wave.open(stream, "wb") as w:
        w.setparams((1, 2, rate, 0, "NONE", "NONE"))
        w.writeframes(bytes(frames * 2))
    stream.seek(0)
    return stream


class TestSpider(unittest.TestCase):
    def test_schema(self):
        Draft202012Validator.check_schema(schema)
        validator.validate(json.loads(Path("examples/transcript.json").read_text(encoding="utf-8")))

    def test_final_and_repeats(self):
        with wave.open(wav(), "rb") as audio:
            result = decode(audio, Fake())
        validator.validate(result)
        self.assertEqual(result["raw_transcript"], "سلام\nسلام\nكي")
        self.assertEqual(result["normalized_text"], "سلام سلام کی")
        self.assertEqual(result["duration_ms"], 200)
        self.assertEqual(result["segments"][1]["from_ms"], 100)

    def test_invalid_audio(self):
        for stream in (wav(8000), wav(frames=0), io.BytesIO(wav().getvalue()[:-2])):
            with wave.open(stream, "rb") as audio, self.assertRaises(ValueError):
                decode(audio, Fake())

    def test_persian(self):
        self.assertEqual(normalize("  مِي‌روم  كـجا "), "می‌روم کجا")

    def test_wer(self):
        self.assertEqual(score("سلام خوبی", "سلام خوبي")["wer"], 0)
        self.assertEqual(score("سلام خوبی", "سلام")["wer"], 0.5)
        self.assertEqual(score("سلام", "سلام سلام سلام")["wer"], 2)
        with self.assertRaises(ValueError):
            score(" ", "سلام")

    @unittest.skipUnless((Path("models") / MODEL).is_dir(), "Model not installed")
    def test_vosk_silence(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "silence.wav"
            path.write_bytes(wav(frames=16000).getvalue())
            result = transcribe(path)
        validator.validate(result)
        self.assertEqual(result["segments"], [])
