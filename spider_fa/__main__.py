import argparse
import json
from pathlib import Path
import wave

from . import MODEL, score, transcribe


def main():
    parser = argparse.ArgumentParser(description="Offline Persian speech to JSON")
    parser.add_argument("wav", type=Path)
    parser.add_argument("--model", type=Path, default=Path("models") / MODEL)
    parser.add_argument("--reference", type=Path, help="UTF-8 human transcript for WER")
    parser.add_argument("-o", "--output", type=Path, help="Create a new JSON file")
    args = parser.parse_args()
    try:
        result = transcribe(args.wav, args.model)
        if args.reference:
            result["evaluation"] = score(args.reference.read_text(encoding="utf-8-sig"),
                                         result["raw_transcript"])
        text = json.dumps(result, ensure_ascii=False, indent=2)
        if args.output:
            with args.output.open("x", encoding="utf-8") as file:
                print(text, file=file)
        else:
            print(text)
    except (OSError, EOFError, ValueError, wave.Error) as exc:
        parser.error(str(exc) or "Invalid audio")


if __name__ == "__main__":
    main()
