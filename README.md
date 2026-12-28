# Spider FA

**Offline Persian speech to structured JSON** · تبدیل گفتار فارسی به JSON، بدون نیاز به اینترنت پس از نصب

Spider FA takes a local WAV file and returns Persian text, a normalized copy and timed segments. Use the Python CLI for batch workflows or pick a file in the Android demo. [Vosk](https://github.com/alphacep/vosk-api) performs speech recognition. Spider handles the audio input, Persian normalization, JSON output and optional word error scoring.

[Example output](examples/transcript.json) · [JSON schema](schema.json) · [راهنمای فارسی](#راهنمای-فارسی)

## Quick start

Tested with Python 3.12 on Linux. From a fresh checkout, install the dependencies and fetch the model once.

```bash
git clone https://github.com/ehsan-nadri/spider-fa.git
cd spider-fa
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[test]'
python tools/download_model.py
```

The installer verifies the SHA-256 digest of the [Persian model](https://alphacephei.com/vosk/models) before extraction. You can also pass a local copy of the original ZIP as its first argument. The default model path is relative to the repository root. For use elsewhere, pass `--model /path/to/vosk-model-small-fa-0.42`.

Use an audio file you have permission to process. Convert it to mono 16 kHz, 16-bit PCM if needed.

```bash
ffmpeg -i input.m4a -ac 1 -ar 16000 -c:a pcm_s16le speech.wav
spider-fa speech.wav -o transcript.json
```

Omit `-o` to print JSON. The CLI refuses to overwrite an existing output. Keep private recordings and transcripts outside the checkout.

## What the JSON means

Illustrative example, written by hand.

```json
{
  "schema": "net/1",
  "language": "fa",
  "source": "wav",
  "engine": "vosk",
  "model": "vosk-model-small-fa-0.42",
  "duration_ms": 2400,
  "raw_transcript": "سلام\nامروز هوا خوب است",
  "normalized_text": "سلام امروز هوا خوب است",
  "segments": [
    {"from_ms": 0, "to_ms": 800, "speaker": null, "text": "سلام"},
    {"from_ms": 800, "to_ms": 2400, "speaker": null, "text": "امروز هوا خوب است"}
  ]
}
```

- Segment boundaries measure input windows in milliseconds. They can include silence and do not provide word alignment. Speakers remain unknown.
- The raw transcript joins finalized phrases with newlines. Normalization folds Arabic ی and ک variants, strips common vowel marks and elongation, and collapses whitespace. It keeps half-spaces and repetitions.
- Recognition can miss words or invent them. Treat all transcript content as untrusted text. Review it before using it downstream.

## Evaluate a clip

Write the actual words in a UTF-8 reference file. Use the same audio for each comparison.

```bash
spider-fa speech.wav --reference reference.txt -o scored.json
python -m unittest discover -s tests -v
```

The CLI reports word edits divided by reference word count after applying the same normalization to both strings. Punctuation is significant. One edit in four words gives a WER of 0.25. Extra words can push WER above 1. For a corpus, sum edits and divide by the total number of reference words. Keep development clips separate from test clips.

Tests cover repeated words, final recognition results, Persian normalization, WAV validation, WER and the schema. Installing the model also enables an offline Vosk silence test. These are functional checks. No real-world accuracy benchmark is claimed.

## Android demo

Install the model as above. Open [android](android) in Android Studio or use JDK 17, Gradle 8.7 and Android SDK 34.

```bash
cd android
gradle :app:assembleDebug
```

The build bundles the local model in the APK. Choose a WAV with the system picker, then use **Save JSON**. The app requests no permissions. Use local document providers to keep files on your device. Keep the screen open during transcription. Changing orientation can interrupt a job. Word error scoring is available in the Python CLI.

## راهنمای فارسی

پس از نصب وابستگی‌ها و دریافت مدل، تبدیل گفتار روی دستگاه انجام می‌شود. فایل صوتی باید WAV تک‌کاناله، ۱۶ بیت و ۱۶ کیلوهرتز باشد. خروجی شامل متن اصلی، متن نرمال‌شده و بازه‌های زمانی است. برای سنجش خطا، متن صحیح را در یک فایل UTF-8 ذخیره کنید و از گزینهٔ `--reference` استفاده کنید. فقط فایل‌هایی را پردازش کنید که برای استفاده از آن‌ها اجازه دارید.

## License and credits

Original Spider FA code is available under [Apache 2.0](LICENSE). See [third-party credits](THIRD_PARTY.md) before distributing builds. This repository contains no pretrained weights or recordings.
