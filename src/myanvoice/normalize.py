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
_UNITS = [(10_000_000, "ကုဋေ"), (1_000_000, "သန်း"), (100_000, "သိန်း"), (10_000, "သောင်း"), (1_000, "ထောင်"), (100, "ရာ"), (10, "ဆယ်")]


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
    if not 0 < n < 100_000_000:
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


# Spelling variants people actually write (chat/social/colloquial) mapped to
# the standard spelling for the VOICE text only; screen keeps their writing.
# People write the same word many ways — the model must read them all right.
SPELLING_VARIANTS: dict[str, str] = {
    "ကျနော်": "ကျွန်တော်",
    "ကျမ": "ကျွန်မ",
    "တခု": "တစ်ခု",
    "တယောက်": "တစ်ယောက်",
    "တနေ့": "တစ်နေ့",
    "တခါ": "တစ်ခါ",
    "ဘလို": "ဘယ်လို",
    "ဘာဖစ်လို့": "ဘာဖြစ်လို့",
    "ဖြစ်လို့": "ဖြစ်လို့",
    "ခုနှစ်": "ခုနှစ်",
    "သင်္ချိုင်း": "သင်္ချိုင်း",
    "ပျော်ရွှင်ပါစေ": "ပျော်ရွှင်ပါစေ",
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


_MONTHS = ["", "ဇန်နဝါရီ", "ဖေဖော်ဝါရီ", "မတ်", "ဧပြီ", "မေ", "ဇွန်",
           "ဇူလိုင်", "ဩဂုတ်", "စက်တင်ဘာ", "အောက်တိုဘာ", "နိုဝင်ဘာ", "ဒီဇင်ဘာ"]
_DIGIT_WORDS = ["သုည", "တစ်", "နှစ်", "သုံး", "လေး", "ငါး", "ခြောက်", "ခုနစ်", "ရှစ်", "ကိုး"]


def _decimal_words(value: str) -> str:
    whole, _, frac = value.partition(".")
    return (number_to_burmese(int(whole)) + "ဒသမ"
            + "".join(_DIGIT_WORDS[int(d)] for d in frac))


def _voice_text(text: str) -> str:
    text = text.translate(_BURMESE_DIGITS)
    for variant, standard in sorted(SPELLING_VARIANTS.items(), key=lambda kv: -len(kv[0])):
        if variant != standard:
            text = text.replace(variant, standard)
    # ISO date: 2026-12-12 -> နှစ်ထောင့်နှစ်ဆယ့်ခြောက် ခုနှစ် ဒီဇင်ဘာ ဆယ့်နှစ် ရက်
    text = re.sub(
        r"\b(\d{4})-(\d{1,2})-(\d{1,2})\b\s*(?:ရက်နေ့|ရက်)?",
        lambda m: (f"{number_to_burmese(int(m.group(1)))} ခုနှစ် "
                   f"{_MONTHS[int(m.group(2))]} {number_to_burmese(int(m.group(3)))} ရက်"),
        text)
    # Time: 7:30 -> ခုနစ်နာရီခွဲ, 7:45 -> ခုနစ်နာရီ လေးဆယ့်ငါးမိနစ်
    def _time(m: re.Match) -> str:
        hour, minute = int(m.group(1)), int(m.group(2))
        if minute == 0:
            return f"{number_to_burmese(hour)}နာရီ"
        if minute == 30:
            return f"{number_to_burmese(hour)}နာရီခွဲ"
        return f"{number_to_burmese(hour)}နာရီ {number_to_burmese(minute)}မိနစ်"
    text = re.sub(r"\b(\d{1,2}):(\d{2})\b", _time, text)
    # Decimal percent, then plain decimal: 3.5% / 38.5 -> ဒသမ form
    text = re.sub(r"(\d+\.\d+)\s*%",
                  lambda m: _decimal_words(m.group(1)) + " ရာခိုင်နှုန်း", text)
    text = re.sub(r"(?<!\d)-\s*(\d+\.\d+)",
                  lambda m: "အနုတ် " + _decimal_words(m.group(1)), text)
    text = re.sub(r"\d+\.\d+", lambda m: _decimal_words(m.group(0)), text)
    # Thousands separators: 1,500 -> 1500 before number conversion.
    text = re.sub(r"(\d),(\d)", r"\1\2", text)
    text = re.sub(r"(\d),(\d)", r"\1\2", text)
    # Currency: $50 -> ဒေါ်လာ ငါးဆယ်
    text = re.sub(r"\$\s*(\d+)", lambda m: "ဒေါ်လာ " + number_to_burmese(int(m.group(1))), text)
    # Fraction: 1/2 -> နှစ်ပုံတစ်ပုံ
    text = re.sub(r"\b(\d+)/(\d+)\b",
                  lambda m: f"{number_to_burmese(int(m.group(2)))}ပုံ{number_to_burmese(int(m.group(1)))}ပုံ", text)
    # Range: 100-200 -> တစ်ရာမှ နှစ်ရာ (dates already handled above)
    text = re.sub(r"\b(\d+)-(\d+)\b",
                  lambda m: f"{number_to_burmese(int(m.group(1)))}မှ {number_to_burmese(int(m.group(2)))}", text)
    # Negative: -5 -> အနုတ် ငါး
    text = re.sub(r"(?<!\d)-\s*(\d+)", lambda m: "အနုတ် " + number_to_burmese(int(m.group(1))), text)
    # English ordinals: 1st/2nd/3rd/4th
    _ord = {"1": "ပထမ", "2": "ဒုတိယ", "3": "တတိယ", "4": "စတုတ္ထ"}
    text = re.sub(r"\b(\d+)(?:st|nd|rd|th)\b",
                  lambda m: _ord.get(m.group(1), number_to_burmese(int(m.group(1)))), text)
    # Units
    for unit, word in [("kg", "ကီလိုဂရမ်"), ("km", "ကီလိုမီတာ"), ("cm", "စင်တီမီတာ"),
                       ("mm", "မီလီမီတာ"), ("ml", "မီလီလီတာ")]:
        text = re.sub(rf"\b{unit}\b", word, text)
    # Leading-zero and long digit strings (phone numbers): digit by digit.
    text = re.sub(r"\b0\d+\b",
                  lambda m: " ".join(_DIGIT_WORDS[int(d)] for d in m.group(0)), text)
    text = re.sub(r"\d{9,}",
                  lambda m: " ".join(_DIGIT_WORDS[int(d)] for d in m.group(0)), text)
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
