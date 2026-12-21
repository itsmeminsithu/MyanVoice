"""Tests for scripts/prepare_openslr80.py (synthetic clips only)."""
import importlib.util
import math
import struct
import sys
import tempfile
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location(
    "prepare_openslr80", ROOT / "scripts" / "prepare_openslr80.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


def make_wav(path: Path, seconds: float, amp: float = 0.3, rate: int = 48000):
    frames = b"".join(
        struct.pack("<h", int(amp * 32767 * math.sin(2 * math.pi * 220 * i / rate)))
        for i in range(int(seconds * rate)))
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(frames)


def build_corpus(root: Path):
    lines = []
    for sp in ("0366", "9762", "5362"):
        for i in range(6):
            name = f"bur_{sp}_{1000 + i}.wav"
            make_wav(root / name, 2.0)
            lines.append(f"{name}\tသင်္ကြန် ပွဲတော် {i + 1} ရက် ကျင်းပတယ်။")
    # clipped + too short + missing file must be filtered out
    make_wav(root / "bur_0366_9999.wav", 2.0, amp=1.0)
    lines.append("bur_0366_9999.wav\tအသံ ပြင်းလွန်းတယ်။")
    make_wav(root / "bur_0366_8888.wav", 0.2)
    lines.append("bur_0366_8888.wav\tတိုတယ်။")
    lines.append("bur_0366_7777.wav\tဖိုင် မရှိဘူး။")
    (root / "line_index.tsv").write_text("\n".join(lines), encoding="utf-8")


def test_speaker_of():
    assert mod.speaker_of("bur_0366_0045318711.wav") == "0366"
    assert mod.speaker_of("other.wav") == "unknown"


def test_load_filter_normalize():
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        build_corpus(root)
        rows, skipped = mod.load_rows(root, 1.0, 20.0)
        assert len(rows) == 18, (len(rows), skipped)
        assert skipped["clipping"] == 1 and skipped["duration"] == 1
        assert skipped["missing"] == 1
        assert all(not mod.DIGIT_RE.search(r["text"]) for r in rows)
        assert all(r["screen_text"] for r in rows)
        assert {r["speaker"] for r in rows} == {"0366", "9762", "5362"}


def test_split_speaker_disjoint_deterministic():
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        build_corpus(root)
        rows, _ = mod.load_rows(root, 1.0, 20.0)
        train1, val1 = mod.split_rows(rows, 0.05, 42)
        train2, val2 = mod.split_rows(rows, 0.05, 42)
        assert [r["audio"] for r in train1] == [r["audio"] for r in train2]
        assert [r["audio"] for r in val1] == [r["audio"] for r in val2]
        assert not ({r["speaker"] for r in train1}
                    & {r["speaker"] for r in val1})
        assert val1 and train1
        mod.add_refs(train1, 1.0, 42)
        assert all(r.get("ref_audio") for r in train1)


if __name__ == "__main__":
    fns = [v for k, v in sorted(globals().items())
           if k.startswith("test_") and callable(v)]
    for fn in fns:
        fn()
        print("PASS", fn.__name__)
    print(f"{len(fns)} test groups pass")
    sys.exit(0)
