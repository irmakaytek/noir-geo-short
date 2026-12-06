import av
_orig_av_open = av.open
def _patched_av_open(*args, **kwargs):
    kwargs.pop("metadata_errors", None)
    return _orig_av_open(*args, **kwargs)
av.open = _patched_av_open
#!/usr/bin/env python3
"""
Generate millisecond-accurate words.json (for Claude's speech-recognition & caption-writer skills)
using faster-whisper on your local machine.

Setup (once):
    pip install faster-whisper

Usage:
    python make_timestamps.py voice.mp3
    python make_timestamps.py voice.mp3 --script script.txt
    python make_timestamps.py voice.mp3 --model small --lang en
"""

import argparse
import json
from pathlib import Path
from faster_whisper import WhisperModel


def main():
    parser = argparse.ArgumentParser(description="Generate words.json for Claude video skills.")
    parser.add_argument("audio", help="Path to voiceover file (mp3, wav, m4a, etc.)")
    parser.add_argument("--script", "-s", help="Optional script.txt to guide spelling of names/dates")
    parser.add_argument("--model", "-m", default="base", help="Whisper model: tiny, base, small, medium (default: base)")
    parser.add_argument("--lang", "-l", default="en", help="Language code, e.g. en, tr (default: en)")
    parser.add_argument("--fps", type=int, default=30, help="Target video FPS (default: 30)")
    parser.add_argument("--out", "-o", default="words.json", help="Output JSON path (default: words.json)")
    args = parser.parse_args()

    initial_prompt = None
    if args.script:
        initial_prompt = Path(args.script).read_text(encoding="utf-8").strip()

    print(f"Loading faster-whisper ({args.model})...")
    model = WhisperModel(args.model, device="cpu", compute_type="int8")

    print(f"Transcribing {args.audio}...")
    segments, info = model.transcribe(
        args.audio,
        language=args.lang,
        word_timestamps=True,
        vad_filter=True,
        vad_parameters={"min_silence_duration_ms": 250},
        initial_prompt=initial_prompt,
    )

    words = []
    prev_end = 0.0
    for seg in segments:
        if not seg.words:
            continue
        for w in seg.words:
            text = w.word.strip()
            if not text:
                continue
            start = max(float(w.start), prev_end)
            end = max(float(w.end), start + 0.05)
            words.append({
                "word": text,
                "start": round(start, 3),
                "end": round(end, 3),
                "start_f": round(start * args.fps),
                "end_f": round(end * args.fps),
                "prob": round(float(w.probability), 3),
            })
            prev_end = end

    out_path = Path(args.out)
    out_path.write_text(json.dumps(words, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Done! {len(words)} words saved to {out_path} (audio duration: {info.duration:.2f}s)")


if __name__ == "__main__":
    main()