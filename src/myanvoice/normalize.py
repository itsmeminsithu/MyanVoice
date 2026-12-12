"""Burmese text normalization for narration TTS.

Two outputs are produced for every line:

- ``screen``: normal Burmese spelling for subtitles (digits kept).
- ``voice``:  text sent to the TTS engine. Numbers/years become continuous
  Burmese words and known hard words get pronunciation aids. Aids belong
  in the voice text only, never in subtitles.

Rules marked CONTINUOUS come from native-ear correction during real
documentary production: those words must be spoken as one unit and must
never be split, even if an earlier draft split them.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

# --- Burmese digits -------------------------------------------------------
_BURMESE_DIGITS = str.maketrans("၀၁၂၃၄၅၆၇၈၉", "0123456789")

_ONES = ["", "တစ်", "နှစ်", "သုံး", "လေး", "ငါး", "ခြောက်", "ခုနစ်", "ရှစ်", "ကိုး"]
_UNITS = [(100_000, "သိန်း"), (10_000, "သောင်း"), (1_000, "ထောင်"), (100, "ရာ"), (10, "ဆယ်")]


def number_to_burmese(n: int) -> str:
    """Convert an integer (0-999,999) to continuous Burmese words.

    >>> number_to_burmese(25)
    'နှစ်ဆယ့်ငါး'
    >>> number_to_burmese(1086)
    'တစ်ထောင့်ရှစ်ဆယ့်ခြောက်'
    >>> number_to_burmese(1985)
    'တစ်ထောင့်ကိုးရာရှစ်ဆယ့်ငါး'
    """
    if n == 0:
        return "သုည"
    if not 0 < n < 1_000_000:
        raise ValueError(f"number out of supported range: {n}")

    parts: list[tuple[int, str, int]] = []  # (digit, unit, place value)
    remainder = n
    for value, unit in _UNITS:
        digit, remainder = divmod(remainder, value)
        if digit:
            parts.append((digit, unit, value))
    ones = remainder

    out: list[str] = []
    for i, (digit, unit, value) in enumerate(parts):
        rest = n % value
        word = "" if (unit == "ဆယ်" and digit == 1) else _ONES[digit]
        if unit == "ထောင်" and rest:
            unit = "ထောင့်"
        elif unit == "ရာ" and 0 < rest < 10:
            unit = "ရာ့"
        elif unit == "ဆယ်" and ones:
            unit = "ဆယ့်"
        out.append(word + unit)
    if ones:
        out.append(_ONES[ones])
    return "".join(out)


# --- Pronunciation lexicon ------------------------------------------------
# Words that must stay one continuous unit. If input arrives split (from an
# older draft or another tool), it is joined back before synthesis.
CONTINUOUS: dict[str, str] = {
    "ပထမ၊ ဆုံး": "ပထမဆုံး",
    "ပထမ ဆုံး": "ပထမဆုံး",
    "ဆံ တော်": "ဆံတော်",
    "ဆံ၊ တော်": "ဆံတော်",
    "ဦးပိန်း တံတား": "ဦးပိန်တံတား",
    "ခုနစ် ပေ": "ခုနစ်ပေ",
    "ရေစို ရွှဲ": "ရေစိုရွှဲ",
}

# Voice-only pronunciation aids proven by native-ear picks.
# Screen/subtitle text always keeps the normal spelling (the key).
VOICE_AIDS: dict[str, str] = {
    "ဒါကြောင့်": "ဒါ ကြောင့်",
    "နိုဘယ်ဆု": "နိုဘယ်၊ ဆု",
    "အေးပါ": "အေး ပါ",
    "ဇာစ်မြစ်": "ဇစ် မြစ်",
    "ပိတောက်ပန်း": "ပိတောက်၊ ပန်း",
    "အနော်ရထာမင်း": "အနော်ရထာ၊ မင်း",
    "OpenAI": "Open… AI",
}


@dataclass(frozen=True)
class Normalized:
    screen: str
    voice: str


def _screen_text(text: str) -> str:
    text = re.sub(r"\s+", " ", text).strip()
    # Year and ခုနှစ် are separate phrases on screen: "1985 ခုနှစ်".
    text = re.sub(r"(\d|[၀-၉])\s*ခုနှစ်", r"\1 ခုနှစ်", text)
    return text


def _voice_text(text: str) -> str:
    text = text.translate(_BURMESE_DIGITS)
    for split, joined in CONTINUOUS.items():
        text = text.replace(split, joined)
    # Percentages first, then plain numbers/years as continuous words.
    text = re.sub(
        r"(\d+)\s*%",
        lambda m: number_to_burmese(int(m.group(1))) + " ရာခိုင်နှုန်း",
        text,
    )
    # "1985ခုနှစ်" -> "တစ်ထောင့်ကိုးရာရှစ်ဆယ့်ငါး ခုနှစ်" (separate phrase)
    text = re.sub(
        r"\d+(?=[\u1000-\u109f])",
        lambda m: number_to_burmese(int(m.group(0))) + " ",
        text,
    )
    text = re.sub(r"\d+", lambda m: number_to_burmese(int(m.group(0))), text)
    for word, aid in sorted(VOICE_AIDS.items(), key=lambda kv: -len(kv[0])):
        text = text.replace(word, aid)
    return re.sub(r"\s+", " ", text).strip()


def normalize(text: str) -> Normalized:
    """Return screen (subtitle) and voice (TTS) versions of one line."""
    return Normalized(screen=_screen_text(text), voice=_voice_text(text))


def split_sentences(text: str) -> list[str]:
    """Split narration into one-sentence synthesis units.

    Burmese narration is generated sentence by sentence; long paragraphs
    make the model rush and drop syllables. Sentences longer than ~100
    characters should be split further at a natural pause by the writer.
    """
    parts = re.split(r"(?<=[။!?])\s+", text.strip())
    return [p.strip() for p in parts if p.strip()]
