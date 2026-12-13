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
    """Convert a non-negative integer to continuous Burmese words.

    Above ကုဋေ (10,000,000) the count of ကုဋေ is itself spoken:
    100,000,000 = ဆယ်ကုဋေ, 1,000,000,000 = တစ်ရာကုဋေ.

    >>> number_to_burmese(25)
    'နှစ်ဆယ့်ငါး'
    >>> number_to_burmese(1086)
    'တစ်ထောင့်ရှစ်ဆယ့်ခြောက်'
    >>> number_to_burmese(1985)
    'တစ်ထောင့်ကိုးရာရှစ်ဆယ့်ငါး'
    """
    if n == 0:
        return "သုည"
    if n < 0:
        raise ValueError(f"number out of supported range: {n}")
    if n >= 100_000_000:
        q, r = divmod(n, 10_000_000)
        return number_to_burmese(q) + "ကုဋေ" + (number_to_burmese(r) if r else "")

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
    "ဟုကဲ့": "ဟုတ်ကဲ့",
    "သွားပီ": "သွားပြီ",
    "လာပီ": "လာပြီ",
    "ရောက်ပီ": "ရောက်ပြီ",
    "ပြန်ပီ": "ပြန်ပြီ",
    "အိပ်ပီ": "အိပ်ပြီ",
    # ဘူး written ဝူး in chat slang; ခင်ညား / ဟုလား are fast-typing forms.
    "မသိဝူး": "မသိဘူး",
    "မလာဝူး": "မလာဘူး",
    "မစားဝူး": "မစားဘူး",
    "မသွားဝူး": "မသွားဘူး",
    "ခင်ညား": "ခင်ဗျာ",
    "ဟုလား": "ဟုတ်လား",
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
    # Abbreviations people write in articles/citations.
    for abbr, word in [(r"\be\.g\.", "ဥပမာ"), (r"\bi\.e\.", "ဆိုလိုတာက"),
                       (r"\bpp\.(?=\s*\d)", "စာမျက်နှာ"),
                       (r"\bFig\.(?=\s*\d)", "ပုံ"),
                       (r"\bChapter(?=\s+\d)", "အခန်း"),
                       (r"\bpage(?=\s+\d)", "စာမျက်နှာ"),
                       (r"\bnoon\b", "နေ့လယ်"), (r"\bmidnight\b", "သန်းခေါင်")]:
        text = re.sub(abbr, word, text, flags=re.I)
    # Era markers + circa (Shwedagon article: BC ၆ ရာစု, c. 1362).
    for era, word in [("BCE", "ဘီစီအီး"), ("BC", "ဘီစီ"), ("AD", "အေဒီ"),
                      ("CE", "စီအီး")]:
        text = re.sub(rf"\b{era}\b", word, text)
    text = re.sub(r"\bc\.(?=\s*\d)", "ခန့်မှန်း", text)
    text = re.sub(r"\bcirca\b", "ခန့်မှန်း", text, flags=re.I)
    text = re.sub(r"\bWi-?Fi\b", "Wi Fi", text, flags=re.I)
    text = re.sub(r"\bpH\b", "ပီအိပ်ချ်", text)
    # Version context: v2.0 / Python 3.12 read the minor as a number
    # (သုံး ဒသမ ဆယ့်နှစ်), never as a domain or digit-by-digit decimal.
    text = re.sub(r"\bv(\d+(?:\.\d+)+)\b",
                  lambda m: " ဒသမ ".join(number_to_burmese(int(d))
                                           for d in m.group(1).split(".")),
                  text)
    text = re.sub(r"\b(Version|Python)\s+(\d+)\.(\d+)\b(?!\.\d)",
                  lambda m: (f"{m.group(1)} {number_to_burmese(int(m.group(2)))}"
                             f" ဒသမ {number_to_burmese(int(m.group(3)))}"),
                  text, flags=re.I)
    # House/plot labels: အိမ်နံပါတ် 123/45 is a label, not a fraction.
    text = re.sub(r"(အိမ်နံပါတ်|အမှတ်|No\.)\s*(\d+)/(\d+)",
                  lambda m: (f"{m.group(1)} {number_to_burmese(int(m.group(2)))}"
                             f" စလက်ရှ် {number_to_burmese(int(m.group(3)))}"),
                  text)
    # URLs / emails / hashtags / mentions: speak the separators, never
    # leave @ . / # for the TTS to guess at. Screen keeps the original.
    text = re.sub(r"https?://", "", text)
    text = re.sub(r"([A-Za-z0-9._%+-]+)@([A-Za-z0-9.-]+)",
                  lambda m: m.group(1) + " အက် " + m.group(2).replace(".", " ဒေါ့ "),
                  text)
    text = re.sub(r"\b[A-Za-z][A-Za-z0-9-]*(?:\.[A-Za-z0-9-]+)+(?:/\S*)?",
                  lambda m: (m.group(0).replace(".", " ဒေါ့ ")
                             .replace("/", " စလက်ရှ် ")), text)
    text = re.sub(r"#(?=[A-Za-z\u1000-\u109f])", "", text)
    text = re.sub(r"@(?=[A-Za-z])", "အက် ", text)
    # Unicode vulgar fractions: ½ ¼ ¾ ⅓ ⅔ ⅛.
    for frac, (num, den) in {"½": (1, 2), "¼": (1, 4), "¾": (3, 4),
                             "⅓": (1, 3), "⅔": (2, 3), "⅛": (1, 8)}.items():
        text = text.replace(frac, f"{number_to_burmese(den)}ပုံ"
                                  f"{number_to_burmese(num)}ပုံ")
    # Thousands separators first, so 1,234.56 -> 1234.56 before decimals.
    text = re.sub(r"(\d),(\d)", r"\1\2", text)
    text = re.sub(r"(\d),(\d)", r"\1\2", text)
    # Dotted YMD date 2026.12.13 (before the version rule eats it).
    text = re.sub(r"\b(\d{4})\.(\d{1,2})\.(\d{1,2})\b",
                  lambda m: _date_words(int(m.group(1)), int(m.group(2)),
                                        int(m.group(3))) or m.group(0), text)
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
    text = re.sub(r"\b(\d{1,2})-(\d{1,2})-(\d{4})\b", _dmy, text)
    # Two-digit year: 13/12/26 = 13 Dec 2026 (articles), not a fraction.
    text = re.sub(r"\b(\d{1,2})/(\d{1,2})/(\d{2})\b",
                  lambda m: _date_words(2000 + int(m.group(3)),
                                        int(m.group(2)), int(m.group(1)))
                  or m.group(0), text)
    # Dashed phone numbers read digit by digit, never as ranges/minus:
    # 09-123-456-789, +95-9-1234567 (first group short, unlike a year).
    def _phone(m: re.Match) -> str:
        digits = re.sub(r"\D", "", m.group(0))
        if len(digits) < 7:
            return m.group(0)
        return " ".join(_DIGIT_WORDS[int(d)] for d in digits)
    text = re.sub(r"(?<!\d)(?:\+95|0\d{1,2})(?:-\d+){1,}\b", _phone, text)
    # Spaced phone 09 123 456 789 and contiguous +959123456789.
    text = re.sub(r"(?<!\d)(?:\+95|09)(?: \d{2,4}){2,}\b", _phone, text)
    text = re.sub(r"\+95\d{7,11}\b", _phone, text)
    # En/em-dash ranges: 1825–1826, 1362–63.
    text = re.sub(r"(\d)\s*[–—]\s*(\d)", r"\1မှ \2", text)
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
    # Time range 10:00-11:00 / 7:30-8:30 AM: မှ, AM/PM covers both ends.
    _time_re = r"(\d{1,2}):(\d{2})(?::(\d{2}))?(?:\s*([AaPp][Mm]))?"
    def _time_range(m: re.Match) -> str:
        ampm = m.group(3)
        suffix = f" {ampm}" if ampm else ""
        first = _time(re.match(_time_re, m.group(1) + suffix))
        second = _time(re.match(_time_re, m.group(2) + suffix))
        second = re.sub(r"^(မနက်|ညနေ) ", "", second)  # said once, at front
        return first + "မှ " + second
    text = re.sub(r"\b(\d{1,2}:\d{2}(?::\d{2})?)\s*-\s*"
                  r"(\d{1,2}:\d{2}(?::\d{2})?)(?:\s*([AaPp][Mm]))?\b",
                  _time_range, text)
    text = re.sub(r"\b(\d{1,2}):(\d{2})(?::(\d{2}))?(?:\s*([AaPp][Mm]))?\b",
                  _time, text)
    # Bare hour + AM/PM: 9 AM / 9am-5pm (range hyphen -> မှ, never အနုတ်).
    def _bare_hour(m: re.Match) -> str:
        hour = int(m.group(1))
        if hour > 12:
            return m.group(0)
        part = "မနက် " if m.group(2).upper() == "AM" else "ညနေ "
        return part + f"{number_to_burmese(hour)}နာရီ"
    text = re.sub(r"\b(\d{1,2})\s*([AaPp][Mm])\b", _bare_hour, text)
    text = re.sub(r"(နာရီခွဲ|နာရီ|မိနစ်)\s*-\s*(?=(?:မနက်|ညနေ) )",
                  r"\1မှ ", text)
    # Ratio/score left over: 3:2 -> သုံး အချိုး နှစ် (no colon spoken).
    text = re.sub(r"\b(\d+):(\d+)\b",
                  lambda m: (f"{number_to_burmese(int(m.group(1)))} အချိုး "
                             f"{number_to_burmese(int(m.group(2)))}"), text)
    # Dotted time only when AM/PM proves it is not a decimal: 7.30 AM.
    def _dotted_time(m: re.Match) -> str:
        hour, minute = int(m.group(1)), int(m.group(2))
        if minute > 59 or hour > 12:
            return m.group(0)
        part = "မနက် " if m.group(3).upper() == "AM" else "ညနေ "
        if minute == 0:
            return part + f"{number_to_burmese(hour)}နာရီ"
        if minute == 30:
            return part + f"{number_to_burmese(hour)}နာရီခွဲ"
        return part + (f"{number_to_burmese(hour)}နာရီ "
                       f"{number_to_burmese(minute)}မိနစ်")
    text = re.sub(r"\b(\d{1,2})\.(\d{2})\s*([AaPp][Mm])\b",
                  _dotted_time, text)
    # Math symbols read as words, in Burmese word order for < and >.
    text = re.sub(r"(\d+)\s*<\s*(\d+)", r"\1 သည် \2 ထက် ငယ်သည်", text)
    text = re.sub(r"(\d+)\s*>\s*(\d+)", r"\1 သည် \2 ထက် ကြီးသည်", text)
    text = re.sub(r"(\d)\s*\+\s*(\d)", r"\1 ပေါင်း \2", text)
    text = text.replace("=", " ညီမျှ ").replace("&", " နှင့် ")
    text = re.sub(r"~\s*(?=\d)", "ခန့်မှန်း ", text)
    text = text.replace("±", " အပေါင်းအနုတ် ")
    # Percent range before negatives: 50% - 60% is a range, not minus.
    text = re.sub(
        r"(\d+(?:\.\d+)?)\s*%\s*[-–—]\s*(\d+(?:\.\d+)?)\s*%",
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
    # Single-letter units, digit-anchored and before decimals convert
    # (112.17 m, 3.5 V): a Burmese word + "A"/"in" is never a unit.
    # 4G/5G and digit-anchored abbreviations (min/sec/hr/L never eat
    # a name like "Min" or a word like "second" in prose).
    text = re.sub(r"(\d)G/(\d)G", r"\1G နှင့် \2G", text)
    text = re.sub(r"(?<=\d)\s*G\b", " ဂျီ", text)
    for unit, word in [("hrs", "နာရီ"), ("hr", "နာရီ"), ("mins", "မိနစ်"),
                       ("min", "မိနစ်"), ("secs", "စက္ကန့်"), ("sec", "စက္ကန့်"),
                       ("L", "လီတာ")]:
        text = re.sub(rf"(?<=\d)\s*{unit}\b", " " + word, text)
    for unit, word in [("m", "မီတာ"), ("V", "ဗို့"), ("W", "ဝပ်"),
                       ("A", "အမ်ပီယာ"), ("in", "လက်မ")]:
        text = re.sub(rf"(?<=\d)\s*{unit}\b(?!/)", " " + word, text)
    # Decimal percent, then plain decimal: 3.5% / 38.5 / .5 -> ဒသမ form
    text = re.sub(r"(\d+\.\d+)\s*%",
                  lambda m: _decimal_words(m.group(1)) + " ရာခိုင်နှုန်း", text)
    text = re.sub(r"(?<!\d)-\s*(\d+\.\d+)",
                  lambda m: "အနုတ် " + _decimal_words(m.group(1)), text)
    text = re.sub(r"(?<!\d)\.(\d+)",
                  lambda m: "သုညဒသမ" + "".join(
                      _DIGIT_WORDS[int(d)] for d in m.group(1)), text)
    text = re.sub(r"\d+\.\d+", lambda m: _decimal_words(m.group(0)), text)
    # Coordinates (Shwedagon infobox): 16°47′54″N -> ဒီဂရီ မိနစ် စက္ကန့် မြောက်.
    for letter, word in [("N", "မြောက်"), ("S", "တောင်"),
                         ("E", "အရှေ့"), ("W", "အနောက်")]:
        text = re.sub(rf"″\s*{letter}\b", f" စက္ကန့် {word}", text)
    for letter, word in [("N", "မြောက်"), ("S", "တောင်"),
                         ("E", "အရှေ့"), ("W", "အနောက်")]:
        text = re.sub(rf"′\s*{letter}\b", f" မိနစ် {word}", text)
    for prime, word in [("′", " မိနစ် "), ("″", " စက္ကန့် ")]:
        text = text.replace(prime, word)
    for letter, word in [("N", "မြောက်"), ("S", "တောင်"),
                         ("E", "အရှေ့"), ("W", "အနောက်")]:
        text = re.sub(rf"°\s*{letter}\b", f" ဒီဂရီ {word}", text)
    # Height in feet/inches: 5'6" (paired quotes only, not a quotation).
    text = re.sub(r"(\d)'(\d)\"", r"\1 ပေ \2 လက်မ", text)
    # Temperature: 30°C / 100°F
    text = re.sub(r"°\s*C\b", " ဒီဂရီ စင်တီဂရိတ်", text)
    text = re.sub(r"°\s*F\b", " ဒီဂရီ ဖာရင်ဟိုက်", text)
    text = re.sub(r"°", " ဒီဂရီ ", text)  # bare angle: 45°, 16°47′
    # Phone country code: +95 -> ကိုးဆယ့်ငါး (plus sign not spoken).
    text = re.sub(r"\+\s*(?=\d)", "", text)
    text = re.sub(r"\b24/7\b", "တစ်နေ့လုံး", text)  # idiom, not a fraction
    # Fraction: 1/2 -> နှစ်ပုံတစ်ပုံ
    text = re.sub(r"\b(\d+)/(\d+)\b",
                  lambda m: f"{number_to_burmese(int(m.group(2)))}ပုံ{number_to_burmese(int(m.group(1)))}ပုံ", text)
    # Triple range 100-200-300 (dates/phones already handled above).
    text = re.sub(r"\b(\d+)-(\d+)-(\d+)\b",
                  lambda m: (f"{number_to_burmese(int(m.group(1)))}မှ "
                             f"{number_to_burmese(int(m.group(2)))}မှ "
                             f"{number_to_burmese(int(m.group(3)))}"), text)
    # Range: 100-200 -> တစ်ရာမှ နှစ်ရာ (dates already handled above)
    text = re.sub(r"\b(\d+)-(\d+)\b",
                  lambda m: f"{number_to_burmese(int(m.group(1)))}မှ {number_to_burmese(int(m.group(2)))}", text)
    text = re.sub(r"(\d+)-(\d+)\b",  # triple range 100-200-300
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
    for code, word in [("USD", "ဒေါ်လာ"), ("MMK", "ကျပ်"), ("THB", "ဘတ်"),
                       ("SGD", "စင်ကာပူဒေါ်လာ"), ("EUR", "ယူရို"),
                       ("JPY", "ယန်း"), ("GBP", "ပေါင်"), ("CNY", "ယွမ်"),
                       ("INR", "ရူပီး"), ("KRW", "ဝမ်")]:
        text = re.sub(rf"\b{code}\s*(?=\d)", word + " ", text, flags=re.I)
        text = re.sub(rf"(?<=\d)\s*{code}\b", " " + word, text, flags=re.I)
    text = re.sub(r"\bKs\.?\s*(?=\d)", "ကျပ် ", text)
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
                       ("sq mi", "စတုရန်းမိုင်"), ("sq km", "စတုရန်းကီလိုမီတာ"),
                       ("km 2", "စတုရန်းကီလိုမီတာ"), ("m 2", "စတုရန်းမီတာ"),
                       ("cm2", "စတုရန်းစင်တီမီတာ"), ("cm 2", "စတုရန်းစင်တီမီတာ"),
                       ("sq ft", "စတုရန်းပေ"), ("sq m", "စတုရန်းမီတာ")]:
        text = text.replace(unit, " " + word)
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
                       ("mi", "မိုင်"), ("lb", "ပေါင်"), ("ha", "ဟက်တာ"),
                       ("MB", "မဂ္ဂါဘိုက်"), ("GB", "ဂစ်ဂါဘိုက်"),
                       ("KB", "ကီလိုဘိုက်"), ("TB", "တယ်ရာဘိုက်"),
                       ("Hz", "ဟတ်ဇ်")]:
        text = re.sub(rf"(?<=\d){unit}\b|\b{unit}\b", " " + word, text)
    # English unit words (Inle infobox: 2,900 feet, 12,000 hectares).
    # Anchored to a digit/Burmese word so prose "foot" is never eaten.
    for unit, word in [("feet", "ပေ"), ("foot", "ပေ"), ("inches", "လက်မ"),
                       ("inch", "လက်မ"), ("hectares", "ဟက်တာ"),
                       ("hectare", "ဟက်တာ"), ("acres", "ဧက"), ("acre", "ဧက"),
                       ("litres", "လီတာ"), ("liters", "လီတာ"),
                       ("litre", "လီတာ"), ("liter", "လီတာ"),
                       ("gallons", "ဂါလံ"), ("gallon", "ဂါလံ"),
                       ("hours", "နာရီ"), ("hour", "နာရီ"),
                       ("minutes", "မိနစ်"), ("minute", "မိနစ်"),
                       ("seconds", "စက္ကန့်"), ("second", "စက္ကန့်"),
                       ("kilometres", "ကီလိုမီတာ"), ("kilometers", "ကီလိုမီတာ"),
                       ("metres", "မီတာ"), ("meters", "မီတာ"),
                       ("miles", "မိုင်"), ("mile", "မိုင်"),
                       ("kilograms", "ကီလိုဂရမ်"), ("grams", "ဂရမ်")]:
        text = re.sub(rf"(?<=\d|[\u1000-\u109f])\s*{unit}\b",
                      " " + word, text, flags=re.I)
    # Voice-only punctuation cleanup: dashes/ellipsis are pauses,
    # quotation marks are not spoken. Screen keeps the writer's marks.
    text = text.replace("...", "၊ ").replace("…", "၊ ")
    text = re.sub(r"[–—]", "၊ ", text)
    text = re.sub(r"([\u1000-\u109f])\s*-\s*([\u1000-\u109f])",
                  r"\1၊ \2", text)
    text = re.sub(r'["“”]', "", text)
    # Leading-zero and long digit strings (phone numbers): digit by digit.
    text = re.sub(r"\b0\d+\b",
                  lambda m: " ".join(_DIGIT_WORDS[int(d)] for d in m.group(0)), text)
    # (9+ digit plain numbers are spoken as numbers — 100,000,000 ကျပ် —
    # digit-by-digit is only for leading-zero / dashed phone strings.)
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
