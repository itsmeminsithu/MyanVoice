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
    """Convert an integer (0-99,999,999) to continuous Burmese words.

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
    "မသိဖူး": "မသိဘူး",
    "မစားဖူး": "မစားဘူး",
    "မသွားဖူး": "မသွားဘူး",
    "ခမျာ": "ခင်ဗျာ",
    "ခင်ဗျား": "ခင်ဗျာ",
    "စားပီးပီ": "စားပြီးပြီ",
    "ပြီးပီ": "ပြီးပြီ",
    "ဟုတ်ပီ": "ဟုတ်ပြီ",
    "သိပီ": "သိပြီ",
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


def _date_words(year: int, month: int, day: int) -> str | None:
    if not (1 <= month <= 12 and 1 <= day <= 31):
        return None  # not a real date; leave for generic number reading
    return (f"{number_to_burmese(year)} ခုနှစ် "
            f"{_MONTHS[month]} {number_to_burmese(day)} ရက်")


def _voice_text(text: str) -> str:
    text = text.translate(_BURMESE_DIGITS)
    # Legacy visual-order writing (old blogs/Zawgyi-era): medial typed
    # before its consonant, e.g. ြမန်မာ for မြန်မာ. In Unicode the medial
    # always follows the consonant, so a leading medial is always legacy.
    # Only word-initially: in ကျပ် the medial legitimately follows က and
    # precedes the coda ပ, and must never swap.
    text = re.sub(r"(?<![\u1000-\u109f])([\u103b\u103c])([\u1000-\u1021])",
                   r"\2\1", text)
    for variant, standard in sorted(SPELLING_VARIANTS.items(), key=lambda kv: -len(kv[0])):
        if variant != standard:
            text = text.replace(variant, standard)
    # Thousands separators first, so 1,234.56 -> 1234.56 before decimals.
    text = re.sub(r"(\d),(\d)", r"\1\2", text)
    text = re.sub(r"(\d),(\d)", r"\1\2", text)
    # Version numbers: 2.0.1 -> နှစ် ဒသမ သုည ဒသမ တစ် (before decimals,
    # which would leave the second dot spoken).
    def _version(m: re.Match) -> str:
        parts = m.group(0).split(".")
        if len(parts[-1]) == 4:  # dotted date 12.12.2026, not a version
            return m.group(0)
        return " ဒသမ ".join(_DIGIT_WORDS[int(d)] if len(d) == 1
                              else number_to_burmese(int(d)) for d in parts)
    text = re.sub(r"\b\d+(?:\.\d+){2,}\b", _version, text)
    # English month dates: 12 Jan 2026 / Jan 1, 2026 / 1st January.
    _en_months = {name: i + 1 for i, names in enumerate([
        ("january", "jan"), ("february", "feb"), ("march", "mar"),
        ("april", "apr"), ("may",), ("june", "jun"), ("july", "jul"),
        ("august", "aug"), ("september", "sep", "sept"),
        ("october", "oct"), ("november", "nov"), ("december", "dec")])
        for name in names}
    _mon = "|".join(sorted(_en_months, key=len, reverse=True))

    def _en_date(day: str, mon: str, year: str | None) -> str:
        month = _en_months[mon.lower()]
        if year:
            return _date_words(int(year), month, int(day)) or day
        return f"{_MONTHS[month]} {number_to_burmese(int(day))} ရက်"
    text = re.sub(rf"\b(\d{{1,2}})(?:st|nd|rd|th)?\s+({_mon})\.?\s+(\d{{4}})\b",
                  lambda m: _en_date(m.group(1), m.group(2), m.group(3)),
                  text, flags=re.I)
    text = re.sub(rf"\b({_mon})\.?\s+(\d{{1,2}})(?:st|nd|rd|th)?,?\s+(\d{{4}})\b",
                  lambda m: _en_date(m.group(2), m.group(1), m.group(3)),
                  text, flags=re.I)
    text = re.sub(rf"\b(\d{{1,2}})(?:st|nd|rd|th)\s+({_mon})\b\.?",
                  lambda m: _en_date(m.group(1), m.group(2), None),
                  text, flags=re.I)
    # Dates: ISO 2026-12-12, slash 12/12/2026 (day/month/year, Myanmar
    # order) and 2026/12/12, dotted 12.12.2026. Invalid dates (2026-13-45)
    # must not crash: they fall through to plain number reading.
    def _iso(m: re.Match) -> str:
        return _date_words(int(m.group(1)), int(m.group(2)),
                           int(m.group(3))) or m.group(0)
    text = re.sub(r"\b(\d{4})-(\d{1,2})-(\d{1,2})\b\s*(?:ရက်နေ့|ရက်)?",
                  _iso, text)
    text = re.sub(r"\b(\d{4})/(\d{1,2})/(\d{1,2})\b", _iso, text)

    def _dmy(m: re.Match) -> str:
        return _date_words(int(m.group(3)), int(m.group(2)),
                           int(m.group(1))) or m.group(0)
    text = re.sub(r"\b(\d{1,2})/(\d{1,2})/(\d{4})\b", _dmy, text)
    text = re.sub(r"\b(\d{1,2})\.(\d{1,2})\.(\d{4})\b", _dmy, text)
    # Time: 7:30 -> ခုနစ်နာရီခွဲ, 7:45:10 -> + ဆယ်စက္ကန့်, 9:00 AM/PM.
    # 0:30 is read ဆယ့်နှစ်နာရီခွဲ. Invalid minutes (7:60) are not a time.
    def _time(m: re.Match) -> str:
        hour, minute = int(m.group(1)), int(m.group(2))
        second = int(m.group(3)) if m.group(3) else 0
        if minute > 59 or second > 59 or hour > 24:
            return m.group(0)
        spoken_hour = 12 if hour == 0 else hour
        if minute == 0 and not second:
            out = f"{number_to_burmese(spoken_hour)}နာရီ"
        elif minute == 30 and not second:
            out = f"{number_to_burmese(spoken_hour)}နာရီခွဲ"
        else:
            out = f"{number_to_burmese(spoken_hour)}နာရီ {number_to_burmese(minute)}မိနစ်"
            if second:
                out += f" {number_to_burmese(second)}စက္ကန့်"
        if m.group(4):
            out = ("မနက် " if m.group(4).upper() == "AM" else "ညနေ ") + out
        return out
    text = re.sub(r"\b(\d{1,2}):(\d{2})(?::(\d{2}))?(?:\s*([AaPp][Mm]))?\b",
                  _time, text)
    # Ratio/score left over: 3:2 -> သုံး အချိုး နှစ် (no colon spoken).
    text = re.sub(r"\b(\d+):(\d+)\b",
                  lambda m: (f"{number_to_burmese(int(m.group(1)))} အချိုး "
                             f"{number_to_burmese(int(m.group(2)))}"), text)
    # Percent range before negatives: 50% - 60% is a range, not minus.
    text = re.sub(
        r"(\d+(?:\.\d+)?)\s*%\s*-\s*(\d+(?:\.\d+)?)\s*%",
        lambda m: ((_decimal_words(m.group(1)) if "." in m.group(1)
                    else number_to_burmese(int(m.group(1))))
                   + " ရာခိုင်နှုန်းမှ "
                   + (_decimal_words(m.group(2)) if "." in m.group(2)
                      else number_to_burmese(int(m.group(2))))
                   + " ရာခိုင်နှုန်း"), text)
    # Currency first (it owns its decimal): $50 / $3.50 / €100 / ฿1000.
    for symbol, word in [("$", "ဒေါ်လာ"), ("€", "ယူရို"), ("£", "ပေါင်"),
                         ("¥", "ယန်း"), ("฿", "ဘတ်")]:
        text = re.sub(
            re.escape(symbol) + r"\s*(\d+(?:\.\d+)?)",
            lambda m, w=word: w + " " + (_decimal_words(m.group(1))
                                         if "." in m.group(1)
                                         else number_to_burmese(int(m.group(1)))),
            text)
    # Decimal percent, then plain decimal: 3.5% / 38.5 / .5 -> ဒသမ form
    text = re.sub(r"(\d+\.\d+)\s*%",
                  lambda m: _decimal_words(m.group(1)) + " ရာခိုင်နှုန်း", text)
    text = re.sub(r"(?<!\d)-\s*(\d+\.\d+)",
                  lambda m: "အနုတ် " + _decimal_words(m.group(1)), text)
    text = re.sub(r"(?<!\d)\.(\d+)",
                  lambda m: "သုညဒသမ" + "".join(
                      _DIGIT_WORDS[int(d)] for d in m.group(1)), text)
    text = re.sub(r"\d+\.\d+", lambda m: _decimal_words(m.group(0)), text)
    # Temperature: 30°C / 100°F
    text = re.sub(r"°\s*C\b", " ဒီဂရီ စင်တီဂရိတ်", text)
    text = re.sub(r"°\s*F\b", " ဒီဂရီ ဖာရင်ဟိုက်", text)
    text = re.sub(r"°", " ဒီဂရီ", text)  # bare angle: 45°
    # Phone country code: +95 -> ကိုးဆယ့်ငါး (plus sign not spoken).
    text = re.sub(r"\+\s*(?=\d)", "", text)
    text = re.sub(r"\b24/7\b", "တစ်နေ့လုံး", text)  # idiom, not a fraction
    # Fraction: 1/2 -> နှစ်ပုံတစ်ပုံ
    text = re.sub(r"\b(\d+)/(\d+)\b",
                  lambda m: f"{number_to_burmese(int(m.group(2)))}ပုံ{number_to_burmese(int(m.group(1)))}ပုံ", text)
    # Range: 100-200 -> တစ်ရာမှ နှစ်ရာ (dates already handled above)
    text = re.sub(r"\b(\d+)-(\d+)\b",
                  lambda m: f"{number_to_burmese(int(m.group(1)))}မှ {number_to_burmese(int(m.group(2)))}", text)
    # Negative: -5 -> အနုတ် ငါး
    text = re.sub(r"(?<![\dA-Za-z])-\s*(\d+)", lambda m: "အနုတ် " + number_to_burmese(int(m.group(1))), text)
    text = re.sub(r"(?<=[A-Za-z])-(?=\d)", " ", text)  # COVID-19
    # English ordinals: 1st..10th Pali forms, above that N မြောက်.
    _ord = {"1": "ပထမ", "2": "ဒုတိယ", "3": "တတိယ", "4": "စတုတ္ထ",
            "5": "ပဉ္စမ", "6": "ဆဋ္ဌမ", "7": "သတ္တမ", "8": "အဋ္ဌမ",
            "9": "နဝမ", "10": "ဒသမ"}
    text = re.sub(
        r"\b(\d+)(?:st|nd|rd|th)\b",
        lambda m: _ord.get(m.group(1),
                           number_to_burmese(int(m.group(1))) + "မြောက်"),
        text)
    # Scale words: 1.5 million / 2 billion / 5 thousand.
    for scale, word in [("million", "သန်း"), ("billion", "ဘီလီယံ"),
                        ("thousand", "ထောင်")]:
        text = re.sub(rf"\b{scale}\b", word, text, flags=re.I)
    # Currency codes and trailing symbol: USD 50 / 50 USD / 50$ / 100 Ks.
    text = re.sub(r"\bUSD\s*(?=\d)", "ဒေါ်လာ ", text, flags=re.I)
    text = re.sub(r"(?<=\d)\s*USD\b", " ဒေါ်လာ", text, flags=re.I)
    text = re.sub(r"(?<=\d)\s*Ks\b", " ကျပ်", text)
    text = re.sub(r"(\d+(?:\.\d+)?)\s*\$",
                  lambda m: "ဒေါ်လာ " + (_decimal_words(m.group(1))
                                         if "." in m.group(1)
                                         else number_to_burmese(int(m.group(1)))),
                  text)
    # Compound units first (km/h, m3/s, km2 as in Burmese Wikipedia
    # infoboxes), then plain units incl. ft/mi.
    for unit, word in [("km/h", "ကီလိုမီတာ တစ်နာရီနှုန်း"),
                       ("m3/s", "ကုဗမီတာ တစ်စက္ကန့်နှုန်း"),
                       ("m/s", "မီတာ တစ်စက္ကန့်နှုန်း"),
                       ("km2", "စတုရန်းကီလိုမီတာ"), ("km²", "စတုရန်းကီလိုမီတာ"),
                       ("m2", "စတုရန်းမီတာ"), ("m²", "စတုရန်းမီတာ"),
                       ("sq mi", "စတုရန်းမိုင်"), ("sq km", "စတုရန်းကီလိုမီတာ")]:
        text = text.replace(unit, " " + word)
    text = re.sub(r"(?<=\d)\s*m\b(?!/)", " မီတာ", text)  # 147 m
    # Multiplication: 2x3 / 3 x 4 -> မြှောက်; trailing 1.5x -> ဆ.
    text = re.sub(r"(\d)\s*[x×]\s*(\d)", r"\1 မြှောက် \2", text)
    text = re.sub(r"(\d)\s*[x×](?![\dA-Za-z])", r"\1ဆ", text)
    # Decimal already became Burmese words: 1.5x -> တစ်ဒသမငါးဆ.
    text = re.sub(r"([\u1000-\u109f])x(?![\dA-Za-z])", r"\1ဆ", text)
    # Number labels: No. 5 / #5 -> နံပါတ် ငါး.
    text = re.sub(r"\bNo\.\s*(?=\d)", "နံပါတ် ", text)
    text = re.sub(r"#\s*(?=\d)", "နံပါတ် ", text)
    # Units
    for unit, word in [("kg", "ကီလိုဂရမ်"), ("km", "ကီလိုမီတာ"), ("cm", "စင်တီမီတာ"),
                       ("mm", "မီလီမီတာ"), ("ml", "မီလီလီတာ"), ("ft", "ပေ"),
                       ("mi", "မိုင်"), ("lb", "ပေါင်"), ("ha", "ဟက်တာ")]:
        text = re.sub(rf"(?<=\d){unit}\b|\b{unit}\b", " " + word, text)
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
