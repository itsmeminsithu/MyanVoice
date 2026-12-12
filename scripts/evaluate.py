#!/usr/bin/env python3
"""Generate the hard-word evaluation set for native-ear checking.

Pronunciation cannot be verified by measurement alone. This script renders
every line in data/hard_words.jsonl (3 takes each); a native Burmese
listener marks each take pass/fail against must_say / must_not_say.
A checkpoint is releasable only when every hard word passes by ear.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from myanvoice.tts import MyanVoice


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="openbmb/VoxCPM2",
                    help="base model or local fine-tuned checkpoint path")
    ap.add_argument("--reference", help="optional reference WAV (consented voice)")
    ap.add_argument("--takes", type=int, default=3)
    ap.add_argument("--out-dir", default="eval_out")
    args = ap.parse_args()

    lines = [json.loads(l) for l in Path("data/hard_words.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    tts = MyanVoice(model_id=args.model)

    checklist = []
    for i, line in enumerate(lines):
        for take in range(args.takes):
            name = f"{i:02d}-take{take}.wav"
            tts.speak(line["text"], str(out / name), reference_wav=args.reference)
            checklist.append({"file": name, **line, "pass": None})
    (out / "checklist.json").write_text(
        json.dumps(checklist, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"{len(checklist)} takes in {out}/ — listen and mark pass/fail in checklist.json")


if __name__ == "__main__":
    main()
