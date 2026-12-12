"""MyanVoice command line: `myanvoice normalize` and `myanvoice speak`."""

from __future__ import annotations

import argparse
import json

from .normalize import normalize
from .voices import DEFAULT_VOICE, VOICES


def main() -> None:
    parser = argparse.ArgumentParser(prog="myanvoice", description="Burmese-only narration TTS")
    sub = parser.add_subparsers(dest="command", required=True)

    p_norm = sub.add_parser("normalize", help="Show screen/voice text for a Burmese line")
    p_norm.add_argument("text")

    p_speak = sub.add_parser("speak", help="Synthesize Burmese narration to WAV (GPU)")
    p_speak.add_argument("text")
    p_speak.add_argument("-o", "--output", default="out.wav")
    p_speak.add_argument("--reference", help="Reference WAV of a voice you have rights to clone")
    p_speak.add_argument("--model", default="openbmb/VoxCPM2")
    p_speak.add_argument("--voice", choices=sorted(VOICES), default=DEFAULT_VOICE,
                         help="narrator_male, narrator_female, elderly_male, elderly_female, child_story, young_male, young_female")

    p_export = sub.add_parser("export", help="Text -> narration WAV/MP3/SRT for video projects")
    p_export.add_argument("text", nargs="?", default="")
    p_export.add_argument("--file", help="UTF-8 text file with the Burmese script")
    p_export.add_argument("--voice", choices=sorted(VOICES), default=DEFAULT_VOICE)
    p_export.add_argument("-o", "--out-dir", default="exports")
    p_export.add_argument("--basename", default="narration")
    p_export.add_argument("--engine", choices=["space", "local"], default="space",
                          help="space = VoxCPM2 HF demo, no GPU; local = your GPU")
    p_export.add_argument("--reference", help="Reference WAV of a voice you have rights to clone")
    p_export.add_argument("--takes", type=int, default=1)

    args = parser.parse_args()
    if args.command == "normalize":
        result = normalize(args.text)
        print(json.dumps({"screen": result.screen, "voice": result.voice}, ensure_ascii=False, indent=2))
    elif args.command == "export":
        from pathlib import Path

        from .export import export_narration

        text = Path(args.file).read_text(encoding="utf-8") if args.file else args.text
        result = export_narration(
            text, out_dir=args.out_dir, voice=args.voice, basename=args.basename,
            engine=args.engine, reference=args.reference, takes=args.takes)
        print(json.dumps({k: v for k, v in result.items() if k != "segments"},
                         ensure_ascii=False, indent=2))
    elif args.command == "speak":
        from .tts import MyanVoice

        tts = MyanVoice(model_id=args.model, voice=args.voice)
        print(tts.speak(args.text, args.output, reference_wav=args.reference))


if __name__ == "__main__":
    main()
