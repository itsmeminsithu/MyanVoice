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

# Every rule below is a regex substitution, and there are now ~750
# distinct patterns. Python's built-in re cache holds only 512, so
# a plain re substitution per rule recompiled most patterns on
# every line (~0.4-1.6 s per sentence, round 23 audit). Compile
# each pattern once and keep it; semantics are unchanged.
_PATTERN_CACHE: dict[tuple[str, int], re.Pattern] = {}


def _sub(pattern: str, repl, text: str, flags: int = 0) -> str:
    key = (pattern, flags)
    compiled = _PATTERN_CACHE.get(key)
    if compiled is None:
        compiled = _PATTERN_CACHE[key] = re.compile(pattern, flags)
    return compiled.sub(repl, text)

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
    # Misspellings of stacked/kinzi words (Mandalay reading round):
    # cemetery and university are written without the stack in chat.
    "သင်းချိုင်း": "သင်္ချိုင်း",
    "သင်ချိုင်း": "သင်္ချိုင်း",
    "တက်ကသိုလ်": "တက္ကသိုလ်",
    "မဟုဘူး": "မဟုတ်ဘူး",
    "မဟုလား": "မဟုတ်လား",
    "ဟုတယ်": "ဟုတ်တယ်",
    # Kinzi dropped in fast typing; စျ for ဈ is a very common chat
    # spelling (စျေးနှုန်း); ဘလောက် drops the ယ် of ဘယ်လောက်.
    "မဂ်လာ": "မင်္ဂလာ",
    "စျေး": "ဈေး",
    "ဘလောက်": "ဘယ်လောက်",
    # More ဝူး negatives and ပီ for ပြီ in fast chat typing (round 12).
    "မရှိဝူး": "မရှိဘူး",
    "မဟုတ်ဝူး": "မဟုတ်ဘူး",
    "မရဝူး": "မရဘူး",
    "မဖြစ်ဝူး": "မဖြစ်ဘူး",
    "ရပီ": "ရပြီ",
    "ကောင်းပီ": "ကောင်းပြီ",
    "စားပီ": "စားပြီ",
    "လုပ်ပီ": "လုပ်ပြီ",
    "တွေ့ပီ": "တွေ့ပြီ",
    # Round 13: chat drops the ူ of သူဌေး and adds a spare း to
    # ဘာလဲ; the ASEAN article itself spells Bangkok two wrong ways
    # (ဘန်ကောတ် / ဗန်ကောက်) and တိုးတက် as တိုးတတ်.
    "သဌေး": "သူဌေး",
    "ဘာလည်း": "ဘာလဲ",
    "ဘန်ကောတ်": "ဘန်ကောက်",
    "ဗန်ကောက်": "ဘန်ကောက်",
    "တိုးတတ်": "တိုးတက်",
    # Thingyan kinzi dropped / wrong nasal in fast typing (round 14).
    "သင်းကြန်": "သင်္ကြန်",
    "သင်ကြန်": "သင်္ကြန်",
    # Food article's own spellings (round 15): မြန့်မာ့ heading,
    # စတုဒီသာ nav, မြီးရှေ list item, ဆနွင်း for နနွင်း; chat
    # လဘက် / တိုဟူး / တို့ဟူး and the misplaced dot in မုန့်.
    "မြန့်မာ": "မြန်မာ",
    "စတုဒီသာ": "စတုဒိသာ",
    "မြီးရှေ": "မြီးရှည်",
    "ဆနွင်း": "နနွင်း",
    "လဘက်": "လက်ဖက်",
    "တိုဟူး": "တို့ဖူး",
    "တို့ဟူး": "တို့ဖူး",
    "မုန့်": "မုန့်",
    # Ayeyarwady article's own spellings (round 16): မေလိခ beside
    # မလိခ, တာပိန်မြစ် beside infobox တပိန်မြစ်, ပျှမ်းမျှ typo,
    # အက်ဒမန် for အန်ဒမန်; chat drops the stack in ပခုက္ကူ and the
    # kinzi in ဟင်္သာတ, and writes ဧရာဝဒီ for ဧရာဝတီ.
    "မေလိခ": "မလိခ",
    "တာပိန်": "တပိန်",
    "ပျှမ်းမျှ": "ပျမ်းမျှ",
    "အက်ဒမန်": "အန်ဒမန်",
    "ဧရာဝဒီ": "ဧရာဝတီ",
    "ပခုကူ": "ပခုက္ကူ",
    "ဟင်သတ": "ဟင်္သာတ",
    # Kyaiktiyo article's own spellings (round 17): မျူနယ်စီပယ်
    # infobox label, အာနရောဂါ typo, အဓိဌာန် without the stack,
    # ဖူးမျှော် / ဖူးမြှော် for ဖူးမြော်; chat ကျိုက်ထီးယိုး and
    # ကင်ပွန်းစခန်း for the article's ကင်မွန်းစခန်း.
    "မျူနယ်စီပယ်": "မြူနီစီပယ်",
    "အာနရောဂါ": "အနာရောဂါ",
    "အဓိဌာန်": "အဓိဋ္ဌာန်",
    "ဖူးမျှော်": "ဖူးမြော်",
    "ဖူးမြှော်": "ဖူးမြော်",
    "ကျိုက်ထီးယိုး": "ကျိုက်ထီးရိုး",
    "ကင်ပွန်းစခန်း": "ကင်မွန်းစခန်း",
    # Thanaka chat spellings (round 18): dropped/wrong coda in
    # သနပ်ခါး, ကျောက်ပျဉ် written with a plain nasal, နံ့သာ
    # without its dot, ရှင်မတောင် voiced in fast typing.
    "သနခါး": "သနပ်ခါး",
    "သနတ်ခါး": "သနပ်ခါး",
    "ကျောက်ပျင်": "ကျောက်ပျဉ်",
    "နံသာ": "နံ့သာ",
    "ရှင်မဒေါင်": "ရှင်မတောင်",
    # Laphet article's own spellings (round 19): စရင် for စာရင်း,
    # အပါးလွှာ for အပါးလွှား, စတိုင်လ် with a stray coda; chat
    # drops/swaps the coda in လက်ဖက် and writes သုတ် for သုပ်,
    # ရှုးရှဲ for ရှူးရှဲ.
    "စရင်အငြင်းပွား": "စာရင်းအငြင်းပွား",
    "အပါးလွှာဆုံး": "အပါးလွှားဆုံး",
    "စတိုင်လ်": "စတိုင်",
    "လဖက်သုပ်": "လက်ဖက်သုပ်",
    "လက်ဖတ်သုပ်": "လက်ဖက်သုပ်",
    "လက်ဖက်သုတ်": "လက်ဖက်သုပ်",
    "ရှုးရှဲ": "ရှူးရှဲ",
    # Mogok article's own spellings (round 20): မျက်စေ့ old form,
    # တပေါင် for တဘောင်; chat drops the stack in ပတ္တမြား and
    # writes မိုးခုတ် for မိုးကုတ်.
    "မျက်စေ့": "မျက်စိ",
    "တပေါင်": "တဘောင်",
    "ပတ်တမြား": "ပတ္တမြား",
    "ပတမြား": "ပတ္တမြား",
    "မိုးခုတ်": "မိုးကုတ်",
    # Inle article's own spellings (round 21): ကျေးပေါခုန် beside
    # ကျေးပေါခုံ in the festival section; chat writes အင်းလဲ့ကန်
    # and ညောင်ရွေ့ with the wrong tone mark.
    "ကျေးပေါခုန်": "ကျေးပေါခုံ",
    "အင်းလဲ့ကန်": "အင်းလေးကန်",
    "ညောင်ရွေ့": "ညောင်ရွှေ",
    # Lethwei chat spellings (round 22): tone mark dropped in
    # လက်ဝှေ့, အလဲထိုး written with medial-ya.
    # (contextual keys: bare လက်ဝှေ is a substring of လက်ဝှေ့)
    "လက်ဝှေပွဲ": "လက်ဝှေ့ပွဲ",
    "လက်ဝှေသမား": "လက်ဝှေ့သမား",
    "အလှဲထိုး": "အလဲထိုး",
    # Chinlone chat spellings (round 23): tone mark swapped in
    # ခြင်းလုံး, dropped in ဝိုင်းခတ်, တစ် shortened in တစ်ပင်တိုင်.
    "ချင်းလုံး": "ခြင်းလုံး",
    "ဝိုင်ခတ်": "ဝိုင်းခတ်",
    "တပင်တိုင်": "တစ်ပင်တိုင်",
    # Music chat spellings (round 24): tone mark dropped in
    # ဆိုင်းဝိုင်း, swapped in စောင်းကောက်, stacked ပတ္တ written
    # out as ပတ်တ in ပတ္တလား.
    "ဆိုင်ဝိုင်း": "ဆိုင်းဝိုင်း",
    "စောင့်ကောက်": "စောင်းကောက်",
    "ပတ်တလား": "ပတ္တလား",
    # Longyi chat spellings (round 25): medial-ra for medial-ya in
    # လုံချည်, colloquial ထမီ for ထဘီ, dropped vowel in ပုဆိုး,
    # final consonant swapped in အချိတ်, medial-ra in
    # ခါးတောင်းကျိုက်, shortened ပါတိတ်.
    "လုံခြည်": "လုံချည်",
    "ထမီ": "ထဘီ",
    "ပဆိုး": "ပုဆိုး",
    "အချိပ်": "အချိတ်",
    "ခါးတောင်းကြိုက်": "ခါးတောင်းကျိုက်",
    "ပတိတ်": "ပါတိတ်",
    # Mohinga chat spellings (round 26): dot dropped in
    # မုန့်ဟင်းခါး, visarga dropped before a following word
    # (contextual keys: bare မုန့်ဟင်းခါ is a substring of the
    # standard spelling), colloquial ငပိ for ငါးပိ, dropped
    # vowel in စပါးလင်, medial-ya in အီကြာကွေး.
    "မုန်ဟင်းခါး": "မုန့်ဟင်းခါး",
    "မုန့်ဟင်းခါစား": "မုန့်ဟင်းခါးစား",
    "မုန့်ဟင်းခါဆိုင်": "မုန့်ဟင်းခါးဆိုင်",
    "မုန့်ဟင်းခါပွဲ": "မုန့်ဟင်းခါးပွဲ",
    "ငပိ": "ငါးပိ",
    "စပလင်": "စပါးလင်",
    "အီကျာကွေး": "အီကြာကွေး",
    # Burmese tofu spellings (round 27): the article itself writes
    # တိုဖူး (no dot) and တိုဖူးခြောက်း (spare visarga); chat
    # writes သုတ် for သုပ် and ကျော် for ကြော်. Voice canonical
    # is တို့ဖူး, as in the round-15 တိုဟူး mapping.
    "တိုဖူးခြောက်း": "တို့ဖူးခြောက်",
    "တိုဖူးသုတ်": "တို့ဖူးသုပ်",
    "တို့ဖူးသုတ်": "တို့ဖူးသုပ်",
    "တိုဖူးကျော်": "တို့ဖူးကြော်",
    "နှစ်ပြန်ကျော်": "နှစ်ပြန်ကြော်",
    "တိုဖူး": "တို့ဖူး",
    # Lahpet chat spellings (round 28): ကျမ inside ကျမ်း was eaten
    # by the ကျမ->ကျွန်မ variant (ရေနွေးကျမ်း -> ရေနွေးကျွန်မ်း),
    # so the longer keys must win; လဖက် drops the က်, လက်ဖတ်
    # swaps the final consonant (contextual keys only).
    "လက်ဖက်ရည်ကျမ်း": "လက်ဖက်ရည်ကြမ်း",
    "ရေနွေးကျမ်း": "ရေနွေးကြမ်း",
    "အလှူလဖက်": "အလှူလက်ဖက်",
    "လက်ဖတ်သုပ်": "လက်ဖက်သုပ်",
    "လက်ဖတ်ရည်": "လက်ဖက်ရည်",
    "လဖက်ရည်": "လက်ဖက်ရည်",
    "လဖက်": "လက်ဖက်",
    # Meeshay chat spellings (round 29): မြီးရှေး gained a spare
    # visarga from the မြီးရှေ variant (longer key must win),
    # medial dropped in မီးရှေ, ခါက်ဆွဲ / ခေါပ်ဆွဲ for
    # ခေါက်ဆွဲ, သုတ် for သုပ်, ချင် for ချဉ်.
    "မြီးရှေး": "မြီးရှည်",
    "မီးရှေ": "မြီးရှည်",
    "ရှမ်းခါက်ဆွဲ": "ရှမ်းခေါက်ဆွဲ",
    "ရှမ်းခေါပ်ဆွဲ": "ရှမ်းခေါက်ဆွဲ",
    "အုန်းနို့ခါက်ဆွဲ": "အုန်းနို့ခေါက်ဆွဲ",
    "ခါက်ဆွဲ": "ခေါက်ဆွဲ",
    "နန်းကြီးသုတ်": "နန်းကြီးသုပ်",
    "ရှမ်းခေါက်ဆွဲသုတ်": "ရှမ်းခေါက်ဆွဲသုပ်",
    "မုန်ညင်းချင်": "မုန်ညင်းချဉ်",
    # Htamanè chat spellings (round 31): spare visarga on
    # ထမနဲ / တပို့တွဲ, medial dropped in ကောက်ညင်း,
    # historical ထမင်းနဲ (htamin hne, kneaded rice).
    "ထမနဲး": "ထမနဲ",
    "တပို့တွဲး": "တပို့တွဲ",
    "ကောက်ညင်းဆန်": "ကောက်ညှင်းဆန်",
    "ကောက်ညင်း": "ကောက်ညှင်း",
    "ထမင်းနဲ": "ထမနဲ",
    # Burmese tofu deep re-check (round 32): တိုဟူး spellings
    # escaped the round-27 တိုဖူး keys (တိုဟူးသုတ် kept သုတ်);
    # chat drops the visarga (တိုဖူ / ပဲပြာ / ဆန်တဖို).
    "တိုဟူးခြောက်း": "တို့ဖူးခြောက်",
    "တိုဟူးသုတ်": "တို့ဖူးသုပ်",
    "တိုဟူးကျော်": "တို့ဖူးကြော်",
    "တိုဖူ": "တို့ဖူး",
    "တိုဟူ": "တို့ဖူး",
    "ပဲပြာ": "ပဲပြား",
    "ဆန်တဖို": "ဆန်တဖိုး",
    # Thadingyut chat spellings (round 33): spare visarga on
    # သီတင်းကျွတ် / မီးထွန်းပွဲ / တန်ဆောင်တိုင်, dropped vowel
    # length in သတင်းကျွတ်, dropped stacking in
    # အဘိဓမာ / ရှင်ဥပဂုတ်, kinzi dropped in တာဝတိန်သာ.
    "သီတင်းကျွတ်း": "သီတင်းကျွတ်",
    "သတင်းကျွတ်": "သီတင်းကျွတ်",
    "မီးထွန်းပွဲး": "မီးထွန်းပွဲ",
    "တန်ဆောင်တိုင်း": "တန်ဆောင်တိုင်",
    "ကတော့ပွဲ": "ကန်တော့ပွဲ",
    "အဘိဓမာ": "အဘိဓမ္မာ",
    "တာဝတိန်သာ": "တာဝတိံသာ",
    "ရှင်ဥပဂုတ်": "ရှင်ဥပဂုတ္တ",
    # Thingyan chat spellings (round 34): spare visarga on
    # သင်္ကြန်, dropped တစ် in နှစ်ဆန်းတရက်နေ့, medial
    # dropped in အကျတ်နေ့.
    "သင်္ကြန်း": "သင်္ကြန်",
    "နှစ်ဆန်းတရက်နေ့": "နှစ်ဆန်းတစ်ရက်နေ့",
    "အကျတ်နေ့": "အကြတ်နေ့",
    # Kason chat spellings (round 35): spare visarga on
    # ကဆုန် / ညောင်ရေသွန်းပွဲ, dropped stacking in
    # ပရိဘောဂစေတီ written ပရိဘောဂစေတီ is standard;
    # ဗုဒ္ဓ written ဗုဒ in fast typing.
    "ကဆုန်း": "ကဆုန်",
    "ညောင်ရေသွန်းပွဲး": "ညောင်ရေသွန်းပွဲ",
    "ဗုဒနေ့": "ဗုဒ္ဓနေ့",
    "မဟာဗောဒိ": "မဟာဗောဓိ",
    # Tazaungdaing chat spellings (round 36): spare visarga on
    # ကျီးမနိုးပွဲ / မီးပုံးပျံ, dropped visarga in မသိုသင်္ကန်း,
    # သုတ် for သုပ်, စွမ်း for ဆွမ်း (contextual), ကထိန်း
    # with spare visarga in compounds.
    "မသိုသင်္ကန်း": "မသိုးသင်္ကန်း",
    "မယ်ဇလီဖူးသုတ်": "မယ်ဇလီဖူးသုပ်",
    "ဆွမ်းဦးမျှောပွဲး": "ဆွမ်းဦးမျှောပွဲ",
    "စွမ်းဦးမျှောပွဲ": "ဆွမ်းဦးမျှောပွဲ",
    "ကျီးမနိုးပွဲး": "ကျီးမနိုးပွဲ",
    "ကထိန်းသင်္ကန်း": "ကထိန်သင်္ကန်း",
    "ကထိန်းရာသီ": "ကထိန်ရာသီ",
    "ကထိန်းပွဲ": "ကထိန်ပွဲ",
    "မီးပုံးပျံး": "မီးပုံးပျံ",
    # Waso / Dhammacakka chat spellings (round 37): dropped
    # visarga in ဝါဆိုလပြည့်နေ့ / သစ္စာလေးပါ, ျ for ြ in
    # ဓမ္မစကျာ, long vowel in ဓမ္မာစကြာ, kinzi dropped in
    # ဝါဆိုသက်န်း, stacking simplified in ပစ္စဝဂ္ဂီ /
    # ကောန္ဒည / ပစ္စိမဝါ, spare visarga on ဝါဆိုး compounds
    # and ရှင်ပြုပွဲး / ရဟန်းခံပွဲး, spare asat in မဂ္ဂင်္ရှစ်.
    "ဝါဆိုလပြည့်နေ့": "ဝါဆိုလပြည့်နေ့",
    "ဝါဆိုးလပြည့်နေ့": "ဝါဆိုလပြည့်နေ့",
    "ဝါဆိုးသင်္ကန်း": "ဝါဆိုသင်္ကန်း",
    "ဝါဆိုသက်န်း": "ဝါဆိုသင်္ကန်း",
    "ဓမ္မစကျာနေ့": "ဓမ္မစကြာနေ့",
    "ဓမ္မာစကြာနေ့": "ဓမ္မစကြာနေ့",
    "ဓမ္မစကျာ": "ဓမ္မစကြာ",
    "ပစ္စဝဂ္ဂီ": "ပဉ္စဝဂ္ဂီ",
    "ကောန္ဒည": "ကောဏ္ဍည",
    "မိဂဒါဝုံ": "မိဂဒါဝုန်",
    "ကပ္ပိလဝတ်": "ကပိလဝတ်",
    "ပစ္စိမဝါ": "ပစ္ဆိမဝါ",
    "မဂ္ဂင်္ရှစ်ပါး": "မဂ္ဂင်ရှစ်ပါး",
    "သစ္စာလေးပါ": "သစ္စာလေးပါး",
    "ရှင်ပြုပွဲး": "ရှင်ပြုပွဲ",
    "ရဟန်းခံပွဲး": "ရဟန်းခံပွဲ",
    # Wagaung / Metta Day chat spellings (round 38): dropped
    # visarga in ဝါခေါင်လပြည့်နေ့, split compounds
    # (မေတ္တာ အခါတော်နေ့, စာရေးတံမဲ ပွဲ, ဝါခေါင်လ ပြည့်နေ့,
    # သလာက ဘတ်), spare visarga in စာရေးတံမဲပွဲး, Pali-ised
    # မေတ္တာသုတ္တ, short vowel in သံဃဘတ် / ပဒေသပင်, spare
    # coda in ဆွမ်းအုတ်ပ်, stacking simplified in ခတ်တာပန်း.
    "ဝါခေါင်လပြည့်နေ့": "ဝါခေါင်လပြည့်နေ့",
    "ဝါခေါင်လ ပြည့်နေ့": "ဝါခေါင်လပြည့်နေ့",
    "လပြည့်နေ့": "လပြည့်နေ့",
    "မေတ္တာ အခါတော်နေ့": "မေတ္တာအခါတော်နေ့",
    "စာရေးတံမဲပွဲး": "စာရေးတံမဲပွဲ",
    "စာရေးတံမဲ ပွဲ": "စာရေးတံမဲပွဲ",
    "မေတ္တာသုတ္တ": "မေတ္တာသုတ်",
    "သံဃဘတ်": "သံဃာဘတ်",
    "သလာက ဘတ်": "သလာကဘတ်",
    "ပဒေသပင်": "ပဒေသာပင်",
    "ဆွမ်းအုတ်ပ်": "ဆွမ်းအုပ်",
    "ခတ်တာပန်း": "ခတ္တာပန်း",
    # Tawthalin / regatta chat spellings (round 39): long
    # vowel + split in ဂရုဓမ္မာ အခါတော်နေ့, split compound
    # ဂရုဓမ္မ အခါတော်နေ့ / လှေပြိုင် ပွဲ, spare visarga in
    # လှေပြိုင်ပွဲး, ယ for ရ in ယင်းမာပန်း, split month
    # compound တော်သလင်းလ ပြည့်နေ့.
    "တော်သလင်းလ ပြည့်နေ့": "တော်သလင်းလပြည့်နေ့",
    "ဂရုဓမ္မာ အခါတော်နေ့": "ဂရုဓမ္မအခါတော်နေ့",
    "ဂရုဓမ္မ အခါတော်နေ့": "ဂရုဓမ္မအခါတော်နေ့",
    "ဂရုဓမ္မာနေ့": "ဂရုဓမ္မနေ့",
    "လှေပြိုင်ပွဲး": "လှေပြိုင်ပွဲ",
    "လှေပြိုင် ပွဲ": "လှေပြိုင်ပွဲ",
    "ယင်းမာပန်း": "ရင်းမာပန်း",
    # Thadingyut / lighting festival chat spellings (round
    # 40): dropped visarga in သီတင်ကျွတ်, split compounds
    # (သီတင်းကျွတ် လပြည့်နေ့, သီတင်းကျွတ်လ ပြည့်နေ့,
    # အဘိဓမ္မာ အခါတော်နေ့), spare visarga in
    # သီတင်းကျွတ်ပွဲး / သီတင်းကျွတ်လပြည့်နေ့း /
    # အဘိဓမ္မာအခါတော်နေ့း.
    "သီတင်းကျွတ်လပြည့်နေ့း": "သီတင်းကျွတ်လပြည့်နေ့",
    "အဘိဓမ္မာအခါတော်နေ့း": "အဘိဓမ္မာအခါတော်နေ့",
    "သီတင်းကျွတ် လပြည့်နေ့": "သီတင်းကျွတ်လပြည့်နေ့",
    "သီတင်းကျွတ်လ ပြည့်နေ့": "သီတင်းကျွတ်လပြည့်နေ့",
    "အဘိဓမ္မာ အခါတော်နေ့": "အဘိဓမ္မာအခါတော်နေ့",
    "သီတင်းကျွတ်ပွဲး": "သီတင်းကျွတ်ပွဲ",
    "သီတင်ကျွတ်": "သီတင်းကျွတ်",
    # Tabaung full moon chat spellings (round 41): split
    # compounds (တပေါင်း လပြည့်နေ့, တပေါင်းလ ပြည့်နေ့,
    # သဲပုံ စေတီပွဲတော်, ရွှေတိဂုံ ဘုရားပွဲတော်), spare
    # visarga in တပေါင်းလပြည့်နေ့း / တပေါင်းပွဲး. The
    # တပေါင် -> တဘောင် voicing below then speaks the
    # joined standard as တဘောင်း... like bare တပေါင်း.
    "တပေါင်းလပြည့်နေ့း": "တပေါင်းလပြည့်နေ့",
    "တပေါင်း လပြည့်နေ့": "တပေါင်းလပြည့်နေ့",
    "တပေါင်းလ ပြည့်နေ့": "တပေါင်းလပြည့်နေ့",
    "သဲပုံ စေတီပွဲတော်": "သဲပုံစေတီပွဲတော်",
    "ရွှေတိဂုံ ဘုရားပွဲတော်": "ရွှေတိဂုံဘုရားပွဲတော်",
    "ရွှေတိဂုံ ဘုရားပွဲ": "ရွှေတိဂုံဘုရားပွဲ",
    "သဲပုံ စေတီ": "သဲပုံစေတီ",
    "တပေါင်းပွဲး": "တပေါင်းပွဲ",
    # Natdaw / National Literature Day chat spellings
    # (round 42): split compounds (စာဆိုတော် နေ့,
    # စာဆို တော်နေ့, အမျိုးသား စာပေဆု, စာပေ ဗိမာန်,
    # သက်ကြီး စာဆိုတော် ပူဇော်ပွဲ), spare visarga in
    # စာဆိုတော်နေ့း / စာပေဟောပြောပွဲး, dropped visarga
    # in အမျိုသားစာပေဆု (seen on Burmese Wikipedia).
    "သက်ကြီး စာဆိုတော် ပူဇော်ပွဲ":
        "သက်ကြီးစာဆိုတော်ပူဇော်ပွဲ",
    "အမျိုးသား စာပေဆု": "အမျိုးသားစာပေဆု",
    "အမျိုသားစာပေဆု": "အမျိုးသားစာပေဆု",
    "စာဆိုတော်နေ့း": "စာဆိုတော်နေ့",
    "စာဆိုတော် နေ့": "စာဆိုတော်နေ့",
    "စာဆို တော်နေ့": "စာဆိုတော်နေ့",
    "စာပေဟောပြောပွဲး": "စာပေဟောပြောပွဲ",
    "စာပေ ဗိမာန်": "စာပေဗိမာန်",
    # Kason / Nyaung Ye Thun chat spellings (round 43,
    # Burmese Wikipedia "ညောင်ရေသွန်းပွဲ"): split
    # compounds (ညောင် ရေသွန်းပွဲ, ကဆုန် လပြည့်နေ့,
    # ကဆုန်လပြည့် နေ့, ဗုဒ္ဓ နေ့, ဗောဓိ ညောင်ပင်),
    # spare visarga in ဗုဒ္ဓနေ့း / ကဆုန်လပြည့်နေ့း,
    # and Wikipedia's own ညောင်ရေသွင်းပွဲ for the
    # standard ညောင်ရေသွန်းပွဲ. The month + လပြည့်နေ့
    # split-join and spare-visarga fixes that rounds
    # 40/41 gave သီတင်းကျွတ် / တပေါင်း are completed
    # for the other ten months here.
    "ညောင်ရေသွင်းပွဲတော်": "ညောင်ရေသွန်းပွဲတော်",
    "ညောင်ရေသွင်းပွဲ": "ညောင်ရေသွန်းပွဲ",
    "ညောင် ရေသွန်းပွဲ": "ညောင်ရေသွန်းပွဲ",
    "ညောင်ရေ သွန်းပွဲ": "ညောင်ရေသွန်းပွဲ",
    "ကဆုန်လပြည့်နေ့း": "ကဆုန်လပြည့်နေ့",
    "ကဆုန် လပြည့်နေ့": "ကဆုန်လပြည့်နေ့",
    "ကဆုန်လ ပြည့်နေ့": "ကဆုန်လပြည့်နေ့",
    "ကဆုန်လပြည့် နေ့": "ကဆုန်လပြည့်နေ့",
    "ဗုဒ္ဓနေ့း": "ဗုဒ္ဓနေ့",
    "ဗုဒ္ဓ နေ့": "ဗုဒ္ဓနေ့",
    "ဗောဓိ ညောင်ပင်": "ဗောဓိညောင်ပင်",
    "ဗောဓိညောင် ပင်": "ဗောဓိညောင်ပင်",
    "တန်ခူးလပြည့်နေ့း": "တန်ခူးလပြည့်နေ့",
    "တန်ခူး လပြည့်နေ့": "တန်ခူးလပြည့်နေ့",
    "တန်ခူးလ ပြည့်နေ့": "တန်ခူးလပြည့်နေ့",
    "နယုန်လပြည့်နေ့း": "နယုန်လပြည့်နေ့",
    "နယုန် လပြည့်နေ့": "နယုန်လပြည့်နေ့",
    "နယုန်လ ပြည့်နေ့": "နယုန်လပြည့်နေ့",
    "ဝါဆိုလပြည့်နေ့း": "ဝါဆိုလပြည့်နေ့",
    "ဝါဆို လပြည့်နေ့": "ဝါဆိုလပြည့်နေ့",
    "ဝါဆိုလ ပြည့်နေ့": "ဝါဆိုလပြည့်နေ့",
    "ဝါခေါင်လပြည့်နေ့း": "ဝါခေါင်လပြည့်နေ့",
    "ဝါခေါင် လပြည့်နေ့": "ဝါခေါင်လပြည့်နေ့",
    "ဝါခေါင်လ ပြည့်နေ့": "ဝါခေါင်လပြည့်နေ့",
    "တော်သလင်းလပြည့်နေ့း": "တော်သလင်းလပြည့်နေ့",
    "တော်သလင်း လပြည့်နေ့": "တော်သလင်းလပြည့်နေ့",
    "တော်သလင်းလ ပြည့်နေ့": "တော်သလင်းလပြည့်နေ့",
    "တန်ဆောင်မုန်းလပြည့်နေ့း": "တန်ဆောင်မုန်းလပြည့်နေ့",
    "တန်ဆောင်မုန်း လပြည့်နေ့": "တန်ဆောင်မုန်းလပြည့်နေ့",
    "တန်ဆောင်မုန်းလ ပြည့်နေ့": "တန်ဆောင်မုန်းလပြည့်နေ့",
    "နတ်တော်လပြည့်နေ့း": "နတ်တော်လပြည့်နေ့",
    "နတ်တော် လပြည့်နေ့": "နတ်တော်လပြည့်နေ့",
    "နတ်တော်လ ပြည့်နေ့": "နတ်တော်လပြည့်နေ့",
    "ပြာသိုလပြည့်နေ့း": "ပြာသိုလပြည့်နေ့",
    "ပြာသို လပြည့်နေ့": "ပြာသိုလပြည့်နေ့",
    "ပြာသိုလ ပြည့်နေ့": "ပြာသိုလပြည့်နေ့",
    "တပို့တွဲလပြည့်နေ့း": "တပို့တွဲလပြည့်နေ့",
    "တပို့တွဲ လပြည့်နေ့": "တပို့တွဲလပြည့်နေ့",
    "တပို့တွဲလ ပြည့်နေ့": "တပို့တွဲလပြည့်နေ့",
    # Nayon / Tipitaka exam chat spellings (round 44,
    # Burmese Wikipedia "စာပြန်တော်ပွဲ"): split
    # compounds (စာပြန် တော်ပွဲ, စာပြန်တော် ပွဲ,
    # စာပြန် ပွဲ, ပထမပြန် စာမေးပွဲ, တိပိဋက ဓရ,
    # တိပိဋက ကောဝိဒ, ပိဋကတ် သုံးပုံ, မဟာပါသာဏ
    # ဂူဟာ, ပရိယတ္တိ သာသနာ), spare visarga in
    # စာပြန်တော်ပွဲး / ပထမပြန်စာမေးပွဲး, Wikipedia's
    # own သာသာနာ for standard သာသနာ, and ဘ႑ာ
    # where U+1091 (Shan digit one, used as the
    # stacked ṇḍ ligature in Pali loans) was read as
    # the number တစ်: ဓမ္မဘ႑ာဂါရိက must speak
    # ဓမ္မဘဏ္ဍာဂါရိက, never ဓမ္မဘတစ် ာဂါရိက.
    "ဓမ္မဘ႑ာဂါရိက": "ဓမ္မဘဏ္ဍာဂါရိက",
    "ဘ႑ာ": "ဘဏ္ဍာ",
    "စာပြန်တော်ပွဲး": "စာပြန်တော်ပွဲ",
    "စာပြန် တော်ပွဲ": "စာပြန်တော်ပွဲ",
    "စာပြန်တော် ပွဲ": "စာပြန်တော်ပွဲ",
    "စာပြန်ပွဲး": "စာပြန်ပွဲ",
    "စာပြန် ပွဲ": "စာပြန်ပွဲ",
    "ပထမပြန်စာမေးပွဲး": "ပထမပြန်စာမေးပွဲ",
    "ပထမပြန် စာမေးပွဲ": "ပထမပြန်စာမေးပွဲ",
    "တိပိဋက ဓရ": "တိပိဋကဓရ",
    "တိပိဋက ကောဝိဒ": "တိပိဋကကောဝိဒ",
    "ပိဋကတ် သုံးပုံ": "ပိဋကတ်သုံးပုံ",
    "မဟာပါသာဏ ဂူဟာ": "မဟာပါသာဏဂူဟာ",
    "ပရိယတ္တိ သာသာနာ": "ပရိယတ္တိသာသနာ",
    "ပရိယတ္တိ သာသနာ": "ပရိယတ္တိသာသနာ",
    "သာသာနာ": "သာသနာ",
    # Pyatho cavalry / Ananda / Manaw chat spellings
    # (round 45, Burmese Wikipedia "မြင်းခင်းသဘင်" +
    # "အာနန္ဒာဘုရား"): split compounds (မြင်းခင်း
    # သဘင်, မြင်းခင်းစက်သွင်း ပွဲ, အာနန္ဒာ
    # ဘုရားပွဲတော်, မနော ပွဲတော်, လှံလျင် ပစ်,
    # ဗျူဟာ သဘင်), spare visarga in
    # မြင်းခင်းသဘင်ပွဲး / အာနန္ဒာဘုရားပွဲတော်း /
    # မနောပွဲတော်း, Wikipedia's own မြင်ခင်း
    # (missing း) and ခြီးမြှင့် for standard
    # မြင်းခင်း / ချီးမြှင့်.
    "မြင်ခင်းစက်သွင်းသဘင်တော်ပွဲ":
        "မြင်းခင်းစက်သွင်းသဘင်တော်ပွဲ",
    "မြင်ခင်းစက်သွင်း": "မြင်းခင်းစက်သွင်း",
    "မြင်ခင်းသဘင်": "မြင်းခင်းသဘင်",
    "မြင်းခင်းစက်သွင်း ပွဲ": "မြင်းခင်းစက်သွင်းပွဲ",
    "မြင်းခင်း စက်သွင်းသဘင်": "မြင်းခင်းစက်သွင်းသဘင်",
    "မြင်းခင်း စက်သွင်းပွဲ": "မြင်းခင်းစက်သွင်းပွဲ",
    "မြင်းခင်းစက် သွင်းပွဲ": "မြင်းခင်းစက်သွင်းပွဲ",
    "မြင်းခင်းသဘင်ပွဲး": "မြင်းခင်းသဘင်ပွဲ",
    "မြင်းခင်း သဘင်": "မြင်းခင်းသဘင်",
    "မြင်းခင်းပွဲတော်း": "မြင်းခင်းပွဲတော်",
    "မြင်းခင်း ပွဲတော်": "မြင်းခင်းပွဲတော်",
    "မြင်းခင်း ပွဲ": "မြင်းခင်းပွဲ",
    "အာနန္ဒာဘုရားပွဲတော်း": "အာနန္ဒာဘုရားပွဲတော်",
    "အာနန္ဒာ ဘုရားပွဲတော်": "အာနန္ဒာဘုရားပွဲတော်",
    "အာနန္ဒာဘုရား ပွဲတော်": "အာနန္ဒာဘုရားပွဲတော်",
    "အာနန္ဒာ ဘုရား": "အာနန္ဒာဘုရား",
    "ကချင်မနောပွဲတော်း": "ကချင်မနောပွဲတော်",
    "ကချင် မနောပွဲတော်": "ကချင်မနောပွဲတော်",
    "ကချင်မနော ပွဲတော်": "ကချင်မနောပွဲတော်",
    "မနောပွဲတော်း": "မနောပွဲတော်",
    "မနော ပွဲတော်": "မနောပွဲတော်",
    "မနော တိုင်": "မနောတိုင်",
    "မနော ကွင်း": "မနောကွင်း",
    "မြင်းစီးချင်း ထိုး": "မြင်းစီးချင်းထိုး",
    "လှံလျင် ပစ်": "လှံလျင်ပစ်",
    "ဗျူဟာ သဘင်": "ဗျူဟာသဘင်",
    "ခြီးမြှင့်": "ချီးမြှင့်",
    # Karen New Year chat spellings (round 46): split
    # compounds, spare visarga, ရ for ယ in ဒုံးရိမ်းအက
    # (as written in English guides), and Wikipedia's own
    # လပြာသိုဆန်း word order for ပြာသိုလဆန်း.
    "ကရင်အမျိုးသားနှစ်သစ်ကူးနေ့း": "ကရင်အမျိုးသားနှစ်သစ်ကူးနေ့",
    "ကရင်အမျိုးသား နှစ်သစ်ကူးနေ့": "ကရင်အမျိုးသားနှစ်သစ်ကူးနေ့",
    "ကရင်နှစ်သစ်ကူးပွဲတော်း": "ကရင်နှစ်သစ်ကူးပွဲတော်",
    "ကရင်နှစ်သစ်ကူးနေ့း": "ကရင်နှစ်သစ်ကူးနေ့",
    "ကရင် နှစ်သစ်ကူးပွဲတော်": "ကရင်နှစ်သစ်ကူးပွဲတော်",
    "ကရင်နှစ်သစ်ကူး ပွဲတော်": "ကရင်နှစ်သစ်ကူးပွဲတော်",
    "ကရင် နှစ်သစ်ကူးနေ့": "ကရင်နှစ်သစ်ကူးနေ့",
    "ကရင်နှစ်သစ်ကူး နေ့": "ကရင်နှစ်သစ်ကူးနေ့",
    "ကရင် နှစ်သစ်ကူး": "ကရင်နှစ်သစ်ကူး",
    "ကရင်အမျိုးသား အလံတော်": "ကရင်အမျိုးသားအလံတော်",
    "ကရင်အမျိုးသား သီချင်း": "ကရင်အမျိုးသားသီချင်း",
    "ဒုံးရိမ်းအက": "ဒုံးယိမ်းအက",
    "ဒုံးရိမ်း အက": "ဒုံးယိမ်းအက",
    "ဒုံးယိမ်း အက": "ဒုံးယိမ်းအက",
    "ဝါးညှပ် အက": "ဝါးညှပ်အက",
    "ကောက်သစ်စား ပွဲ": "ကောက်သစ်စားပွဲ",
    "ကောက်သစ် စားပွဲ": "ကောက်သစ်စားပွဲ",
    "လပြာသိုဆန်း": "ပြာသိုလဆန်း",
    "ပြာသိုလဆန်း တစ်ရက်": "ပြာသိုလဆန်းတစ်ရက်",
    "ပြာသိုဆန်း တစ်ရက်": "ပြာသိုလဆန်းတစ်ရက်",
    "ကရင်တောင်သူ ရုပ်ကြီး": "ကရင်တောင်သူရုပ်ကြီး",
    # Kathina / Tazaungmon chat spellings (round 47):
    # split compounds, spare visarga, and Burmese
    # Wikipedia's own တန်ဆောင်မှုန်း / တန်ဆောင်းမုန်း
    # spellings for တန်ဆောင်မုန်း.
    "ကထိန်သင်္ကန်းကပ်လှူပွဲး": "ကထိန်သင်္ကန်းကပ်လှူပွဲ",
    "ကထိန်သင်္ကန်း ကပ်လှူပွဲ": "ကထိန်သင်္ကန်းကပ်လှူပွဲ",
    "မသိုးသင်္ကန်းရက်လှူပွဲး": "မသိုးသင်္ကန်းရက်လှူပွဲ",
    "မသိုးသင်္ကန်း ရက်လှူပွဲ": "မသိုးသင်္ကန်းရက်လှူပွဲ",
    "စုပေါင်းမဟာဘုံ ကထိန်": "စုပေါင်းမဟာဘုံကထိန်",
    "ကထိန်ပွဲတော်း": "ကထိန်ပွဲတော်",
    "ကထိန် ပွဲတော်": "ကထိန်ပွဲတော်",
    "ပံ့သကူပစ်ပွဲး": "ပံ့သကူပစ်ပွဲ",
    "ပံ့သကူ ပစ်ပွဲ": "ပံ့သကူပစ်ပွဲ",
    "မဟာဘုံ ကထိန်": "မဟာဘုံကထိန်",
    "ကထိန်လျာ သင်္ကန်း": "ကထိန်လျာသင်္ကန်း",
    "ကြတ္တိကာ နက္ခတ်": "ကြတ္တိကာနက္ခတ်",
    "မသိုး သင်္ကန်း": "မသိုးသင်္ကန်း",
    "ပဒေသာ ပင်": "ပဒေသာပင်",
    "နိဗ္ဗာန် ဈေး": "နိဗ္ဗာန်ဈေး",
    "ကျီးမနိုး ပွဲ": "ကျီးမနိုးပွဲ",
    "သူခိုးကြီး ည": "သူခိုးကြီးည",
    "တန်ဆောင်မှုန်း": "တန်ဆောင်မုန်း",
    "တန်ဆောင်းမုန်း": "တန်ဆောင်မုန်း",
    # Htamane / Tabodwe chat spellings (round 48): split
    # compounds, spare visarga, and Burmese Wikipedia's
    # own ထမင်းနှဲ / ထမနှဲ / နှမ်းမနဲ / မိးဖုန်းပွဲ /
    # တပိုဝ်တွဲ spellings. ထမနဲ့ alone is left alone:
    # it can be ထမနဲ + နဲ့ ("with htamane").
    "ထမနဲပွဲတော်း": "ထမနဲပွဲတော်",
    "ထမနဲထိုး ပြိုင်ပွဲ": "ထမနဲထိုးပြိုင်ပွဲ",
    "ထမနဲ ထိုးပြိုင်ပွဲ": "ထမနဲထိုးပြိုင်ပွဲ",
    "ထမနဲ ထိုးပွဲ": "ထမနဲထိုးပွဲ",
    "ထမနဲ ပွဲ": "ထမနဲပွဲ",
    "မီးဖုန်း သဘင်": "မီးဖုန်းသဘင်",
    "မီးပုံ သဘင်": "မီးပုံသဘင်",
    "မီးဖုန်း ပွဲ": "မီးဖုန်းပွဲ",
    "မီးဖုံး ပွဲ": "မီးဖုံးပွဲ",
    "မီးပုံ ပွဲ": "မီးပုံပွဲ",
    "မိးဖုန်းပွဲ": "မီးဖုန်းပွဲ",
    "ယာဂု ထမနဲ": "ယာဂုထမနဲ",
    "ယာဂု ပွဲ": "ယာဂုပွဲ",
    "မာဃ နက္ခတ်": "မာဃနက္ခတ်",
    "ဧကာဒသမ လ": "ဧကာဒသမလ",
    "ပေါက် ပန်း": "ပေါက်ပန်း",
    "ကုံ ရာသီ": "ကုံရာသီ",
    "ထမင်းနှဲ": "ထမနဲ",
    "နှမ်းမနဲ": "ထမနဲ",
    "ထမနှဲ": "ထမနဲ",
    "တပိုဝ်တွဲ": "တပို့တွဲ",
    # Mount Popa chat spellings (round 49): split
    # compounds, spare visarga, and Burmese Wikipedia's
    # own ပုပ္ပား spelling (article body) standardized
    # to ပုပ္ပါး (article title).
    "ပုပ္ပါးတောင်တက်ပွဲး": "ပုပ္ပါးတောင်တက်ပွဲ",
    "ပုပ္ပါးတောင် တက်ပွဲ": "ပုပ္ပါးတောင်တက်ပွဲ",
    "ပုပ္ပါး တောင်တက်ပွဲ": "ပုပ္ပါးတောင်တက်ပွဲ",
    "ပုပ္ပါး မယ်တော်": "ပုပ္ပါးမယ်တော်",
    "ပုပ္ပါးတောင်း": "ပုပ္ပါးတောင်",
    "ပုပ္ပါး တောင်": "ပုပ္ပါးတောင်",
    "မဟာဂီရိ နတ်မောင်နှမ": "မဟာဂီရိနတ်မောင်နှမ",
    "မင်းမဟာဂီရိ နတ်": "မင်းမဟာဂီရိနတ်",
    "မီးတောင် ဟောင်း": "မီးတောင်ဟောင်း",
    "တောင်တက် ပွဲ": "တောင်တက်ပွဲ",
    "တောင် ကလပ်": "တောင်ကလပ်",
    "တောင် မကြီး": "တောင်မကြီး",
    "စံကား ပန်း": "စံကားပန်း",
    "စံကား ပင်": "စံကားပင်",
    "နတ် တောင်": "နတ်တောင်",
    "ပုပ္ပား": "ပုပ္ပါး",
    # Mrauk U chat/Rakhine spellings (round 50): split
    # compounds, spare visarga, Rakhine Wikipedia's own
    # သျှစ်သောင်း / ထုက္ကံသိမ် standardized to Burmese
    # ရှစ်သောင်း / ထုက္ကန်သိမ် for narration, voice only.
    "မြောက်ဦးဘုရင့်နိုင်ငံတော်း": "မြောက်ဦးဘုရင့်နိုင်ငံတော်",
    "ရှစ်သောင်းပုထိုးတော်ကြီးး": "ရှစ်သောင်းပုထိုးတော်ကြီး",
    "ထုက္ကန်သိမ်ပုထိုးတော်ကြီးး": "ထုက္ကန်သိမ်ပုထိုးတော်ကြီး",
    "ကိုးသောင်းပုထိုးတော်ကြီးး": "ကိုးသောင်းပုထိုးတော်ကြီး",
    "မြောက်ဦးမြို့း": "မြောက်ဦးမြို့",
    "မြောက်ဦး မြို့": "မြောက်ဦးမြို့",
    "မြောက်ဦး ခေတ်": "မြောက်ဦးခေတ်",
    "မြောက် ဦး": "မြောက်ဦး",
    "သျှစ်သောင်းပုထိုး": "ရှစ်သောင်းပုထိုး",
    "သျှိုက်သောင်းဘုရား": "ရှစ်သောင်းဘုရား",
    "ရှစ်သောင်း ဘုရား": "ရှစ်သောင်းဘုရား",
    "ရှစ်သောင်း ပုထိုး": "ရှစ်သောင်းပုထိုး",
    "သျှစ်သောင်း": "ရှစ်သောင်း",
    "ထုက္ကံသိမ်ပုထိုး": "ထုက္ကန်သိမ်ပုထိုး",
    "ထုက္ကန် သိမ်": "ထုက္ကန်သိမ်",
    "ထုက္ကံသိမ်": "ထုက္ကန်သိမ်",
    "ကိုးသောင်း ဘုရား": "ကိုးသောင်းဘုရား",
    "ကိုးသောင်း ပုထိုး": "ကိုးသောင်းပုထိုး",
    "အံတော် သိမ်ဘုရား": "အံတော်သိမ်ဘုရား",
    "အံတော် သိမ်": "အံတော်သိမ်",
    "လေးမျက်နှာ ဘုရား": "လေးမျက်နှာဘုရား",
    "မင်းစော မွန်": "မင်းစောမွန်",
    "ကုလားတန် မြစ်": "ကုလားတန်မြစ်",
    "ရခိုင် ရိုးမ": "ရခိုင်ရိုးမ",
    # Pyu ancient cities (round 51): split compounds,
    # spare visarga, and ဟလင်း standardized to ဟန်လင်း.
    "သရေခေတ္တရာမြို့ဟောင်းး": "သရေခေတ္တရာမြို့ဟောင်း",
    "သရေခေတ္တရာ မြို့ဟောင်း": "သရေခေတ္တရာမြို့ဟောင်း",
    "သရေခေတ္တရာ မြို့": "သရေခေတ္တရာမြို့",
    "သရေခေတ္တရားမြို့": "သရေခေတ္တရာမြို့",
    "ဗိဿနိုးမြို့ဟောင်းး": "ဗိဿနိုးမြို့ဟောင်း",
    "ဗိဿနိုး မြို့ဟောင်း": "ဗိဿနိုးမြို့ဟောင်း",
    "ဗိဿနိုး မြို့": "ဗိဿနိုးမြို့",
    "ဟန်လင်းမြို့ဟောင်းး": "ဟန်လင်းမြို့ဟောင်း",
    "ဟန်လင်း မြို့ဟောင်း": "ဟန်လင်းမြို့ဟောင်း",
    "ဟန်လင်း မြို့": "ဟန်လင်းမြို့",
    "ပျူမြို့ဟောင်းများ": "ပျူမြို့ဟောင်းများ",
    "ပျူ မြို့ဟောင်းများ": "ပျူမြို့ဟောင်းများ",
    "ပျူ မြို့ဟောင်း": "ပျူမြို့ဟောင်း",
    "ပျူ ခေတ်": "ပျူခေတ်",
    "ဘောဘောကြီး စေတီ": "ဘောဘောကြီးစေတီ",
    "ဘောဘောကြီး ဘုရား": "ဘောဘောကြီးဘုရား",
    "ကမ္ဘာ့ အမွေအနှစ်": "ကမ္ဘာ့အမွေအနှစ်",
    "ဟလင်းမြို့": "ဟန်လင်းမြို့",
    "ဟလင်း": "ဟန်လင်း",
    # Hkakabo Razi (round 52): split compounds, spare
    # visarga, and ခါခါဘိုရာဇီ standardized.
    "ခါကာဘိုရာဇီတောင်း": "ခါကာဘိုရာဇီတောင်",
    "ခါကာဘိုရာဇီ တောင်": "ခါကာဘိုရာဇီတောင်",
    "ခါကာဘိုရာဇီး": "ခါကာဘိုရာဇီ",
    "ခါခါဘိုရာဇီ": "ခါကာဘိုရာဇီ",
    "ဂမ်လန် ရာဇီ": "ဂမ်လန်ရာဇီ",
    "ဒင်းဒေါ ရာဇီ": "ဒင်းဒေါရာဇီ",
    "ပူတာအို မြို့": "ပူတာအိုမြို့",
    "နောင်မွန်း မြို့နယ်": "နောင်မွန်းမြို့နယ်",
    "ကချင် ပြည်နယ်": "ကချင်ပြည်နယ်",
    "ဟိမဝန္တာ တောင်တန်း": "ဟိမဝန္တာတောင်တန်း",
    "အရှေ့တောင် အာရှ": "အရှေ့တောင်အာရှ",
    "စာရာမေတိ တောင်": "စာရာမေတိတောင်",
    "ဇွဲကပင် တောင်": "ဇွဲကပင်တောင်",
}



@dataclass(frozen=True)
class Normalized:
    screen: str
    voice: str


def _screen_text(text: str) -> str:
    text = _sub(r"\s+", " ", text).strip()
    # Year and ခုနှစ် are separate phrases on screen: "1985 ခုနှစ်".
    text = _sub(r"(\d|[၀-၉])\s*ခုနှစ်", r"\1 ခုနှစ်", text)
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
    # Letter ဝ typed for zero ၀ (Bagan article: မိုးရေချိန် ၅၀ဝ မှ
    # ၁,ဝဝဝ မီလီမီတာ). Only glued to a digit/comma and followed by
    # ဝ/space/punctuation, so a real ဝ word is never eaten.
    while True:
        fixed = _sub(r"(?<=[\d,])ဝ(?=ဝ|[\s။,]|$)", "0", text)
        if fixed == text:
            break
        text = fixed
    # Legacy visual-order writing (old blogs/Zawgyi-era): medial typed
    # before its consonant, e.g. ြမန်မာ for မြန်မာ. In Unicode the medial
    # always follows the consonant, so a leading medial is always legacy.
    # Only word-initially: in ကျပ် the medial legitimately follows က and
    # precedes the coda ပ, and must never swap.
    text = _sub(r"(?<![\u1000-\u109f])([\u103b\u103c])([\u1000-\u1021])",
                   r"\2\1", text)
    for variant, standard in sorted(SPELLING_VARIANTS.items(), key=lambda kv: -len(kv[0])):
        if variant != standard:
            text = text.replace(variant, standard)
    # Foreign scripts in parentheses (Thingyan article: Thai สงกรานต์,
    # Lao ປີໃໝ່, Khmer, CJK, Hangul, Devanagari) cannot be spoken by a
    # Burmese-only voice; the Burmese transliteration beside them is
    # the spoken form, so the foreign glyphs are dropped in voice only.
    text = _sub(
        r"[\u0400-\u04ff\u0590-\u05ff\u0600-\u06ff\u0900-\u097f"
        r"\u0e00-\u0e3e\u0e40-\u0eff\u1780-\u17ff\u3040-\u30ff\u4e00-\u9fff"
        r"\uac00-\ud7af]+", " ", text)
    # Markdown emphasis asterisks around Burmese are layout, never
    # speech; a USSD *123# keeps its stars for the rule below.
    text = _sub(r"(?<=[\u1000-\u109f])\*+|\*+(?=[\u1000-\u109f])",
                  "", text)
    # Double/triple hyphen is a typed dash pause (အော်--- ဒီလိုလား).
    text = _sub(r"\s*--+\s*", "၊ ", text)
    # Zero-width joiners/spaces (ဒဿမ​မြောက်) are layout, not speech.
    text = _sub(r"[\u200b\u200c\u200d\ufeff]", "", text)
    # Chat elongation (ကောင်းးး, အရမ်းး, အေးးဆေး): a doubled visarga is
    # emphasis typing, never spelling. Repeated !/? collapse to one.
    text = _sub(r"း{2,}", "း", text)
    text = _sub(r"([!?])[!?]+", r"\1", text)
    # Chat future spelling glued to the verb (စားမာလား, ဘယ်သွားမာလဲ):
    # မာ for မှာ. Spaced "မာ လား" (is it hard?) is never touched.
    text = _sub(r"(?<=[\u1000-\u109f])မာလား", "မှာလား", text)
    text = _sub(r"(?<=[\u1000-\u109f])မာလဲ", "မှာလဲ", text)
    # Chat future မယ် shortened to မေ glued to common verbs
    # (သွားမေ, လာမေ, စားမေ); a standalone မေ (name/month) is safe.
    text = _sub(
        r"(သွား|လာ|စား|လုပ်|ပြော|နေ|အိပ်|ဝယ်|ကြည့်|ပြန်|ရောက်)မေ"
        r"(?=\s|$|[။!?])", r"\1မယ်", text)
    # Chat question လား shortened to လာ at sentence end
    # (ဟုတ်လာ, နေကောင်းလာ); verb လာ "come" is never touched.
    text = _sub(r"(ဟုတ်|နေကောင်း|တကယ်|သိ)လာ(?=\?|\s*$)",
                  r"\1လား", text)
    # Standalone chat သိဘူး drops the မ of မသိဘူး (don't know).
    text = _sub(r"(?<!\S)သိဘူး(?!\S)", "မသိဘူး", text)
    # List bullets are layout (Yangon infobox: • မြို့ပေါ်).
    text = _sub(r"[•·▪◦]", " ", text)
    # ISO datetime 2026-12-14T07:30:00 is a date plus a clock time,
    # never a range/minus chain.
    def _iso_dt(m: re.Match) -> str:
        date = _date_words(int(m.group(1)), int(m.group(2)), int(m.group(3)))
        if date is None:
            return m.group(0)
        hour, minute = int(m.group(4)), int(m.group(5))
        if minute == 0:
            when = f"{number_to_burmese(hour)}နာရီ"
        elif minute == 30:
            when = f"{number_to_burmese(hour)}နာရီခွဲ"
        else:
            when = (f"{number_to_burmese(hour)}နာရီ "
                    f"{number_to_burmese(minute)}မိနစ်")
        return date + " " + when
    text = _sub(r"\b(\d{4})-(\d{1,2})-(\d{1,2})[T ](\d{1,2}):(\d{2})"
                  r"(?::\d{2})?(?:Z|[+-]\d{2}:?\d{2})?\b", _iso_dt, text)
    # Digit hyphenated to a Burmese unit word (Yangon article: ၂၁-မိုင်)
    # is one phrase, not a minus.
    text = _sub(r"(\d)-(?=[\u1000-\u109f])", r"\1 ", text)
    # Titles and small abbreviations before the domain rule eats dots.
    for abbr, word in [(r"\bDr\.(?=\s)", "ဒေါက်တာ"),
                       (r"\bMr\.(?=\s)", "မစ္စတာ"),
                       (r"\bMrs\.(?=\s)", "မစ္စစ်"),
                       (r"\bMs\.(?=\s)", "မစ်"),
                       (r"\bProf\.(?=\s)", "ပရော်ဖက်ဆာ"),
                       (r"\bext\.?(?=\s*\d)", "လိုင်းခွဲ"),
                       (r"\bextension(?=\s*\d)", "လိုင်းခွဲ"),
                       (r"\betc\.(?=\s|$)", "စသည်ဖြင့်"), (r"\betc\b", "စသည်ဖြင့်"),
                       (r"\bvs\.(?=\s|$)", "နှင့်"), (r"\bvs\b", "နှင့်"),
                       (r"\bp\.a\.", "တစ်နှစ်လျှင်"),
                       (r"\bapprox\.?(?=\s*\d)", "ခန့်မှန်း"),
                       # Lowercase min/max before a number only: the
                       # name "Min" is never a minimum.
                       (r"\bmin(?=\s*\d)", "အနည်းဆုံး"),
                       (r"\bmax(?=\s*\d)", "အများဆုံး")]:
        text = _sub(abbr, word, text)
    # Everyday loanwords Burmese narration says in Burmese sounds.
    # The email guard keeps addresses/domains (a@gmail.com, email.com)
    # for the အက်/ဒေါ့ rules below.
    text = _sub(r"(?<![\w@.-])e-?mail(?![\w@.-])", "အီးမေးလ်", text,
                  flags=re.I)
    text = _sub(r"\bWi-?Fi\b", "ဝိုင်ဖိုင်", text, flags=re.I)
    # "hswan ok" is the alms bowl ဆွမ်းအုပ် (round 38), never
    # ဆွမ်း + အိုကေ: claim it before the bare ok rule below.
    text = _sub(r"\bhswan ok\b", "ဆွမ်းအုပ်", text, flags=re.I)
    text = _sub(r"\bOK\b", "အိုကေ", text)
    text = _sub(r"(?<![A-Za-z])ok(?![A-Za-z])", "အိုကေ", text)
    # e- prefix (e-ASEAN, e-book): spoken အီး, hyphen is layout.
    text = _sub(r"\be-(?=[A-Za-z])", "အီး ", text)
    # Version label v1.2.3: the v is ဗားရှင်း, never dropped silently;
    # V8 (no dot) is an engine, not a version.
    text = _sub(r"\bv(?=\d+\.\d)", "ဗားရှင်း ", text, flags=re.I)
    # Roman numerals after a label word (Chapter IV, အခန်း IV,
    # World War II): spoken as the number. Uppercase only, so the
    # pronoun "I" and letter names are safe.
    _roman_cap = {"I": 1, "II": 2, "III": 3, "IV": 4, "V": 5, "VI": 6,
                  "VII": 7, "VIII": 8, "IX": 9, "X": 10, "XI": 11,
                  "XII": 12, "XIII": 13, "XIV": 14, "XV": 15, "XVI": 16,
                  "XVII": 17, "XVIII": 18, "XIX": 19, "XX": 20}
    text = _sub(
        r"\b(Chapter|Part|Section|Volume|Book|War|အခန်း|အပိုင်း|အတွဲ|ကမ္ဘာစစ်)"
        r"\s+(X{0,2}(?:IX|IV|V?I{0,3}))\b",
        # Chapter is အခန်း, matching the Chapter+digit rule below.
        lambda m: (("အခန်း" if m.group(1) == "Chapter" else m.group(1))
                   + " " + number_to_burmese(_roman_cap[m.group(2)]))
        if m.group(2) in _roman_cap else m.group(0), text)
    # Well-known acronyms Burmese narration says as words, never spelled
    # out letter by letter. Uppercase only: "who" the pronoun is safe.
    for acro, word in [("UNESCO", "ယူနက်စကို"), ("UNICEF", "ယူနီဆက်"),
                       ("ASEAN", "အာဆီယံ"), ("FIFA", "ဖီဖာ"),
                       ("WHO", "ဒဗလျူအိပ်ချ်အို"), ("UN", "ကုလသမဂ္ဂ"),
                       ("GDP", "ဂျီဒီပီ"), ("ICT", "အိုင်စီတီ"),
                       ("HDI", "အိပ်ချ်ဒီအိုင်"), ("USB", "ယူအက်စ်ဘီ"),
                       ("HDMI", "အိတ်ချ်ဒီအမ်အိုင်"), ("LTE", "အယ်လ်တီအီး"),
                       ("COVID", "ကိုဗစ်"), ("IP", "အိုင်ပီ"), ("BMI", "ဘီအမ်အိုင်"),
                       ("MSG", "အမ်အက်စ်ဂျီ")]:
        text = _sub(rf"\b{acro}\b", word, text)
    # Everyday brand names Burmese narration says in Burmese sounds
    # (voice only; screen keeps the brand spelling). Whole words only.
    for brand, word in [("Facebook", "ဖေ့စ်ဘွတ်"), ("YouTube", "ယူကျူ့"),
                        ("TikTok", "တိက်တော့"), ("Google", "ဂူဂဲလ်"),
                        ("ChatGPT", "ချက်ဂျီပီတီ"), ("iPhone", "အိုင်ဖုန်း"),
                        ("Samsung", "ဆမ်ဆောင်း"), ("Galaxy", "ဂလက်ဆီ"),
                        ("Windows", "ဝင်းဒိုး"), ("Android", "အန်းဒရွိုက်"),
                        ("Telegram", "တယ်လီဂရမ်"), ("Viber", "ဗိုက်ဘာ"),
                        ("Messenger", "မက်ဆင်ဂျာ"),
                        ("Instagram", "အင်စတာဂရမ်"),
                        ("WhatsApp", "ဝပ်စ်အက်ပ်"), ("Netflix", "နက်ဖလစ်"),
                        ("Spotify", "စပေါ့တီဖိုင်း"), ("Xbox", "အိတ်စ်ဘောက်စ်"),
                        ("PlayStation", "ပလေးစတေရှင်"),
                        ("Microsoft", "မိုက်ခရိုဆော့ဖ်"),
                        ("Huawei", "ဟွာဝေး"), ("Xiaomi", "ရှောင်မီ")]:
        text = _sub(rf"\b{brand}\b", word, text, flags=re.I)
    text = _sub(r"\bPro Max\b", "ပရို မက်စ်", text, flags=re.I)
    # Kitchen loanwords (food round): spoken Burmese, voice only.
    for loan, word in [("rice cooker", "ထမင်းပေါင်းအိုး"),
                       ("air fryer", "အဲယားဖရိုင်ယာ"),
                       ("microwave", "မိုက်ခရိုဝေ့ဖ်"),
                       ("instant noodles", "အင်စတန့် ခေါက်ဆွဲ")]:
        text = _sub(rf"\b{loan}\b", word, text, flags=re.I)
    # Geography labels/names (Ayeyarwady article infobox + lead):
    # spoken Burmese, voice only. "delta" alone can be a brand or a
    # Greek letter, so it converts only as river delta / delta ဒေသ.
    for loan, word in [("Irrawaddy River basin", "ဧရာဝတီမြစ်ဝှမ်း"),
                       ("Irrawaddy basin", "ဧရာဝတီမြစ်ဝှမ်း"),
                       ("Ayeyarwady basin", "ဧရာဝတီမြစ်ဝှမ်း"),
                       ("Irrawaddy delta", "ဧရာဝတီ မြစ်ဝကျွန်းပေါ်"),
                       ("Ayeyarwady delta", "ဧရာဝတီ မြစ်ဝကျွန်းပေါ်"),
                       ("Ayeyarwady", "ဧရာဝတီ"),
                       ("Irrawaddy", "အီရာဝဒီ"),
                       ("river basin", "မြစ်ဝှမ်း"),
                       ("secondary source", "ဒုတိယရင်းမြစ်"),
                       ("tributaries", "မြစ်လက်တက်များ"),
                       ("tributary", "မြစ်လက်တက်"),
                       ("confluence", "မြစ်ဆုံ"),
                       ("upstream", "မြစ်အထက်ပိုင်း"),
                       ("downstream", "မြစ်အောက်ပိုင်း"),
                       ("river delta", "မြစ်ဝကျွန်းပေါ်"),
                       ("latitude", "လတ္တီတွဒ်"),
                       ("longitude", "လောင်ဂျီတွဒ်")]:
        text = _sub(rf"\b{loan}\b", word, text, flags=re.I)
    text = _sub(r"\bdelta(?=\s*ဒေသ)", "မြစ်ဝကျွန်းပေါ်", text,
                  flags=re.I)
    # Thanaka / cosmetics labels (round 18, သနပ်ခါး article):
    # heritage-list phrases, scientific names and pack labels spoken
    # in Burmese, voice only. Long phrases first so the single-word
    # Thanaka rule cannot eat them piecemeal.
    for loan, word in [
            ("Practice of Thanakha culture in Myanmar",
             "မြန်မာ့သနပ်ခါး ယဉ်ကျေးမှုဓလေ့"),
            ("Representative List of the Intangible Cultural "
             "Heritage of Humanity",
             "လူသားမျိုးနွယ်၏ ဒြပ်မဲ့ယဉ်ကျေးမှုအမွေအနှစ် "
             "ကိုယ်စားပြုစာရင်း"),
            ("Intangible Cultural Heritage",
             "ဒြပ်မဲ့ယဉ်ကျေးမှုအမွေအနှစ်"),
            ("Hesperethusa crenulata", "ဟက်စ်ပီရူသူဆာ ခရီနူလာတာ"),
            ("Naringi crenulata", "နာရင်ဂီ ခရီနူလာတာ"),
            ("Limonia acidissima", "လီမိုနီယာ အက်ဆစ်ဒီဆီမာ"),
            ("UV absorption", "ခရမ်းလွန်ရောင်ခြည် စုပ်ယူမှု"),
            ("for external use only", "အပြင်ပိုင်းအသုံးပြုရန်သာ"),
            ("keep out of reach of children",
             "ကလေးများ လက်လှမ်းမမီသောနေရာတွင် ထားပါ"),
            ("made in Myanmar", "မြန်မာနိုင်ငံတွင် ထုတ်လုပ်သည်"),
            ("expiry date", "သက်တမ်းကုန်ရက်"),
            ("best before", "သက်တမ်းကုန်ရက်"),
            ("combination skin", "ပေါင်းစပ်အသားအရေ"),
            ("sensitive skin", "ထိခိုက်လွယ်အသားအရေ"),
            ("oily skin", "အဆီပြန်အသားအရေ"),
            ("dry skin", "ခြောက်သွေ့အသားအရေ"),
            ("skin type", "အသားအရေအမျိုးအစား"),
            ("Thanakha", "သနပ်ခါး"), ("Thanaka", "သနပ်ခါး"),
            ("Rutaceae", "ရူတေးစီအီး"), ("Synonym", "အခြားအမည်"),
            ("coumarin", "ကူမာရင်"), ("marmesin", "မာမီဆင်"),
            ("antioxidant", "ဓာတ်တိုးဆန့်ကျင်"),
            ("sunscreen", "နေရောင်ကာခရင်မ်"),
            ("moisturizer", "အစိုဓာတ်ထိန်းခရင်မ်"),
            ("moisturiser", "အစိုဓာတ်ထိန်းခရင်မ်"),
            ("serum", "စီရမ်"), ("toner", "တိုနာ"),
            ("cleanser", "မျက်နှာသစ်ဆေး"), ("acne", "ဝက်ခြံ"),
            ("ingredients", "ပါဝင်ပစ္စည်းများ")]:
        text = _sub(rf"\b{re.escape(loan)}\b", word, text, flags=re.I)
    text = _sub(r"\bnet\s+wt\.?(?=\s*\d)", "အသားတင်အလေးချိန်", text,
                  flags=re.I)
    # SPF / PA+++ pack grades: the plus signs are spoken, never glyphs.
    text = _sub(r"\bSPF\b", "အက်စ်ပီအက်ဖ်", text)
    text = _sub(r"\bPA(\+{1,4})",
                  lambda m: "ပီအေ" + " အပေါင်း" * len(m.group(1)), text)
    # Batch number is a label, digit by digit, never a quantity.
    text = _sub(r"\bbatch\s+no\.?\s*(\d+)\b",
                  lambda m: ("အသုတ်နံပါတ် " + " ".join(
                      _DIGIT_WORDS[int(d)] for d in m.group(1))),
                  text, flags=re.I)
    # Use-within period on a pack: use within 12 months.
    text = _sub(r"\buse within\s+(\d+)\s+months?\b",
                  lambda m: (number_to_burmese(int(m.group(1)))
                             + " လအတွင်း သုံးပါ"), text, flags=re.I)
    # Hkakabo Razi labels (round 52, Burmese Wikipedia
    # mountain list + English Wikipedia "Hkakabo Razi",
    # CC BY-SA): spoken Burmese, voice only. Before Pyu
    # block so compounds win over bare Kachin / Asia.
    for loan, word in [
            ("highest mountain in Southeast Asia",
             "အရှေ့တောင်အာရှတွင် အမြင့်ဆုံးတောင်"),
            ("highest peak in Southeast Asia",
             "အရှေ့တောင်အာရှတွင် အမြင့်ဆုံးတောင်ထိပ်"),
            ("Myanmar's highest mountain",
             "မြန်မာနိုင်ငံ၏ အမြင့်ဆုံးတောင်"),
            ("Myanmar's highest peak",
             "မြန်မာနိုင်ငံ၏ အမြင့်ဆုံးတောင်ထိပ်"),
            ("Hkakabo Razi National Park",
             "ခါကာဘိုရာဇီအမျိုးသားဥယျာဉ်"),
            ("Khakaborazi National Park",
             "ခါကာဘိုရာဇီအမျိုးသားဥယျာဉ်"),
            ("Hkakabo Razi Landscape",
             "ခါကာဘိုရာဇီရှုခင်းဒေသ"),
            ("Greater Himalayan mountain system",
             "ဟိမဝန္တာတောင်တန်းစနစ်ကြီး"),
            ("Greater Himalayas", "ဟိမဝန္တာတောင်တန်းကြီး"),
            ("Greater Himalaya", "ဟိမဝန္တာတောင်တန်းကြီး"),
            ("Burmese Himalayas", "မြန်မာ့ဟိမဝန္တာ"),
            ("Frank Kingdon-Ward", "ဖရန့်ကင်းဒန်ဝါဒ်"),
            ("Kingdon-Ward", "ကင်းဒန်ဝါဒ်"),
            ("Takashi Ozaki", "တကာရှိအိုဇာကီ"),
            ("Nyima Gyaltsen", "ညီမာဂျယ်လ်ဆင်"),
            ("Nyama Gyaltsen", "ညီမာဂျယ်လ်ဆင်"),
            ("Putao District", "ပူတာအိုခရိုင်"),
            ("Nogmung Township", "နောင်မွန်းမြို့နယ်"),
            ("Naungmun Township", "နောင်မွန်းမြို့နယ်"),
            ("Kachin State", "ကချင်ပြည်နယ်"),
            ("Southeast Asia", "အရှေ့တောင်အာရှ"),
            ("South East Asia", "အရှေ့တောင်အာရှ"),
            ("first ascent", "ပထမဆုံးတက်ရောက်မှု"),
            ("Hkakabo Razi", "ခါကာဘိုရာဇီ"),
            ("Hkakbo Razi", "ခါကာဘိုရာဇီ"),
            ("Khakaborazi", "ခါကာဘိုရာဇီ"),
            ("Gamlang Razi", "ဂမ်လန်ရာဇီ"),
            ("Dindaw Razi", "ဒင်းဒေါရာဇီ"),
            ("Nat Ma Taung", "နတ်မတောင်"),
            ("Mount Victoria", "နတ်မတောင်"),
            ("Saramati", "စာရာမေတိ"),
            ("Zwegabin", "ဇွဲကပင်"),
            ("Himalayas", "ဟိမဝန္တာတောင်တန်း"),
            ("Himalaya", "ဟိမဝန္တာ"),
            ("Nogmung", "နောင်မွန်း"),
            ("Naungmun", "နောင်မွန်း"),
            ("Putao", "ပူတာအို")]:
        text = _sub(rf"\b{re.escape(loan)}\b", word, text, flags=re.I)
    # Pyu ancient cities labels (round 51, Burmese
    # Wikipedia + UNESCO/English sources CC BY-SA):
    # spoken Burmese, voice only. Before Mrauk U block
    # so compounds win over bare Pyay / Bagan rules.
    for loan, word in [
            ("Myanmar's first World Heritage site",
             "မြန်မာနိုင်ငံ၏ ပထမဆုံး ကမ္ဘာ့အမွေအနှစ်နေရာ"),
            ("Myanmar's first World Heritage Site",
             "မြန်မာနိုင်ငံ၏ ပထမဆုံး ကမ္ဘာ့အမွေအနှစ်နေရာ"),
            ("Pyu Ancient Cities", "ပျူမြို့ဟောင်းများ"),
            ("Pyu ancient cities", "ပျူမြို့ဟောင်းများ"),
            ("ancient Pyu cities", "ပျူမြို့ဟောင်းများ"),
            ("World Heritage Site", "ကမ္ဘာ့အမွေအနှစ်နေရာ"),
            ("World Heritage site", "ကမ္ဘာ့အမွေအနှစ်နေရာ"),
            ("World Heritage List", "ကမ္ဘာ့အမွေအနှစ်စာရင်း"),
            ("Sri Ksetra Archaeological Museum",
             "သရေခေတ္တရာရှေးဟောင်းသုတေသနပြတိုက်"),
            ("Bawbawgyi Stupa", "ဘောဘောကြီးစေတီ"),
            ("Bawbawgyi Pagoda", "ဘောဘောကြီးစေတီ"),
            ("Payagyi Stupa", "ဘုရားကြီးစေတီ"),
            ("Payama Stupa", "ဘုရားမာစေတီ"),
            ("city of Vishnu", "ဗိဿနိုးမြို့"),
            ("Vishnu City", "ဗိဿနိုးမြို့"),
            ("Field of Good Fortune", "သရေခေတ္တရာ"),
            ("Noble Field", "သရေခေတ္တရာ"),
            ("Pyu kingdoms", "ပျူဘုရင့်နိုင်ငံများ"),
            ("Pyu kingdom", "ပျူဘုရင့်နိုင်ငံ"),
            ("Pyu city-states", "ပျူမြို့ပြနိုင်ငံများ"),
            ("Pyu city-state", "ပျူမြို့ပြနိုင်ငံ"),
            ("Pyu people", "ပျူလူမျိုးများ"),
            ("Pyu civilisation", "ပျူယဉ်ကျေးမှု"),
            ("Pyu civilization", "ပျူယဉ်ကျေးမှု"),
            ("Irrawaddy basin", "ဧရာဝတီမြစ်ဝှမ်း"),
            ("Ayeyarwady basin", "ဧရာဝတီမြစ်ဝှမ်း"),
            ("Irrawaddy River basin", "ဧရာဝတီမြစ်ဝှမ်း"),
            ("dry zone", "အပူပိုင်းခြောက်သွေ့ဇုန်"),
            ("palace citadel", "နန်းတော်ဝင်း"),
            ("palace citadels", "နန်းတော်ဝင်းများ"),
            ("burial grounds", "သင်္ချိုင်းမြေများ"),
            ("water management", "ရေစီမံခန့်ခွဲမှု"),
            ("cylindrical stupa", "ဆလင်ဒါပုံစေတီ"),
            ("brick stupa", "အုတ်စေတီ"),
            ("brick stupas", "အုတ်စေတီများ"),
            ("votive tablets", "ဆုတောင်းပြားများ"),
            ("votive tablet", "ဆုတောင်းပြား"),
            ("Thayekhittaya", "သရေခေတ္တရာ"),
            ("Sri Ksetra", "သရေခေတ္တရာ"),
            ("Beikthano", "ဗိဿနိုး"),
            ("Halingyi", "ဟန်လင်း"),
            ("Halin", "ဟန်လင်း"),
            ("Bawbawgyi", "ဘောဘောကြီး"),
            ("Payagyi", "ဘုရားကြီး"),
            ("Payama", "ဘုရားမာ"),
            ("Hmawza", "မှော်ဇာ"),
            ("Khin Ba", "ခင်ဘ"),
            ("Pan Htwar", "ပန်ထွာ"),
            ("Taungdwingyi", "တောင်တွင်းကြီး"),
            ("Pyay", "ပြည်"),
            ("Prome", "ပြည်"),
            ("Pyu", "ပျူ")]:
        text = _sub(rf"\b{re.escape(loan)}\b", word, text, flags=re.I)
    # Mrauk U labels (round 50, Rakhine Wikipedia
    # "မြောက်ဦးမြို့" + English Wikipedia "Mrauk U" /
    # "Shite-thaung Temple"): spoken Burmese, voice only.
    # Before the Mount Popa block and the weekday rules
    # so "Min Saw Mon" is မင်းစောမွန်, never တနင်္လာနေ့,
    # and compounds win over bare Arakan / Bagan.
    for loan, word in [
            ("Temple of 80,000 Buddha Images",
             "ရှစ်သောင်းပုထိုးတော်ကြီး"),
            ("Temple of 80,000 Images",
             "ရှစ်သောင်းပုထိုးတော်ကြီး"),
            ("Temple of 90,000 Buddha Images",
             "ကိုးသောင်းပုထိုးတော်ကြီး"),
            ("Temple of 90,000 Images",
             "ကိုးသောင်းပုထိုးတော်ကြီး"),
            ("Kingdom of Mrauk U", "မြောက်ဦးဘုရင့်နိုင်ငံတော်"),
            ("Mrauk U Kingdom", "မြောက်ဦးဘုရင့်နိုင်ငံတော်"),
            ("Mrauk-U Kingdom", "မြောက်ဦးဘုရင့်နိုင်ငံတော်"),
            ("Kingdom of Arakan", "ရခိုင်ဘုရင့်နိုင်ငံတော်"),
            ("Arakan Kingdom", "ရခိုင်ဘုရင့်နိုင်ငံတော်"),
            ("Shite-thaung Temple", "ရှစ်သောင်းဘုရား"),
            ("Shitthaung Temple", "ရှစ်သောင်းဘုရား"),
            ("Shaitthaung Temple", "ရှစ်သောင်းဘုရား"),
            ("Shite Thaung Temple", "ရှစ်သောင်းဘုရား"),
            ("Htukkanthein Temple", "ထုက္ကန်သိမ်ပုထိုးတော်ကြီး"),
            ("Htukkan Ordination Hall", "ထုက္ကန်သိမ်ပုထိုးတော်ကြီး"),
            ("Dukkanthein Temple", "ထုက္ကန်သိမ်ပုထိုးတော်ကြီး"),
            ("Koe-thaung Temple", "ကိုးသောင်းပုထိုးတော်ကြီး"),
            ("Koethaung Temple", "ကိုးသောင်းပုထိုးတော်ကြီး"),
            ("Andaw-thein Ordination Hall", "အံတော်သိမ်ဘုရား"),
            ("Andaw-thein Temple", "အံတော်သိမ်ဘုရား"),
            ("Andaw Thein Temple", "အံတော်သိမ်ဘုရား"),
            ("Le-myet-hna Temple", "လေးမျက်နှာဘုရား"),
            ("Lemyethna Temple", "လေးမျက်နှာဘုရား"),
            ("Mingala Man Aung Pagoda", "မင်္ဂလာမာန်အောင်စေတီ"),
            ("Ratana Man Aung Pagoda", "ရတနာမာန်အောင်စေတီ"),
            ("Sakya Man Aung Pagoda", "သကျမာန်အောင်စေတီ"),
            ("Lawka Man Aung Pagoda", "လောကမာန်အောင်စေတီ"),
            ("Zina Man Aung Pagoda", "ဇိနမာန်အောင်စေတီ"),
            ("Ratanabon Pagoda", "ရတနာပုံစေတီ"),
            ("Sanda Muni Temple", "စန္ဒမုနိပုထိုး"),
            ("Shindhikhan Mosque", "ရှင်ဒီခန်ဗလီ"),
            ("Five Man Pagodas", "မာန်ငါးဆူစေတီများ"),
            ("Temple of Victory", "ရှစ်သောင်းပုထိုးတော်ကြီး"),
            ("second only to Bagan", "ပုဂံပြီးလျှင် ဒုတိယအများဆုံး"),
            ("Bay of Bengal", "ဘင်္ဂလားပင်လယ်အော်"),
            ("Kaladan River", "ကုလားတန်မြစ်"),
            ("Rakhine Yoma", "ရခိုင်ရိုးမ"),
            ("Arakan Army", "အာရက္ခတပ်တော်"),
            ("King Min Saw Mon", "မင်းစောမွန်"),
            ("Min Saw Mon", "မင်းစောမွန်"),
            ("King Min Bin", "မင်းဗာကြီး"),
            ("Min Ba-Gyi", "မင်းဗာကြီး"),
            ("Min Phalaung", "မင်းဖလောင်း"),
            ("Min Razagyi", "မင်းရာဇာကြီး"),
            ("Buddha images", "ဗုဒ္ဓဆင်းတုတော်များ"),
            ("Buddha image", "ဗုဒ္ဓဆင်းတုတော်"),
            ("Shite-thaung", "ရှစ်သောင်း"),
            ("Shitthaung", "ရှစ်သောင်း"),
            ("Shaitthaung", "ရှစ်သောင်း"),
            ("Htukkanthein", "ထုက္ကန်သိမ်"),
            ("Koe-thaung", "ကိုးသောင်း"),
            ("Andaw-thein", "အံတော်သိမ်"),
            ("Andaw Thein", "အံတော်သိမ်"),
            ("Le-myet-hna", "လေးမျက်နှာ"),
            ("Ratanabon", "ရတနာပုံ"),
            ("Mrauk U", "မြောက်ဦး"),
            ("Mrauk-U", "မြောက်ဦး"),
            ("MraukU", "မြောက်ဦး"),
            ("Myohaung", "မြောက်ဦး"),
            ("Min Bin", "မင်းဗာကြီး"),
            ("Minbin", "မင်းဗာကြီး"),
            ("Kaladan", "ကုလားတန်"),
            ("Arakanese", "ရခိုင်"),
            ("Arakan", "ရခိုင်"),
            ("Sittwe", "စစ်တွေ"),
            ("Akyab", "စစ်တွေ")]:
        text = _sub(rf"\b{re.escape(loan)}\b", word, text, flags=re.I)
    # Mount Popa labels (round 49, Burmese Wikipedia
    # "ပုပ္ပါးတောင်" + English Wikipedia "Mount Popa"):
    # spoken Burmese, voice only. Before the round-48
    # block so compounds win over bare Popa / Bagan.
    # Bare generics (mountain, volcano alone in prose)
    # stay Latin except the named compounds below.
    for loan, word in [
            ("Burma's Mount Olympus", "မြန်မာ့အိုလံပတ်စ်တောင်"),
            ("Myanmar's Mount Olympus", "မြန်မာ့အိုလံပတ်စ်တောင်"),
            ("Mount Popa National Park", "ပုပ္ပါးတောင်အမျိုးသားဥယျာဉ်"),
            ("Popa Mountain National Park", "ပုပ္ပါးတောင်အမျိုးသားဥယျာဉ်"),
            ("nat worship center", "နတ်ကိုးကွယ်မှုဗဟိုဌာန"),
            ("nat worship centre", "နတ်ကိုးကွယ်မှုဗဟိုဌာန"),
            ("southeast of Bagan", "ပုဂံမြို့၏ အရှေ့တောင်ဘက်"),
            ("south-east of Bagan", "ပုဂံမြို့၏ အရှေ့တောင်ဘက်"),
            ("Min Mahagiri nats", "မင်းမဟာဂီရိနတ်မောင်နှမ"),
            ("Mahagiri nats", "မဟာဂီရိနတ်မောင်နှမ"),
            ("Min Mahagiri", "မင်းမဟာဂီရိ"),
            ("MinMahagiri", "မင်းမဟာဂီရိ"),
            ("Mount Popa", "ပုပ္ပါးတောင်"),
            ("Mt. Popa", "ပုပ္ပါးတောင်"),
            ("Mt Popa", "ပုပ္ပါးတောင်"),
            ("Popa Mountain", "ပုပ္ပါးတောင်"),
            ("Taung Kalat", "တောင်ကလပ်"),
            ("Taung Ma-gyi", "တောင်မကြီး"),
            ("Taung Magyi", "တောင်မကြီး"),
            ("Popa Medaw", "ပုပ္ပါးမယ်တော်"),
            ("Me Wunna", "မယ်ဝဏ္ဏ"),
            ("Popa langur", "ပုပ္ပါးမျောက်လွှဲကျော်"),
            ("dormant volcano", "မီးတောင်ဟောင်း"),
            ("stratovolcano", "အလွှာလိုက်မီးတောင်"),
            ("Kyaukpadaung", "ကျောက်ပန်းတောင်း"),
            ("sagawa tree", "စံကားပင်"),
            ("sagawa flower", "စံကားပန်း"),
            ("Byatta", "ဗျတ္တ"),
            ("Bagan", "ပုဂံ"),
            ("Popa", "ပုပ္ပါး"),
            ("steps", "လှေကားထစ်")]:
        text = _sub(rf"\b{re.escape(loan)}\b", word, text, flags=re.I)
    # Htamane / Tabodwe labels (round 48, Burmese
    # Wikipedia "ထမနဲပွဲ" + English Wikipedia "List of
    # Burmese traditional festivals"): spoken Burmese,
    # voice only. Before the Kathina block and the older
    # round-31 htamane block so compounds win, and before
    # the weekday rules so "Mon National Day" is မွန်,
    # never တနင်္လာနေ့. Bare generics stay Latin.
    for loan, word in [
            ("Tabodwe full moon day", "တပို့တွဲလပြည့်နေ့"),
            ("Tabodwe full moon", "တပို့တွဲလပြည့်နေ့"),
            ("Mon National Day", "မွန်အမျိုးသားနေ့"),
            ("htamane-making contests", "ထမနဲထိုးပြိုင်ပွဲများ"),
            ("htamane-making contest", "ထမနဲထိုးပြိုင်ပွဲ"),
            ("htamane competitions", "ထမနဲထိုးပြိုင်ပွဲများ"),
            ("htamane competition", "ထမနဲထိုးပြိုင်ပွဲ"),
            ("sticky rice festival", "ထမနဲပွဲတော်"),
            ("Magha nakshatra", "မာဃနက္ခတ်"),
            ("Butea monosperma", "ပေါက်ပင်"),
            ("yagu festival", "ယာဂုပွဲ"),
            ("pauk flower", "ပေါက်ပန်း"),
            ("Aquarius", "ကုံရာသီ")]:
        text = _sub(rf"\b{re.escape(loan)}\b", word, text, flags=re.I)
    # Kathina / Tazaungmon labels (round 47, Burmese
    # Wikipedia "တန်ဆောင်မုန်းလ" + English Wikipedia
    # "Kathina"): spoken Burmese, voice only. Before the
    # Karen / Tazaungdaing / Kason blocks so compounds
    # win over bare Kathina / Tazaungmon / "Festival".
    # Bare generics stay Latin.
    for loan, word in [
            ("first waning day of Thadingyut",
             "သီတင်းကျွတ်လပြည့်ကျော်တစ်ရက်နေ့"),
            ("Kathina robe offering ceremony",
             "ကထိန်သင်္ကန်းကပ်လှူပွဲ"),
            ("Kathina robe offering",
             "ကထိန်သင်္ကန်းကပ်လှူပွဲ"),
            ("Kahtein robe offering",
             "ကထိန်သင်္ကန်းကပ်လှူပွဲ"),
            ("communal Kathina offering",
             "စုပေါင်းမဟာဘုံကထိန်"),
            ("communal Kathina", "စုပေါင်းမဟာဘုံကထိန်"),
            ("Maha Bon Kathina", "စုပေါင်းမဟာဘုံကထိန်"),
            ("Tazaungmon full moon day",
             "တန်ဆောင်မုန်းလပြည့်နေ့"),
            ("Tazaungmon full moon",
             "တန်ဆောင်မုန်းလပြည့်နေ့"),
            ("carnival of the sleeping crows",
             "ကျီးမနိုးပွဲ"),
            ("night of the thieves", "သူခိုးကြီးည"),
            ("Kathina Festival", "ကထိန်ပွဲတော်"),
            ("Kahtein Festival", "ကထိန်ပွဲတော်"),
            ("Kathein Festival", "ကထိန်ပွဲတော်"),
            ("money tree offering", "ပဒေသာပင် အလှူ"),
            ("Kahtein tree", "ပဒေသာပင်"),
            ("Kathina tree", "ပဒေသာပင်"),
            ("badaytha bin", "ပဒေသာပင်"),
            ("padaytha bin", "ပဒေသာပင်"),
            ("money tree", "ပဒေသာပင်"),
            ("Nirvana market", "နိဗ္ဗာန်ဈေး"),
            ("pansaku offering", "ပံ့သကူ အလှူ"),
            ("Krittika", "ကြတ္တိကာ"),
            ("Kathein", "ကထိန်")]:
        text = _sub(rf"\b{re.escape(loan)}\b", word, text, flags=re.I)
    # Karen New Year labels (round 46, Burmese Wikipedia
    # "ကရင်နှစ်သစ်ကူးနေ့" + English Wikipedia "Karen New
    # Year"): spoken Burmese, voice only. Before the
    # Pyatho block and the older bare "Kayin" / "New Year
    # Day" rules so compounds win (Kayin State / mohinga
    # listed here too, before bare Karen/Kayin). Bare
    # generics stay Latin.
    for loan, word in [
            ("Karen National New Year Day",
             "ကရင်အမျိုးသားနှစ်သစ်ကူးနေ့"),
            ("Kayin National New Year Day",
             "ကရင်အမျိုးသားနှစ်သစ်ကူးနေ့"),
            ("Karen New Year Festival",
             "ကရင်နှစ်သစ်ကူးပွဲတော်"),
            ("Kayin New Year Festival",
             "ကရင်နှစ်သစ်ကူးပွဲတော်"),
            ("Karen New Year Day", "ကရင်နှစ်သစ်ကူးနေ့"),
            ("Kayin New Year Day", "ကရင်နှစ်သစ်ကူးနေ့"),
            ("Karen New Year", "ကရင်နှစ်သစ်ကူး"),
            ("Kayin New Year", "ကရင်နှစ်သစ်ကူး"),
            ("Karen National Day", "ကရင်အမျိုးသားနေ့"),
            ("Karen Doe Dance Competition",
             "ကရင်ဒုံးယိမ်းအက ပြိုင်ပွဲ"),
            ("Karen Don Dance Competition",
             "ကရင်ဒုံးယိမ်းအက ပြိုင်ပွဲ"),
            ("Doe Dance Competition",
             "ဒုံးယိမ်းအက ပြိုင်ပွဲ"),
            ("Don Dance Competition",
             "ဒုံးယိမ်းအက ပြိုင်ပွဲ"),
            ("Karen Doe Dance", "ကရင်ဒုံးယိမ်းအက"),
            ("Karen Don Dance", "ကရင်ဒုံးယိမ်းအက"),
            ("Doe Dance", "ဒုံးယိမ်းအက"),
            ("Don Dance", "ဒုံးယိမ်းအက"),
            ("Karen bamboo dance", "ကရင်ဝါးညှပ်အက"),
            ("bamboo dance", "ဝါးညှပ်အက"),
            ("Karen national flag",
             "ကရင်အမျိုးသားအလံတော်"),
            ("Karen national anthem",
             "ကရင်အမျိုးသားသီချင်း"),
            ("first waxing day of Pyatho",
             "ပြာသိုလဆန်းတစ်ရက်နေ့"),
            ("first day of Pyatho",
             "ပြာသိုလဆန်းတစ်ရက်နေ့"),
            ("Karen people", "ကရင်လူမျိုးများ"),
            ("Kayin mohinga", "ကရင်မုန့်ဟင်းခါး"),
            ("Karen mohinga", "ကရင်မုန့်ဟင်းခါး"),
            ("Kayin State", "ကရင်ပြည်နယ်"),
            ("Karen State", "ကရင်ပြည်နယ်"),
            ("Phi Bu Yaw", "ဖိဖုယော်"),
            ("Hpa-An", "ဘားအံ"),
            ("Hpa An", "ဘားအံ"),
            ("Karen", "ကရင်"),
            ("Kayin", "ကရင်")]:
        text = _sub(rf"\b{re.escape(loan)}\b", word, text, flags=re.I)
    # Pyatho cavalry / Ananda / Manaw labels (round 45,
    # Burmese Wikipedia "မြင်းခင်းသဘင်" +
    # "အာနန္ဒာဘုရား", English Wikipedia festival
    # lists): spoken Burmese, voice only. Before the
    # Nayon block and the older bare month / "Festival"
    # rules so compounds win. Also closes the last
    # full-moon-of-month gaps (Tagu / Nadaw / Pyatho
    # left "of" Latin, Tabodwe split). Bare generics
    # stay Latin.
    for loan, word in [
            ("Pyatho Cavalry Festival",
             "ပြာသိုလ မြင်းခင်းသဘင်ပွဲတော်"),
            ("Cavalry Festival", "မြင်းခင်းသဘင်ပွဲတော်"),
            ("Horse Festival", "မြင်းခင်းသဘင်ပွဲတော်"),
            ("Ananda Temple Festival",
             "အာနန္ဒာဘုရားပွဲတော်"),
            ("Ananda Pagoda Festival",
             "အာနန္ဒာဘုရားပွဲတော်"),
            ("Kachin Manaw Festival", "ကချင်မနောပွဲတော်"),
            ("Kachin Manau Festival", "ကချင်မနောပွဲတော်"),
            ("Manaw Festival", "မနောပွဲတော်"),
            ("Manau Festival", "မနောပွဲတော်"),
            ("Kachin New Year", "ကချင်နှစ်သစ်ကူး"),
            # Before bare "Kachin" so the older longyi
            # compound stays joined (ကချင်လုံချည်).
            ("Kachin longyi", "ကချင်လုံချည်"),
            ("Full Moon Day of Pyatho", "ပြာသိုလပြည့်နေ့"),
            ("full moon day of Pyatho", "ပြာသိုလပြည့်နေ့"),
            ("full moon of Pyatho", "ပြာသိုလပြည့်နေ့"),
            ("Full Moon Day of Tagu", "တန်ခူးလပြည့်နေ့"),
            ("full moon day of Tagu", "တန်ခူးလပြည့်နေ့"),
            ("full moon of Tagu", "တန်ခူးလပြည့်နေ့"),
            ("Full Moon Day of Nadaw", "နတ်တော်လပြည့်နေ့"),
            ("full moon day of Nadaw", "နတ်တော်လပြည့်နေ့"),
            ("full moon of Nadaw", "နတ်တော်လပြည့်နေ့"),
            ("Full Moon Day of Tabodwe",
             "တပို့တွဲလပြည့်နေ့"),
            ("full moon day of Tabodwe",
             "တပို့တွဲလပြည့်နေ့"),
            ("full moon of Tabodwe", "တပို့တွဲလပြည့်နေ့"),
            ("Ananda Temple", "အာနန္ဒာဘုရား"),
            ("Ananda Pagoda", "အာနန္ဒာဘုရား"),
            ("Ananda", "အာနန္ဒာ"),
            ("Kachin", "ကချင်"),
            ("Manaw", "မနော"),
            ("Manau", "မနော")]:
        text = _sub(rf"\b{re.escape(loan)}\b", word, text, flags=re.I)
    # Nayon / Tipitaka exam labels (round 44, Burmese
    # Wikipedia "စာပြန်တော်ပွဲ" + English Wikipedia
    # "Tipitakadhara Tipitakakovida Selection
    # Examinations"): spoken Burmese, voice only.
    # Before the Kason block and the older bare
    # "Tipitaka" / "Vinaya" / month rules so compounds
    # win. Bare generics stay Latin.
    for loan, word in [
            ("Tipitakadhara Tipitakakovida Selection "
             "Examinations",
             "တိပိဋကဓရ တိပိဋကကောဝိဒ ရွေးချယ်ရေး "
             "စာမေးပွဲများ"),
            ("Tipitakadhara Tipitakakovida Selection "
             "Examination",
             "တိပိဋကဓရ တိပိဋကကောဝိဒ ရွေးချယ်ရေး "
             "စာမေးပွဲ"),
            ("Tipitakadhara Dhammabhandagarika",
             "တိပိဋကဓရ ဓမ္မဘဏ္ဍာဂါရိက"),
            ("Nayon Tipitaka Festival",
             "နယုန်လ စာပြန်တော်ပွဲ"),
            ("Tipitaka Festival", "ပိဋကတ်စာပြန်ပွဲ"),
            ("Full Moon Day of Nayon", "နယုန်လပြည့်နေ့"),
            ("full moon day of Nayon", "နယုန်လပြည့်နေ့"),
            ("Mahapasana Guha Cave", "မဟာပါသာဏဂူဟာ"),
            ("Maha Pasana Cave", "မဟာပါသာဏဂူဟာ"),
            ("Mahapasana Guha", "မဟာပါသာဏဂူဟာ"),
            ("Vinaya Pitaka", "ဝိနယပိဋကတ်"),
            ("Suttanta Pitaka", "သုတ္တန်ပိဋကတ်"),
            ("Sutta Pitaka", "သုတ္တန်ပိဋကတ်"),
            ("Abhidhamma Pitaka", "အဘိဓမ္မာပိဋကတ်"),
            ("Abhidharma Pitaka", "အဘိဓမ္မာပိဋကတ်"),
            ("the Three Baskets", "ပိဋကတ်သုံးပုံ"),
            ("Pali Canon", "ပိဋကတ်တော်"),
            ("Tipitakakovida", "တိပိဋကကောဝိဒ"),
            ("Tipitakakawida", "တိပိဋကကောဝိဒ"),
            ("Tipitakadhara", "တိပိဋကဓရ"),
            ("Dhammabhandagarika", "ဓမ္မဘဏ္ဍာဂါရိက"),
            ("Dhammacariya", "ဓမ္မာစရိယ"),
            ("Pathamagyi", "ပထမကြီး"),
            ("Pathamalat", "ပထမလတ်"),
            ("Pathamange", "ပထမငယ်"),
            ("Tripitaka", "တိပိဋက"),
            ("Kaba Aye", "ကမ္ဘာအေး")]:
        text = _sub(rf"\b{re.escape(loan)}\b", word, text, flags=re.I)
    # Kason / Buddha Day labels (round 43, Burmese
    # Wikipedia "ညောင်ရေသွန်းပွဲ" + English festival
    # guides): spoken Burmese, voice only. Before the
    # Natdaw block and the round-35 Kason block so
    # compounds win over bare "Bodhi tree" / "Bo tree" /
    # "Kason" / "Buddha" / "Day" / "Festival". Bare
    # generics stay Latin.
    for loan, word in [
            ("Bodhi Tree Watering Festival",
             "ညောင်ရေသွန်းပွဲတော်"),
            ("Bo Tree Watering Festival",
             "ညောင်ရေသွန်းပွဲတော်"),
            ("Watering the Bodhi Tree festival",
             "ညောင်ရေသွန်းပွဲတော်"),
            ("Watering the Bo Tree festival",
             "ညောင်ရေသွန်းပွဲတော်"),
            ("Bo Tree Festival", "ညောင်ရေသွန်းပွဲတော်"),
            ("Bodhi Tree Festival", "ညောင်ရေသွန်းပွဲတော်"),
            ("Visakha Bucha Day", "ဗုဒ္ဓနေ့"),
            ("Buddha Purnima", "ဗုဒ္ဓနေ့"),
            ("Buddha's Birthday", "ဗုဒ္ဓနေ့"),
            ("Wesak Day", "ဗုဒ္ဓနေ့"),
            ("Wesak", "ဗုဒ္ဓနေ့"),
            ("Kason Day", "ကဆုန်လပြည့်နေ့")]:
        text = _sub(rf"\b{re.escape(loan)}\b", word, text, flags=re.I)
    # Natdaw / National Literature Day labels (round 42,
    # Burmese Wikipedia "စာဆိုတော်နေ့" + English Wikipedia
    # "National Literature Day"): spoken Burmese, voice
    # only. Before the Tabaung block so compounds win over
    # bare "Natdaw" / "Myanmar" / "Day" / "Awards". Bare
    # generics stay Latin.
    for loan, word in [
            ("Myanmar National Literature Awards",
             "အမျိုးသားစာပေဆုများ"),
            ("Myanmar National Literature Award",
             "အမျိုးသားစာပေဆု"),
            ("National Literature Awards",
             "အမျိုးသားစာပေဆုများ"),
            ("National Literature Award",
             "အမျိုးသားစာပေဆု"),
            ("Sarpay Beikman Manuscript Awards",
             "စာပေဗိမာန်စာမူဆုများ"),
            ("Sarpay Beikman Manuscript Award",
             "စာပေဗိမာန်စာမူဆု"),
            ("elderly writers homage ceremony",
             "သက်ကြီးစာဆိုတော်ပူဇော်ပွဲ"),
            ("homage ceremony for elderly writers",
             "သက်ကြီးစာဆိုတော်ပူဇော်ပွဲ"),
            ("National Literature Day", "စာဆိုတော်နေ့"),
            ("Myanmar Literature Day", "စာဆိုတော်နေ့"),
            ("National Literary Day", "စာဆိုတော်နေ့"),
            ("Sarpay Beikman", "စာပေဗိမာန်"),
            ("Literature Day", "စာဆိုတော်နေ့"),
            ("Sarso Daw Day", "စာဆိုတော်နေ့"),
            ("Sar So Daw Day", "စာဆိုတော်နေ့"),
            ("Sarsodaw Day", "စာဆိုတော်နေ့"),
            ("Natdaw festival", "နတ်တော်ပွဲတော်"),
            ("Sarso Daw", "စာဆိုတော်"),
            ("Sarsodaw", "စာဆိုတော်")]:
        text = _sub(rf"\b{re.escape(loan)}\b", word, text, flags=re.I)
    # Tabaung full moon labels (round 41, Burmese
    # Wikipedia "တပေါင်းလပြည့်နေ့" + English Wikipedia
    # "Tabaung"): spoken Burmese, voice only. Before the
    # Thadingyut block so compounds win over bare month
    # names / "Festival" / "Day". တပေါင်း speaks voiced
    # တဘောင်း, same as Burmese input (တပေါင် -> တဘောင်
    # variant); English labels must not resurrect the
    # unvoiced spelling. Alt romanisation Natdaw claimed
    # here too. Bare generics stay Latin.
    for loan, word in [
            ("Full Moon Day of Tabaung",
             "တဘောင်းလပြည့်နေ့"),
            ("Tabaung Full Moon Day",
             "တဘောင်းလပြည့်နေ့"),
            ("Full Moon of Tabaung",
             "တဘောင်းလပြည့်နေ့"),
            ("Tabaung Pagoda Festival",
             "တဘောင်းဘုရားပွဲတော်"),
            ("Shwedagon Pagoda Festival",
             "ရွှေတိဂုံဘုရားပွဲတော်"),
            ("Shwedagon festival",
             "ရွှေတိဂုံဘုရားပွဲတော်"),
            ("Alaungdaw Kathapa Festival",
             "အလောင်းတော်ကဿပဘုရားပွဲတော်"),
            ("Shwesettaw Festival",
             "ရွှေစက်တော်ဘုရားပွဲတော်"),
            ("Sand Pagoda Festival", "သဲပုံစေတီပွဲတော်"),
            ("sand pagoda festival", "သဲပုံစေတီပွဲတော်"),
            ("Full Moon Day of Natdaw", "နတ်တော်လပြည့်နေ့"),
            ("Natdaw Full Moon Day", "နတ်တော်လပြည့်နေ့"),
            ("Tabaung Festival", "တဘောင်းပွဲတော်"),
            ("Magha Puja Day", "မာဃပူဇာနေ့"),
            ("sand pagodas", "သဲပုံစေတီများ"),
            ("sand pagoda", "သဲပုံစေတီ"),
            ("Alaungdaw Kathapa", "အလောင်းတော်ကဿပ"),
            ("Magha Puja", "မာဃပူဇာ"),
            ("Natdaw", "နတ်တော်")]:
        text = _sub(rf"\b{re.escape(loan)}\b", word, text, flags=re.I)
    # Thadingyut / lighting festival labels (round 40,
    # Burmese Wikipedia "သီတင်းကျွတ်ပွဲတော်" + English
    # Wikipedia "Thadingyut festival"): spoken Burmese,
    # voice only. Before the Tawthalin block so compounds
    # win over bare month names / "Festival" / "Day".
    # Alt romanisation Thadinkyut claimed here too. Bare
    # generics stay Latin.
    for loan, word in [
            ("Full Moon Day of Thadingyut",
             "သီတင်းကျွတ်လပြည့်နေ့"),
            ("Thadingyut Full Moon Day",
             "သီတင်းကျွတ်လပြည့်နေ့"),
            ("Full Moon of Thadingyut",
             "သီတင်းကျွတ်လပြည့်နေ့"),
            ("Thadingyut Lighting Festival",
             "သီတင်းကျွတ်မီးထွန်းပွဲတော်"),
            ("Abhidhamma A Kha Daw Nay",
             "အဘိဓမ္မာအခါတော်နေ့"),
            ("Thadinkyut Festival", "သီတင်းကျွတ်ပွဲတော်"),
            ("Thadingyut eve", "သီတင်းကျွတ်အဖိတ်နေ့"),
            ("Abhidhamma Day", "အဘိဓမ္မာအခါတော်နေ့"),
            ("Pavarana Day", "ပဝါရဏာနေ့"),
            ("Nirvana markets", "နိဗ္ဗာန်ဈေးများ"),
            ("Nirvana bazaars", "နိဗ္ဗာန်ဈေးများ"),
            ("Nirvana market", "နိဗ္ဗာန်ဈေး"),
            ("Nirvana bazaar", "နိဗ္ဗာန်ဈေး"),
            ("lotus flowers", "ကြာပန်းများ"),
            ("lotus flower", "ကြာပန်း"),
            ("Thadinkyut", "သီတင်းကျွတ်"),
            ("Libra", "တူရာသီ")]:
        text = _sub(rf"\b{re.escape(loan)}\b", word, text, flags=re.I)
    # Tawthalin / regatta labels (round 39, Burmese
    # Wikipedia "လှေပြိုင်ပွဲ" + English Wikipedia "List of
    # Burmese traditional festivals"): spoken Burmese, voice
    # only. Before the Wagaung block so compounds win over
    # bare month names / "Festival". Pyi Gyi Mon claimed
    # before bare "Mon" (Monday) can eat it. Bare generics
    # stay Latin.
    for loan, word in [
            ("Full Moon Day of Tawthalin", "တော်သလင်းလပြည့်နေ့"),
            ("full moon day of Tawthalin", "တော်သလင်းလပြည့်နေ့"),
            ("Tawthalin Full Moon Day", "တော်သလင်းလပြည့်နေ့"),
            ("Full Moon of Tawthalin", "တော်သလင်းလပြည့်နေ့"),
            ("full moon of Tawthalin", "တော်သလင်းလပြည့်နေ့"),
            ("Garudhamma A Kha Daw Nay", "ဂရုဓမ္မအခါတော်နေ့"),
            ("Tawthalin Boat Racing Festival", "တော်သလင်း လှေပြိုင်ပွဲတော်"),
            ("Tawthalin Regatta Festival", "တော်သလင်း လှေပြိုင်ပွဲတော်"),
            ("Taungthaman Boe Boe Gyi Festival",
             "တောင်သမန် ဘိုးဘိုးကြီးပွဲတော်"),
            ("boat rowing competitions", "လှေလှော်ပြိုင်ပွဲများ"),
            ("boat racing competitions", "လှေပြိုင်ပွဲများ"),
            ("boat racing competition", "လှေပြိုင်ပွဲ"),
            ("boat rowing competition", "လှေလှော်ပြိုင်ပွဲ"),
            ("Phaung Daw Oo Festival", "ဖောင်တော်ဦးပွဲတော်"),
            ("PhaungdawU Festival", "ဖောင်တော်ဦးပွဲတော်"),
            ("Pyi Gyi Mon barge", "ပြည်ကြီးမွန် ဖောင်တော်"),
            ("paddy-field embankments", "ကန်သင်းများ"),
            ("paddy field embankments", "ကန်သင်းများ"),
            ("Tawthalin Nay Puzun Thay", "တော်သလင်းနေ ပုစွန်သေ"),
            ("Tawthalin Moe Kan Thin Kyo", "တော်သလင်းမိုး ကန်သင်းကျိုး"),
            ("Garudhamma Day", "ဂရုဓမ္မအခါတော်နေ့"),
            ("Regatta Festival", "လှေပြိုင်ပွဲတော်"),
            ("regatta festival", "လှေပြိုင်ပွဲတော်"),
            ("boat racing festival", "လှေပြိုင်ပွဲတော်"),
            ("Boat Racing Festival", "လှေပြိုင်ပွဲတော်"),
            ("royal regattas", "ဘုရင့်လှေပြိုင်ပွဲများ"),
            ("royal regatta", "ဘုရင့်လှေပြိုင်ပွဲ"),
            ("royal barge", "ဖောင်တော်"),
            ("Yinmar flowers", "ရင်းမာပန်းများ"),
            ("yinmar flowers", "ရင်းမာပန်းများ"),
            ("Yinmar flower", "ရင်းမာပန်း"),
            ("yinmar flower", "ရင်းမာပန်း"),
            ("freshwater prawns", "ရေချိုပုစွန်များ"),
            ("freshwater prawn", "ရေချိုပုစွန်"),
            ("Taungthaman Lake", "တောင်သမန်အင်း"),
            ("Boe Boe Gyi", "ဘိုးဘိုးကြီး"),
            ("King Thibaw", "သီပေါမင်းကြီး"),
            ("Thibaw Min", "သီပေါမင်း"),
            ("PhaungdawU", "ဖောင်တော်ဦး"),
            ("Garudhamma", "ဂရုဓမ္မ"),
            ("Yinmar", "ရင်းမာ"),
            ("Virgo", "ကန်ရာသီ"),
            ("Kanya", "ကန်ရာသီ")]:
        text = _sub(rf"\b{re.escape(loan)}\b", word, text, flags=re.I)
    # Wagaung / Metta Day labels (round 38, Myanmar Digital
    # News "Wakhaung, the month of casting lots festival" +
    # Wikipedia "List of Burmese traditional festivals"):
    # spoken Burmese, voice only. Before the Waso block so
    # compounds win over bare month names / "Sangha" / "ok".
    # Crinum amoenum is phonetic, pending native-ear
    # confirmation. Bare generics stay Latin.
    for loan, word in [
            ("Full Moon Day of Wagaung", "ဝါခေါင်လပြည့်နေ့"),
            ("Full Moon Day of Wakhaung", "ဝါခေါင်လပြည့်နေ့"),
            ("Full Moon Day of Wa Khaung", "ဝါခေါင်လပြည့်နေ့"),
            ("full moon day of Wagaung", "ဝါခေါင်လပြည့်နေ့"),
            ("Wagaung Full Moon Day", "ဝါခေါင်လပြည့်နေ့"),
            ("Wakhaung Full Moon Day", "ဝါခေါင်လပြည့်နေ့"),
            ("Full Moon of Wagaung", "ဝါခေါင်လပြည့်နေ့"),
            ("Full Moon of Wakhaung", "ဝါခေါင်လပြည့်နေ့"),
            ("full moon of Wagaung", "ဝါခေါင်လပြည့်နေ့"),
            ("Metta A Kha Daw Nay", "မေတ္တာအခါတော်နေ့"),
            ("Metta Sutta recitation", "မေတ္တာသုတ် ရွတ်ဆိုပွဲ"),
            ("Day of Loving-Kindness", "မေတ္တာနေ့"),
            ("loving-kindness day", "မေတ္တာနေ့"),
            ("Drawing Lots Festival", "စာရေးတံမဲပွဲတော်"),
            ("Casting Lots Festival", "စာရေးတံမဲပွဲတော်"),
            ("casting lots festival", "စာရေးတံမဲပွဲတော်"),
            ("lot-casting festival", "စာရေးတံမဲပွဲတော်"),
            ("Sayetanme Festival", "စာရေးတံမဲပွဲတော်"),
            ("Saraydanme Festival", "စာရေးတံမဲပွဲတော်"),
            ("Sayey Tan Pwe", "စာရေးတံမဲပွဲ"),
            ("Sayey Tan Mei", "စာရေးတံမဲပွဲ"),
            ("Sar Ye Tan Mei", "စာရေးတံမဲပွဲ"),
            ("Taungbyone Festival", "တောင်ပြုန်းပွဲတော်"),
            ("Konbaung Set Maim Yazawun",
             "ကုန်းဘောင်ဆက် မဟာရာဇဝင်တော်ကြီး"),
            ("waxing and waning moon days",
             "လဆန်း လဆုတ် ရက်များ"),
            ("Shwe Umin Sayadaw", "ရွှေဥမင်ဆရာတော်"),
            ("Nyaung Yan dynasty", "ညောင်ရမ်းခေတ်"),
            ("Weiluwun Vihara", "ဝေဠုဝန်ကျောင်းတော်"),
            ("Crinum amoenum", "ခရီနမ် အမိုနမ်"),
            ("khat-tar flowers", "ခတ္တာပန်းများ"),
            ("khat-tar flower", "ခတ္တာပန်း"),
            ("land lilies", "ခတ္တာပန်းများ"),
            ("land lily", "ခတ္တာပန်း"),
            ("tree of plenty", "ပဒေသာပင်"),
            ("King Thihathu", "သီဟသူမင်းကြီး"),
            ("King Bagyidaw", "ဘကြီးတော်မင်းကြီး"),
            ("Pinya dynasty", "ပင်းယခေတ်"),
            ("King Thalun", "သာလွန်မင်းကြီး"),
            ("village monks", "ဂါမဝါသီ ရဟန်းများ"),
            ("forest monks", "အရညဝါသီ ရဟန်းများ"),
            ("Ga ma wa thi", "ဂါမဝါသီ"),
            ("Arin nja wa thi", "အရညဝါသီ"),
            ("Metta Sutta", "မေတ္တာသုတ်"),
            ("Metta Day", "မေတ္တာနေ့"),
            ("nat festival", "နတ်ပွဲတော်"),
            ("Maha Thera", "မဟာထေရ်"),
            ("wa kyi-tauk", "ဝါးကျည်တောက်"),
            ("Sayetanme", "စာရေးတံမဲ"),
            ("Saraydanme", "စာရေးတံမဲ"),
            ("Sayey Tan", "စာရေးတံ"),
            ("Salaka-bhat", "သလာကဘတ်"),
            ("Salakabhat", "သလာကဘတ်"),
            ("Sangha-bhat", "သံဃာဘတ်"),
            ("Uddesa-bhat", "ဥဒ္ဒေသဘတ်"),
            ("Nimantana-bhat", "နိမန္တနဘတ်"),
            ("Pakkhika-bhat", "ပက္ခိကဘတ်"),
            ("Uposathika-bhat", "ဥပေါသထိကဘတ်"),
            ("Patipadika-bhat", "ပါဋိပဒိကဘတ်"),
            ("Bhattuddesaka", "ဘတ္တုဒ္ဒေသက"),
            ("Padeithabin", "ပဒေသာပင်"),
            ("Padei-thabin", "ပဒေသာပင်"),
            ("Padei thabin", "ပဒေသာပင်"),
            ("Taungbyone", "တောင်ပြုန်း"),
            ("Anathapindika", "အနာထပိဏ်"),
            ("Culavapali", "စူဠဝါပါဠိ"),
            ("Culava-pali", "စူဠဝါပါဠိ"),
            ("Nyaung Yan", "ညောင်ရမ်း"),
            ("Jetavana", "ဇေတဝန်"),
            ("Weiluwun", "ဝေဠုဝန်"),
            ("Yazagyoe", "ရာဇဂြိုဟ်"),
            ("Yazagyo", "ရာဇဂြိုဟ်"),
            ("Thihathu", "သီဟသူ"),
            ("Thalun", "သာလွန်"),
            ("waxing moon", "လဆန်း"),
            ("waning moon", "လဆုတ်"),
            ("waxing day", "လဆန်းရက်"),
            ("waning day", "လဆုတ်ရက်"),
            ("Nan Kala", "နံကာလ"),
            ("Hpou Sha", "ဖုဿ"),
            ("Tharawun", "သရဝဏ်"),
            ("khat-tar", "ခတ္တာ"),
            ("Wakhaung", "ဝါခေါင်"),
            ("Walchaung", "ဝါခေါင်"),
            ("Wa Khaung", "ဝါခေါင်"),
            ("Simha", "သိဟ်"),
            ("hswan", "ဆွမ်း"),
            ("Metta", "မေတ္တာ")]:
        text = _sub(rf"\b{re.escape(loan)}\b", word, text, flags=re.I)
    # Waso / Dhammacakka labels (round 37, Myanmar Digital
    # News "Waso, the Month of Ordination Festival" +
    # Wikipedia "List of Burmese traditional festivals"):
    # spoken Burmese, voice only. Before the Tazaungdaing
    # block so compounds win over bare "Maya" / month names.
    # Jasminum grandiflorum is phonetic, pending native-ear
    # confirmation. Bare generics stay Latin.
    for loan, word in [
            ("Dhammacakka Pavattana Sutta",
             "ဓမ္မစက္ကပဝတ္တနသုတ်"),
            ("Dhammacakkappavattana Sutta",
             "ဓမ္မစက္ကပဝတ္တနသုတ်"),
            ("Buddha's first sermon",
             "ဗုဒ္ဓရဲ့ ပထမဆုံးတရားတော်"),
            ("Full Moon Day of Waso", "ဝါဆိုလပြည့်နေ့"),
            ("full moon day of Waso", "ဝါဆိုလပြည့်နေ့"),
            ("Waso Full Moon Day", "ဝါဆိုလပြည့်နေ့"),
            ("Full Moon of Waso", "ဝါဆိုလပြည့်နေ့"),
            ("Robe Offering Festival",
             "ဝါဆိုသင်္ကန်းကပ်လှူပွဲ"),
            ("Waso robe offering", "ဝါဆိုသင်္ကန်းကပ်လှူပွဲ"),
            ("eight priestly utensils", "ပရိက္ခရာရှစ်ပါး"),
            ("Jasminum grandiflorum",
             "ဂျက်စ်မီနမ် ဂရန်းဒီဖလိုရမ်"),
            ("Theravada Buddhism", "ထေရဝါဒဗုဒ္ဓဘာသာ"),
            ("Noble Eightfold Path", "မဂ္ဂင်ရှစ်ပါး"),
            ("Four Noble Truths", "သစ္စာလေးပါး"),
            ("Dhammacakka sermon", "ဓမ္မစကြာတရားတော်"),
            ("Dhammacakya sermon", "ဓမ္မစကြာတရားတော်"),
            ("ordination festival", "ရဟန်းခံပွဲတော်"),
            ("ordination ceremony", "ရဟန်းခံပွဲ"),
            ("novice ordination", "ရှင်ပြုပွဲ"),
            ("shinbyu ceremonies", "ရှင်ပြုပွဲ"),
            ("shinbyu ceremony", "ရှင်ပြုပွဲ"),
            ("Myat Lay flowers", "မြတ်လေးပန်းများ"),
            ("Myat Lay flower", "မြတ်လေးပန်း"),
            ("priestly utensils", "ပရိက္ခရာ"),
            ("group recitations", "စုပေါင်းရွတ်ဆိုပွဲများ"),
            ("group recitation", "စုပေါင်းရွတ်ဆိုပွဲ"),
            ("Great Renunciation", "မဟာဘိနိက္ခမဏ"),
            ("Prince Siddhartha", "သိဒ္ဓတ္ထမင်းသား"),
            ("Queen Maha Maya", "မဟာမာယာမိဖုရား"),
            ("King Suddhodana", "သုဒ္ဓေါဒနမင်းကြီး"),
            ("Shin Sariputtara", "အရှင်သာရိပုတ္တရာ"),
            ("two Waso months", "ဝါဆိုနှစ်လ"),
            ("Dhammacakka Day", "ဓမ္မစကြာနေ့"),
            ("Dhammacakya Day", "ဓမ္မစကြာနေ့"),
            ("Dhammasekya Day", "ဓမ္မစကြာနေ့"),
            ("Dhammasekkya Day", "ဓမ္မစကြာနေ့"),
            ("Dhammasetkya Day", "ဓမ္မစကြာနေ့"),
            ("Dhammasekkya", "ဓမ္မစကြာနေ့"),
            ("ordination hall", "သိမ်ကျောင်း"),
            ("Buddhist Lent", "ဝါတွင်း"),
            ("Buddhist lent", "ဝါတွင်း"),
            ("Vassa retreat", "ဝါတွင်း"),
            ("robe offering", "သင်္ကန်းကပ်လှူပွဲ"),
            ("Waso robes", "ဝါဆိုသင်္ကန်းများ"),
            ("Prince Rahula", "ရာဟုလာမင်းသား"),
            ("King Asoka", "အသောကမင်းကြီး"),
            ("King Ashoka", "အသောကမင်းကြီး"),
            ("Buddha Sasana", "ဗုဒ္ဓသာသနာ"),
            ("five ascetics", "ပဉ္စဝဂ္ဂီ ငါးဦး"),
            ("five recluses", "ပဉ္စဝဂ္ဂီ ငါးဦး"),
            ("four omens", "နိမိတ်ကြီးလေးပါး"),
            ("Wa-htat year", "ဝါထပ်နှစ်"),
            ("first Waso", "ပထမဝါဆို"),
            ("second Waso", "ဒုတိယဝါဆို"),
            ("two Waso", "ဝါဆိုနှစ်လ"),
            ("Purima Wa", "ပုရိမဝါ"),
            ("Pyitsima Wa", "ပစ္ဆိမဝါ"),
            ("first Wa", "ပုရိမဝါ"),
            ("second Wa", "ပစ္ဆိမဝါ"),
            ("wa pan", "ဝါပန်"),
            ("wa kyo", "ဝါကျိုး"),
            ("Wa-htat", "ဝါထပ်"),
            ("Dhammacakka", "ဓမ္မစကြာ"),
            ("Dhammacakya", "ဓမ္မစကြာ"),
            ("Dhammasekya", "ဓမ္မစကြာ"),
            ("Dhammasetkya", "ဓမ္မစကြာ"),
            ("Kapilavastu", "ကပိလဝတ်"),
            ("Kapilavatsu", "ကပိလဝတ်"),
            ("Migadawunna", "မိဂဒါဝုန်"),
            ("Isipatana", "ဣသိပတန"),
            ("Deer Park", "မိဂဒါဝုန်"),
            ("Siddhartha", "သိဒ္ဓတ္ထ"),
            ("Maha Maya", "မဟာမာယာ"),
            ("Suddhodana", "သုဒ္ဓေါဒန"),
            ("Sanghamitta", "သင်္ဃမိတ္တာ"),
            ("Moggaliputta", "မောဂ္ဂလိပုတ္တ"),
            ("Moggallana", "မောဂ္ဂလာန်"),
            ("Sariputta", "သာရိပုတ္တရာ"),
            ("Savatthi", "သာဝတ္ထိ"),
            ("Sawutti", "သာဝတ္ထိ"),
            ("Kondañña", "ကောဏ္ဍည"),
            ("Kondanna", "ကောဏ္ဍည"),
            ("Kondana", "ကောဏ္ဍည"),
            ("Pañcavaggī", "ပဉ္စဝဂ္ဂီ"),
            ("Pancavaggi", "ပဉ္စဝဂ္ဂီ"),
            ("Bhaddiya", "ဘဒ္ဒိယ"),
            ("Mahanama", "မဟာနာမ်"),
            ("Mahanam", "မဟာနာမ်"),
            ("Upasampada", "ဥပသမ္ပဒါ"),
            ("Bodhisatta", "ဘုရားအလောင်း"),
            ("Sotapanna", "သောတာပန်"),
            ("Ehi Bhikkhu", "ဧဟိဘိက္ခု"),
            ("Kamma Vaca", "ကမ္မဝါစာ"),
            ("Kammavaca", "ကမ္မဝါစာ"),
            ("Shin Taka", "ရှင်ဒကာ"),
            ("Shin Ama", "ရှင်ဒကာမ"),
            ("Yahan Taka", "ရဟန်းဒကာ"),
            ("Yahan Ama", "ရဟန်းဒကာမ"),
            ("Byaw music", "ဗျောတီးလုံး"),
            ("Theravada", "ထေရဝါဒ"),
            ("Tipitaka", "တိပိဋက"),
            ("Pariyatti", "ပရိယတ္တိ"),
            ("Samenera", "သာမဏေ"),
            ("Samanera", "သာမဏေ"),
            ("Mahinda", "မဟိန္ဒ"),
            ("Rahula", "ရာဟုလာ"),
            ("Assaji", "အဿဇိ"),
            ("Vappa", "ဝပ္ပ"),
            ("Kataka", "ကရကဋ်"),
            ("Hluttaw", "လွှတ်တော်"),
            ("Sangha", "သံဃာ"),
            ("Vinaya", "ဝိနည်း"),
            ("Asoka", "အသောက"),
            ("Ashoka", "အသောက"),
            ("Sadu", "သာဓု"),
            ("Sima", "သိမ်")]:
        text = _sub(rf"\b{re.escape(loan)}\b", word, text, flags=re.I)
    # Tazaungdaing labels (round 36, Wikipedia "Tazaungdaing
    # festival" celebrations/regional traditions + Taunggyi
    # balloon categories): spoken Burmese, voice only. Before
    # the Kason block so compounds win over bare month names.
    # Yi Peng, Loy Krathong, Il Poya, Bon Om Touk and Wan Ok
    # Phansa are phonetic, pending native-ear confirmation.
    # Bare generics stay Latin.
    for loan, word in [
            ("procession of the 28 Buddhas",
             "နှစ်ကျိပ်ရှစ်ဆူ ဘုရားများ လှည့်လည်ပူဇော်ပွဲ"),
            ("full moon day of Tazaungmon", "တန်ဆောင်မုန်းလပြည့်နေ့"),
            ("Full Moon of Tazaungmon", "တန်ဆောင်မုန်းလပြည့်နေ့"),
            ("firework-launching competition",
             "မီးရှူးမီးပန်း လွှတ်တင်ပြိုင်ပွဲ"),
            ("robe-weaving competitions",
             "မသိုးသင်္ကန်း ရက်လုပ်ပြိုင်ပွဲများ"),
            ("robe weaving competitions",
             "မသိုးသင်္ကန်း ရက်လုပ်ပြိုင်ပွဲများ"),
            ("robe-weaving competition",
             "မသိုးသင်္ကန်း ရက်လုပ်ပြိုင်ပွဲ"),
            ("robe weaving competition",
             "မသိုးသင်္ကန်း ရက်လုပ်ပြိုင်ပွဲ"),
            ("Tazaungdine Festival", "တန်ဆောင်တိုင်ပွဲတော်"),
            ("Festival of Lights", "မီးထွန်းပွဲတော်"),
            ("fireworks competition", "မီးရှူးမီးပန်း ပြိုင်ပွဲ"),
            ("Kathina robe procession", "ကထိန်လှည့်လည်ပွဲ"),
            ("Siamese cassia buds", "မယ်ဇလီဖူးများ"),
            ("yellow monk robes", "သင်္ကန်းဝါများ"),
            ("Vessantara Festival", "ဝေဿန္တရာပွဲတော်"),
            ("lantern procession", "မီးပုံးလှည့်လည်ပွဲ"),
            ("earthenware bowls", "မြေအိုးခွက်များ"),
            ("swam oo hmyaw pwe", "ဆွမ်းဦးမျှောပွဲ"),
            ("mezali phu thoke", "မယ်ဇလီဖူးသုပ်"),
            ("hot air balloons", "မီးပုံးပျံများ"),
            ("hot-air balloons", "မီးပုံးပျံများ"),
            ("figure balloons", "ရုပ်ပုံမီးပုံးပျံများ"),
            ("Kathina offerings", "ကထိန်အလှူများ"),
            ("Sulamani cetiya", "စုဠာမဏိစေတီ"),
            ("Culamani cetiya", "စုဠာမဏိစေတီ"),
            ("Kattika festival", "ကြတ္တိကာပွဲတော်"),
            ("Kathina season", "ကထိန်ရာသီ"),
            ("evil spirits", "မကောင်းဆိုးဝါးများ"),
            ("hot air balloon", "မီးပုံးပျံ"),
            ("hot-air balloon", "မီးပုံးပျံ"),
            ("figure balloon", "ရုပ်ပုံမီးပုံးပျံ"),
            ("Siamese cassia", "မယ်ဇလီ"),
            ("matho thingan", "မသိုးသင်္ကန်း"),
            ("kyimano pwe", "ကျီးမနိုးပွဲ"),
            ("Yama Zatdaw", "ရာမဇာတ်တော်"),
            ("Wan Ok Phansa", "ဝမ်အောက်ဖန်ဆာ"),
            ("Bon Om Touk", "ဘွန်အုမ်တုက်"),
            ("Bon Om Tuk", "ဘွန်အုမ်တုက်"),
            ("Loy Krathong", "လွိုင်ကရထောင်"),
            ("Loi Krathong", "လွိုင်ကရထောင်"),
            ("Kathina robe", "ကထိန်သင်္ကန်း"),
            ("monk robes", "သင်္ကန်းများ"),
            ("28 Buddhas", "နှစ်ကျိပ်ရှစ်ဆူ ဘုရားများ"),
            ("Tazaungdine", "တန်ဆောင်တိုင်"),
            ("Vessantara", "ဝေဿန္တရာ"),
            ("Seinnaban", "စိန်နားပန်"),
            ("Seinnapan", "စိန်နားပန်"),
            ("Nyameegyi", "ညမီးကြီး"),
            ("Nya Mee Gyi", "ညမီးကြီး"),
            ("Kyaikkhami", "ကျိုက်ခမီ"),
            ("Tavatimsa", "တာဝတိံသာ"),
            ("Tavitisma", "တာဝတိံသာ"),
            ("Tāvatiṃsa", "တာဝတိံသာ"),
            ("Sulamani", "စုဠာမဏိ"),
            ("Culamani", "စုဠာမဏိ"),
            ("Kattika", "ကြတ္တိကာ"),
            ("Kahtein", "ကထိန်"),
            ("Gotami", "ဂေါတမီ"),
            ("Yi Peng", "ယီပိန်း"),
            ("Il Poya", "အီလ်ပိုယာ"),
            ("Maya", "မာယာ")]:
        text = _sub(rf"\b{re.escape(loan)}\b", word, text, flags=re.I)
    # Kason / Vesak labels + Burmese month names (round 35,
    # Myanmar Digital News Kason article + Wikipedia "List of
    # Burmese traditional festivals"): spoken Burmese, voice
    # only. Before the Thingyan block so compounds win over
    # bare month names. Vesak Day is the same day as Buddha
    # Day in Myanmar, so it speaks ဗုဒ္ဓနေ့. Bare generics
    # stay Latin.
    for loan, word in [
            ("Kason Banyan Tree Water-Pouring Ceremony",
             "ကဆုန် ညောင်ရေသွန်းပွဲ"),
            ("Bo tree watering festival", "ညောင်ရေသွန်းပွဲတော်"),
            ("full moon day of Kason", "ကဆုန်လပြည့်နေ့"),
            ("Kason Full Moon Day", "ကဆုန်လပြည့်နေ့"),
            ("Full Moon of Kason", "ကဆုန်လပြည့်နေ့"),
            ("Nyaung Ye Thun Pwe", "ညောင်ရေသွန်းပွဲ"),
            ("Nyaung Ye Oh", "ညောင်ရေအိုး"),
            ("Maha Bodhi tree", "မဟာဗောဓိညောင်ပင်"),
            ("Maha Bodhi Tree", "မဟာဗောဓိညောင်ပင်"),
            ("Buddha Day", "ဗုဒ္ဓနေ့"),
            ("Vesak Day", "ဗုဒ္ဓနေ့"),
            ("Bodhi tree", "ဗောဓိညောင်ပင်"),
            ("Bo tree", "ဗောဓိညောင်ပင်"),
            ("Banyan tree", "ညောင်ပင်"),
            ("Paribhoga Ceti", "ပရိဘောဂစေတီ"),
            ("Eugenia sprigs", "သပြေခက်များ"),
            ("scented water", "နံ့သာရေ"),
            ("Botahtaung", "ဗိုလ်တထောင်"),
            ("Maravijaya", "မာရဝိဇယ"),
            ("Gandakuti", "ဂန္ဓကုဋိ"),
            ("Mucalinda", "မုစလိန္ဒ"),
            ("Nagayon", "နဂါးရုံ"),
            ("Kyauksayon", "ကျောက်စာရုံ"),
            ("Bawdikone", "ဗောဓိကုန်း"),
            ("Shwe Kyet Yet", "ရွှေကြက်ယက်"),
            ("Parittas", "ပရိတ်တော်များ"),
            ("Paritta", "ပရိတ်တော်"),
            ("Suttas", "သုတ္တန်များ"),
            ("Sutta", "သုတ္တန်"),
            ("Thabye", "သပြေ"),
            ("Ka-chin", "ကာချင်း"),
            ("Pinya", "ပင်းယ"),
            ("Vesak", "ဗုဒ္ဓနေ့"),
            ("Tagu", "တန်ခူး"),
            ("Kason", "ကဆုန်"),
            ("Nayon", "နယုန်"),
            ("Waso", "ဝါဆို"),
            ("Wagaung", "ဝါခေါင်"),
            ("Tawthalin", "တော်သလင်း"),
            ("Tazaungmon", "တန်ဆောင်မုန်း"),
            ("Nadaw", "နတ်တော်"),
            ("Pyatho", "ပြာသို"),
            ("Tabaung", "တဘောင်း")]:
        text = _sub(rf"\b{re.escape(loan)}\b", word, text, flags=re.I)
    # Thingyan labels (round 34, Wikipedia "Thingyan"
    # names/origins/days/customs/regional sections): spoken
    # Burmese, voice only. Before the Thadingyut block so
    # compounds win over bare "Thingyan". Songkran, Pi Mai,
    # Vaisakhi and Saṁkrānti are phonetic, pending native-ear
    # confirmation. Bare generics stay Latin.
    for loan, word in [
            ("Atā Thingyan Festival", "အတာသင်္ကြန်ပွဲတော်"),
            ("Ata Thingyan Festival", "အတာသင်္ကြန်ပွဲတော်"),
            ("Atā Thingyan", "အတာသင်္ကြန်"),
            ("Ata Thingyan", "အတာသင်္ကြန်"),
            ("Myanmar New Year", "မြန်မာနှစ်သစ်ကူး"),
            ("Burmese New Year", "မြန်မာနှစ်သစ်ကူး"),
            ("Thingyan Festival", "သင်္ကြန်ပွဲတော်"),
            ("Water Festival", "ရေသဘင်ပွဲတော်"),
            ("Thingyan Moe", "သင်္ကြန်မိုး"),
            ("Thingyan sa", "သင်္ကြန်စာ"),
            ("mont lone yay baw", "မုန့်လုံးရေပေါ်"),
            ("mont let saung", "မုန့်လက်ဆောင်း"),
            ("Eight Precepts", "ရှစ်ပါးသီလ"),
            ("Five Precepts", "ငါးပါးသီလ"),
            ("New Year's Day", "နှစ်ဆန်းတစ်ရက်နေ့"),
            ("New Years Day", "နှစ်ဆန်းတစ်ရက်နေ့"),
            ("New Year Day", "နှစ်ဆန်းတစ်ရက်နေ့"),
            ("a-kyo nei", "အကြိုနေ့"),
            ("a-kya nei", "အကျနေ့"),
            ("a-kyat nei", "အကြတ်နေ့"),
            ("a-tet nei", "အတက်နေ့"),
            ("water balloons", "ရေဘောလုံးများ"),
            ("water balloon", "ရေဘောလုံး"),
            ("water guns", "ရေသေနတ်များ"),
            ("water gun", "ရေသေနတ်"),
            ("fire hoses", "မီးသတ်ပိုက်များ"),
            ("fire hose", "မီးသတ်ပိုက်"),
            ("shampoo beans", "ကင်ပွန်းသီးများ"),
            ("shampoo bean", "ကင်ပွန်းသီး"),
            ("releasing fish", "ငါးလွှတ်ခြင်း"),
            ("merit-making", "ကုသိုလ်ပြုခြင်း"),
            ("merit making", "ကုသိုလ်ပြုခြင်း"),
            ("yein dance", "ယိမ်းအက"),
            ("than gyat", "သံချပ်"),
            ("Thagyamin", "သိကြားမင်း"),
            ("satuditha", "စတုဒိသာ"),
            ("thangyat", "သံချပ်"),
            ("Sangkran", "သင်္ကြာန်"),
            ("Sangkyan", "သင်္ကြန်"),
            ("Ganesha", "ဂဏေရှ"),
            ("Songkran", "ဆုန်ကရန်"),
            ("Vaisakhi", "ဝေဆာခီ"),
            ("Saṁkrānti", "သင်္ကြန္တိ"),
            ("Sanskrit", "သက္ကတ"),
            ("Pi Mai", "ပီမိုင်"),
            ("almsgiving", "အလှူဒါန"),
            ("alms-giving", "အလှူဒါန"),
            ("padauk", "ပိတောက်"),
            ("thabyay", "သပြေ"),
            ("shihko", "ရှိခိုး"),
            ("mandats", "မဏ္ဍပ်များ"),
            ("mandat", "မဏ္ဍပ်"),
            ("pandals", "မဏ္ဍပ်များ"),
            ("pandal", "မဏ္ဍပ်"),
            ("a-kyat", "အကြတ်"),
            ("a-kyo", "အကြို"),
            ("a-kya", "အကျ"),
            ("a-tet", "အတက်"),
            ("yein", "ယိမ်း"),
            ("Arsi", "အာသီ")]:
        text = _sub(rf"\b{re.escape(loan)}\b", word, text, flags=re.I)
    # Thadingyut labels (round 33, Wikipedia "Thadingyut
    # Festival" origins/celebrations/regional traditions):
    # spoken Burmese, voice only. Before the tofu/htamane
    # blocks so compounds win. Bare generics stay Latin.
    for loan, word in [
            ("full moon day of Thadingyut", "သီတင်းကျွတ် လပြည့်နေ့"),
            ("Lighting Festival of Myanmar", "မြန်မာ့ မီးထွန်းပွဲတော်"),
            ("Thadingyut Festival", "သီတင်းကျွတ်ပွဲတော်"),
            ("Tazaungdaing Festival", "တန်ဆောင်တိုင်ပွဲတော်"),
            ("Lighting Festival", "မီးထွန်းပွဲတော်"),
            ("Buddhist Rains Retreat", "ဝါတွင်း"),
            ("rains retreat", "ဝါတွင်း"),
            ("Trayastrimsa Heaven", "တာဝတိံသာနတ်ပြည်"),
            ("Trayastrimsa", "တာဝတိံသာ"),
            ("Sakra-devanam-indra", "သိကြားမင်း"),
            ("thabeik hmyaw pwe", "သပိတ်မျှောပွဲ"),
            ("mi hmyaw pwe", "မီးမျှောပွဲ"),
            ("Shin Upagutta", "ရှင်ဥပဂုတ္တ"),
            ("Konbaung dynasty", "ကုန်းဘောင်ခေတ်"),
            ("elderly relatives", "သက်ကြီးဆွေမျိုးများ"),
            ("fire balloons", "မီးပုံးပျံများ"),
            ("fire balloon", "မီးပုံးပျံ"),
            ("firecrackers", "ဗျောက်အိုးများ"),
            ("firecracker", "ဗျောက်အိုး"),
            ("pocket money", "မုန့်ဖိုး"),
            ("Triple Gems", "ရတနာသုံးပါး"),
            ("oil lamps", "ဆီမီးခွက်များ"),
            ("oil lamp", "ဆီမီးခွက်"),
            ("joss-sticks", "အမွှေးတိုင်များ"),
            ("joss-stick", "အမွှေးတိုင်"),
            ("alms bowls", "သပိတ်များ"),
            ("alms bowl", "သပိတ်"),
            ("zat pwes", "ဇာတ်ပွဲများ"),
            ("Abhidhamma", "အဘိဓမ္မာ"),
            ("Thadingyut", "သီတင်းကျွတ်"),
            ("Tazaungdaing", "တန်ဆောင်တိုင်"),
            ("Thingyan", "သင်္ကြန်"),
            ("Pavarana", "ပဝါရဏာ"),
            ("Uposatha", "ဥပုသ်"),
            ("Kathina", "ကထိန်"),
            ("Shwegyin", "ရွှေကျင်"),
            ("Sakra", "သိကြားမင်း"),
            ("Vassa", "ဝါတွင်း"),
            ("gadaw", "ကန်တော့")]:
        text = _sub(rf"\b{re.escape(loan)}\b", word, text, flags=re.I)
    # Burmese tofu deep re-check (round 32, Wikipedia
    # "Burmese tofu" varieties/preparation): labels the
    # round-27 block missed. Before the htamane/meeshay
    # blocks so compounds win. panelle/liangfen phonetic,
    # pending native-ear confirmation. Bare "tofu" alone
    # keeps its later mapping; generics stay Latin.
    for loan, word in [
            ("toasted crushed dried chilli", "ငရုတ်သီးခြောက်လှော်ထောင်း"),
            ("toasted crushed dried chili", "ငရုတ်သီးခြောက်လှော်ထောင်း"),
            ("crushed roasted peanuts", "မြေပဲလှော်ထောင်း"),
            ("crisp-fried onions", "ကြက်သွန်နီကြော်"),
            ("crisp fried onions", "ကြက်သွန်နီကြော်"),
            ("spicy sour dip", "အချဉ်စပ်ရည်"),
            ("twice-fried", "နှစ်ပြန်ကြော်"),
            ("twice fried", "နှစ်ပြန်ကြော်"),
            ("tofu nway", "တို့ဖူးနွေး"),
            ("tofu thoke", "တို့ဖူးသုပ်"),
            ("tofu thouk", "တို့ဖူးသုပ်"),
            ("tofu gyaw", "တို့ဖူးကြော်"),
            ("tofu kyor", "တို့ဖူးကြော်"),
            ("tofu kyaw", "တို့ဖူးကြော်"),
            ("green chilli", "ငရုတ်သီးစိမ်း"),
            ("green chili", "ငရုတ်သီးစိမ်း"),
            ("deep-frying", "ဆီနှစ်ကြော်ခြင်း"),
            ("deep frying", "ဆီနှစ်ကြော်ခြင်း"),
            ("deep-fried", "ဆီနှစ်ကြော်"),
            ("deep fried", "ဆီနှစ်ကြော်"),
            ("jelly-like", "ဂျယ်လီလို"),
            ("matte yellow", "မွဲဝါရောင်"),
            ("sour rice", "ထမင်းချဉ်"),
            ("Bengal gram", "ကုလားပဲ"),
            ("kala chana", "ကုလားပဲ"),
            ("coagulants", "အခဲဖြစ်စေသောပစ္စည်း"),
            ("coagulant", "အခဲဖြစ်စေသောပစ္စည်း"),
            ("pè bya", "ပဲပြား"), ("pe bya", "ပဲပြား"),
            ("kala bè", "ကုလားပဲ"), ("kala be", "ကုလားပဲ"),
            ("pè hmont", "ပဲမှုန့်"), ("pe hmont", "ပဲမှုန့်"),
            ("zadaw bè", "စားတော်ပဲ"), ("zadaw be", "စားတော်ပဲ"),
            ("panelle", "ပန်နယ်လီ"),
            ("liangfen", "လျန်ဖန်")]:
        text = _sub(rf"\b{re.escape(loan)}\b", word, text, flags=re.I)
    # Htamanè / Tabodwe labels (round 31, Wikipedia "Htamanè"):
    # spoken Burmese, voice only. Before the meeshay/lahpet
    # blocks so compounds win. Bare "rice"/"oil"/"coconut"/
    # "ginger"/"sesame" stay Latin, compounds convert.
    # Traditional units: pyi ပြည်, viss ပိဿာ, tical ကျပ်သား.
    for loan, word in [
            ("htamane-making competitions", "ထမနဲထိုးပြိုင်ပွဲများ"),
            ("htamane-making competition", "ထမနဲထိုးပြိုင်ပွဲ"),
            ("htamanè-making competition", "ထမနဲထိုးပြိုင်ပွဲ"),
            ("Glutinous Rice Festival", "ထမနဲထိုးပွဲတော်"),
            ("Htamane Festival", "ထမနဲထိုးပွဲတော်"),
            ("Htamanè Festival", "ထမနဲထိုးပွဲတော်"),
            ("full moon day of Tabodwe", "တပို့တွဲ လပြည့်နေ့"),
            ("white and purple glutinous rice", "ကောက်ညှင်းဖြူနဲ့ ငချိတ်"),
            ("purple glutinous rice", "ငချိတ်ကောက်ညှင်း"),
            ("fried coconut shavings", "အုန်းဆံကြော်"),
            ("shredded coconut", "အုန်းခြစ်"),
            ("coconut shavings", "အုန်းဆံ"),
            ("roasted peanuts", "မြေပဲလှော်"),
            ("toasted sesame seeds", "နှမ်းလှော်"),
            ("sesame seeds", "နှမ်းစေ့"),
            ("groundnut oil", "မြေပဲဆီ"),
            ("fried ginger", "ချင်းကြော်"),
            ("banana leaves", "ငှက်ပျောရွက်"),
            ("banana leaf", "ငှက်ပျောရွက်"),
            ("Shwedagon Pagoda", "ရွှေတိဂုံစေတီတော်"),
            ("bonfire festival", "မီးပုံပွဲတော်"),
            ("cold season", "ဆောင်းရာသီ"),
            ("rice harvest", "စပါးရိတ်သိမ်း"),
            ("full moon day", "လပြည့်နေ့"),
            ("nga cheik", "ငချိတ်"),
            ("Htamanè", "ထမနဲ"), ("htamanè", "ထမနဲ"),
            ("Htamane", "ထမနဲ"), ("htamane", "ထမနဲ"),
            ("Tabodwe", "တပို့တွဲ"), ("tabodwe", "တပို့တွဲ"),
            ("ticals", "ကျပ်သား"), ("tical", "ကျပ်သား"),
            ("viss", "ပိဿာ"), ("pyi", "ပြည်")]:
        text = _sub(rf"\b{re.escape(loan)}\b", word, text, flags=re.I)
    # Meeshay / Shan noodle labels (round 29, Wikipedia
    # "Meeshay"): spoken Burmese, voice only. Before the lahpet
    # blocks so compounds win. Bare "noodles"/"meat"/"soup"/
    # "Mandalay" stay Latin, compounds convert. "khao soi" alone
    # is the Thai coconut dish (အုန်းနို့ခေါက်ဆွဲ); the Shan
    # compound and "kao soi" are ရှမ်းခေါက်ဆွဲ. mixian is
    # phonetic, pending native-ear confirmation.
    for loan, word in [
            ("Crossing-the-bridge noodles", "တံတားကျော်ခေါက်ဆွဲ"),
            ("crossing the bridge noodles", "တံတားကျော်ခေါက်ဆွဲ"),
            ("fried Burmese tofu fritters", "တို့ဖူးကြော်"),
            ("Burmese tofu fritters", "တို့ဖူးကြော်"),
            ("salted fermented soybeans", "ပဲပုပ်"),
            ("fermented soybeans", "ပဲပုပ်"),
            ("Mogok meeshay", "မိုးကုတ်မြီးရှည်"),
            ("Mandalay meeshay", "မန္တလေးမြီးရှည်"),
            ("Myay-oh meeshay", "မြေအိုးမြီးရှည်"),
            ("myay oh meeshay", "မြေအိုးမြီးရှည်"),
            ("claypot meeshay", "မြေအိုးမြီးရှည်"),
            ("clay pot meeshay", "မြေအိုးမြီးရှည်"),
            ("Shan meeshay", "ရှမ်းမြီးရှည်"),
            ("Shan khauk swè", "ရှမ်းခေါက်ဆွဲ"),
            ("Shan khauk swe", "ရှမ်းခေါက်ဆွဲ"),
            ("Shan khao soi", "ရှမ်းခေါက်ဆွဲ"),
            ("Ohn no khao swè", "အုန်းနို့ခေါက်ဆွဲ"),
            ("Ohn no khao swe", "အုန်းနို့ခေါက်ဆွဲ"),
            ("ohn no khauk swe", "အုန်းနို့ခေါက်ဆွဲ"),
            ("Nan gyi thohk", "နန်းကြီးသုပ်"),
            ("nan gyi thoke", "နန်းကြီးသုပ်"),
            ("mohnyin tjin", "မုန်ညင်းချဉ်"),
            ("mohnyin chin", "မုန်ညင်းချဉ်"),
            ("monnyin chin", "မုန်ညင်းချဉ်"),
            ("rice flour gel", "ဆန်မှုန့်ကျို"),
            ("rice flour glop", "ဆန်မှုန့်ကျို"),
            ("fried peanut oil", "မြေပဲဆီချက်"),
            ("crisp fried onions", "ကြက်သွန်နီကြော်"),
            ("crispy fried onions", "ကြက်သွန်နီကြော်"),
            ("blanched bean sprouts", "ပဲပင်ပေါက်ပြုတ်"),
            ("pickled daikon", "မုန်လာဥချဉ်"),
            ("pickled mustard greens", "မုန်ညင်းချဉ်"),
            ("mustard greens", "မုန်ညင်းရွက်"),
            ("crushed garlic", "ကြက်သွန်ဖြူထောင်း"),
            ("chilli flakes", "ငရုတ်သီးမှုန့်"),
            ("chili flakes", "ငရုတ်သီးမှုန့်"),
            ("chilli oil", "ငရုတ်သီးဆီ"),
            ("chili oil", "ငရုတ်သီးဆီ"),
            ("spring onions", "ကြက်သွန်မြိတ်"),
            ("fresh vegetables", "ဟင်းသီးဟင်းရွက်လတ်လတ်"),
            ("Eastern Myanmar", "မြန်မာနိုင်ငံ အရှေ့ပိုင်း"),
            ("light lunch", "နေ့လယ်စာ အပေါ့စား"),
            ("rice noodles", "ဆန်ခေါက်ဆွဲ"),
            ("flat noodles", "ခေါက်ဆွဲပြား"),
            ("round noodles", "ခေါက်ဆွဲလုံး"),
            ("wheat noodles", "ဂျုံခေါက်ဆွဲ"),
            ("egg noodles", "ကြက်ဥခေါက်ဆွဲ"),
            ("meat sauce", "အသားဟင်း"),
            ("fried batter", "မုန့်နှစ်ကြော်"),
            ("chicken broth", "ကြက်ပြုတ်ရည်"),
            ("clear soup", "ဟင်းရည်ကြည်"),
            ("cane vinegar", "ကြံရှာလကာရည်"),
            ("rice wine", "ဆန်ဝိုင်"),
            ("clay pot", "မြေအိုး"),
            ("claypot", "မြေအိုး"),
            ("Yunnanese", "ယူနန်လူမျိုး"),
            ("breakfast", "မနက်စာ"),
            ("brunch", "မနက်ခင်းစာ"),
            ("scallions", "ကြက်သွန်မြိတ်"),
            ("consommé", "ဟင်းရည်ကြည်"),
            ("daikon", "မုန်လာဥဖြူ"),
            ("meeshay", "မြီးရှည်"), ("mi shay", "မြီးရှည်"),
            ("mee shay", "မြီးရှည်"), ("mee shei", "မြီးရှည်"),
            ("khao soi", "အုန်းနို့ခေါက်ဆွဲ"),
            ("kao soi", "ရှမ်းခေါက်ဆွဲ"),
            ("mixian", "မီရှန်")]:
        text = _sub(rf"\b{re.escape(loan)}\b", word, text, flags=re.I)
    # Lahpet forms/history/preparation labels (round 28, Wikipedia
    # "Lahpet"): spoken Burmese, voice only. Before the round-19
    # laphet block so compounds win ("pickled tea salad" was
    # half-converted, "Mon lahpet" read as Monday). Bare
    # "tea"/"ginger"/"sesame"/"lime" stay Latin, compounds
    # convert. Brand/grade spellings (Shwe Toak, miang) are
    # phonetic, pending native-ear confirmation.
    for loan, word in [
            ("pickled tea leaf salad", "လက်ဖက်သုပ်"),
            ("fermented tea leaf salad", "လက်ဖက်သုပ်"),
            ("Burmese tea leaf salad", "လက်ဖက်သုပ်"),
            ("pickled tea salad", "လက်ဖက်သုပ်"),
            ("sweet Burmese milk tea", "လက်ဖက်ရည်ချို"),
            ("Burmese milk tea", "လက်ဖက်ရည်ချို"),
            ("lahpet thohk", "လက်ဖက်သုပ်"),
            ("laphet thohk", "လက်ဖက်သုပ်"),
            ("lahpet thonk", "လက်ဖက်သုပ်"),
            ("Mandalay lahpet", "မန္တလေးလက်ဖက်"),
            ("Yangon lahpet", "ရန်ကုန်လက်ဖက်"),
            ("Mon lahpet", "မွန်လက်ဖက်"),
            ("Mogok lahpet", "မိုးကုတ်လက်ဖက်"),
            ("A-hlu lahpet", "အလှူလက်ဖက်"),
            ("a hlu lahpet", "အလှူလက်ဖက်"),
            ("Nibbinda laphet", "နိဗ္ဗိန္ဒလက်ဖက်"),
            ("Nibbinda lahpet", "နိဗ္ဗိန္ဒလက်ဖက်"),
            ("taw laphet", "တောလက်ဖက်"),
            ("taw lahpet", "တောလက်ဖက်"),
            ("zayan lahpet", "ဇယန်းလက်ဖက်"),
            ("zayan laphet", "ဇယန်းလက်ဖက်"),
            ("Laphet Myittaza", "လက်ဖက်မေတ္တာစာ"),
            ("lahpet chauk", "လက်ဖက်ခြောက်"),
            ("laphet chauk", "လက်ဖက်ခြောက်"),
            ("a-gyan gyauk", "အကြမ်းခြောက်"),
            ("a gyan gyauk", "အကြမ်းခြောက်"),
            ("acho gyauk", "အချိုခြောက်"),
            ("lahpet-yei gyan", "လက်ဖက်ရည်ကြမ်း"),
            ("lahpet yei gyan", "လက်ဖက်ရည်ကြမ်း"),
            ("yei-nway gyan", "ရေနွေးကြမ်း"),
            ("yei nway gyan", "ရေနွေးကြမ်း"),
            ("lahpetyei gyo", "လက်ဖက်ရည်ချို"),
            ("lahpet yei gyo", "လက်ဖက်ရည်ချို"),
            ("lahpet so", "လက်ဖက်စို"),
            ("laphet so", "လက်ဖက်စို"),
            ("lahpet ohk", "လက်ဖက်အုပ်"),
            ("laphet ohk", "လက်ဖက်အုပ်"),
            ("golden bracelet", "ရွှေလက်ကောက်"),
            ("Mandalay Palace", "မန္တလေးနန်းတော်"),
            ("Tea Pavilion", "လက်ဖက်ရည်ဆောင်"),
            ("Pagan dynasty", "ပုဂံခေတ်"),
            ("hsun kyway", "ဆွမ်းကျွေး"),
            ("gyin thoke", "ဂျင်းသုပ်"),
            ("ginger salad", "ဂျင်းသုပ်"),
            ("Hna-pyan gyaw", "နှစ်ပြန်ကြော်"),
            ("hnapyan gyaw", "နှစ်ပြန်ကြော်"),
            ("Ayee Taung", "အရီးတောင်"),
            ("Shwe Toak", "ရွှေတောက်"),
            ("Pinpyo Ywetnu", "ပင်ပျိုရွက်နု"),
            ("Shu-shè", "ရှူးရှဲ"),
            ("Shu-she", "ရှူးရှဲ"),
            ("Kyetcheini", "ကြက်ခြေနီ"),
            ("miang kham", "မြင်ခမ်း"),
            ("yam miang", "ယမ်မြင်"),
            ("sesame oil", "နှမ်းဆီ"),
            ("toasted sesame", "နှမ်းလှော်"),
            ("fried garlic", "ကြက်သွန်ဖြူကြော်"),
            ("dried shrimp", "ပုစွန်ခြောက်"),
            ("shredded ginger", "ဂျင်းမျှင်"),
            ("shredded coconut", "အုန်းခြစ်"),
            ("shredded cabbage", "ဂေါ်ဖီထုပ်မျှင်"),
            ("green chilis", "ငရုတ်သီးစိမ်း"),
            ("green chillies", "ငရုတ်သီးစိမ်း"),
            ("green chiles", "ငရုတ်သီးစိမ်း"),
            ("lime juice", "သံပရာရည်"),
            ("lemon juice", "သံပယိုရည်"),
            ("Australian peas", "သြစတြေးလျပဲ"),
            ("star fruit", "စောင်းလျားသီး"),
            ("palm wine", "ထန်းရည်"),
            ("tea shops", "လက်ဖက်ရည်ဆိုင်များ"),
            ("Alaungsithu", "အလောင်းစည်သူ"),
            ("Namhsan", "နမ့်ဆန်"),
            ("Tawngpeng", "တောင်ပိုင်"),
            ("Palaung", "ပလောင်"),
            ("Ta'ang", "တအာင်း"),
            ("shinbyu", "ရှင်ပြုပွဲ"),
            ("shwephi", "ရွှေဖီ"),
            ("zayan", "ဇယန်း"),
            ("naywe", "နရွဲ"),
            ("kyettet", "ကြက်တက်"),
            ("banbwe", "ဘန့်ပွေး"),
            ("Yuzana", "ယုဇန"),
            ("miang", "မြင်"),
            ("lacquerware", "ယွန်းထည်"),
            ("carambola", "စောင်းလျားသီး"),
            ("lablab", "ပဲကြီး"),
            ("laphek", "လက်ဖက်"), ("leppek", "လက်ဖက်"),
            ("leppet", "လက်ဖက်"), ("letpet", "လက်ဖက်"),
            ("laphat", "လက်ဖက်"), ("lephet", "လက်ဖက်"),
            ("l'phak", "လက်ဖက်"), ("le'pek", "လက်ဖက်"),
            ("lek-pek", "လက်ဖက်"),
            ("tonnes", "တန်"), ("tons", "တန်")]:
        text = _sub(rf"\b{re.escape(loan)}\b", word, text, flags=re.I)
    # Laphet / tea-shop / nutrition labels (round 19, လက်ဖက်သုပ်
    # article): dish names, scientific names, tea types and menu /
    # nutrition words spoken in Burmese, voice only. Long phrases
    # first so "tea" cannot eat them piecemeal; bare "tea"/"sugar"/
    # "ice" stay Latin (too ambiguous alone), compounds convert.
    for loan, word in [
            ("Laphet Thoke", "လက်ဖက်သုပ်"),
            ("lahpet thoke", "လက်ဖက်သုပ်"),
            ("fermented tea leaves", "အချဉ်ဖောက်ထားသော လက်ဖက်ရွက်"),
            ("pickled tea", "လက်ဖက်စို"),
            ("tea leaf salad", "လက်ဖက်သုပ်"),
            ("Camellia sinensis", "ကမ်မီးလီးယား စီနင်ဆစ်"),
            ("Camellia assamica", "ကမ်မီးလီးယား အက်ဆာမီကာ"),
            ("epigallocatechin gallate", "အက်ပီဂယ်လိုကာတီချင် ဂဲလိတ်"),
            ("lactic acid bacteria", "လက်တစ်အက်ဆစ် ဘက်တီးရီးယား"),
            ("pantothenic acid", "ပန်တိုသင်းနစ် အက်ဆစ်"),
            ("green tea", "လက်ဖက်စိမ်း"),
            ("black tea", "လက်ဖက်ရည်အချိုခြောက်"),
            ("oolong tea", "ဝူလုံ လက်ဖက်ရည်"),
            ("bubble tea", "ဘာဘယ်တီး"),
            ("milk tea", "နို့လက်ဖက်ရည်"),
            ("iced tea", "ရေခဲလက်ဖက်ရည်"),
            ("sweet tea", "လက်ဖက်ရည်ချို"),
            ("plain tea", "ရေနွေးကြမ်း"),
            ("tea shop", "လက်ဖက်ရည်ဆိုင်"),
            ("less sugar", "သကြားလျှော့"),
            ("no sugar", "သကြားမပါ"),
            ("extra spicy", "အစပ်ပို"),
            ("less spicy", "အစပ်လျှော့"),
            ("no chilli", "ငရုတ်သီးမပါ"),
            ("no chili", "ငရုတ်သီးမပါ"),
            ("take away", "ပါဆယ်"),
            ("dine in", "ဆိုင်ထိုင်"),
            ("Laphet", "လက်ဖက်"), ("lahpet", "လက်ဖက်"),
            ("antioxidants", "ဓာတ်တိုးဆန့်ကျင်ပစ္စည်းများ"),
            ("polyphenols", "ပိုလီဖီနောများ"),
            ("caffeine", "ကာဖိန်း"), ("tannins", "တန်နင်များ"),
            ("Lactobacillus", "လက်တိုဘာစီလပ်"),
            ("teahouse", "လက်ဖက်ရည်ဆိုင်"),
            ("menu", "မီနူး"), ("coffee", "ကော်ဖီ"),
            ("calories", "ကယ်လိုရီ"), ("protein", "ပရိုတင်း"),
            ("sodium", "ဆိုဒီယမ်"), ("fibre", "အမျှင်ဓာတ်"),
            ("fiber", "အမျှင်ဓာတ်"), ("cholesterol", "ကိုလက်စထရော"),
            ("carbohydrate", "ကာဗိုဟိုက်ဒရိတ်"),
            ("potassium", "ပိုတက်စီယမ်"),
            ("magnesium", "မဂ္ဂနီစီယမ်"),
            ("manganese", "မင်္ဂနီးစ်"),
            ("riboflavin", "ရိုင်ဘိုဖလာဗင်"),
            ("niacin", "နိုင်ယာစင်"),
            ("vitamin", "ဗီတာမင်")]:
        text = _sub(rf"\b{re.escape(loan)}\b", word, text, flags=re.I)
    text = _sub(r"\bEGCG\b", "အီးဂျီစီဂျီ", text)
    # Fat on a nutrition label (fat 12g) only, never the adjective.
    text = _sub(r"\bfat(?=\s*\d)", "အဆီဓာတ်", text, flags=re.I)
    # Mogok / gem labels (round 20, မိုးကုတ်မြို့ article): gem names,
    # trade words and place names spoken in Burmese, voice only.
    # Long phrases first; bare "ring"/"cut" stay Latin (too ambiguous
    # alone), compounds convert.
    # Parenthesised alias is one name, spoken once (origin: Burma
    # (Myanmar)); the loop's trailing \b cannot match after ")".
    text = _sub(r"\bBurma\s*\(Myanmar\)", "မြန်မာ", text, flags=re.I)
    for loan, word in [
            ("pigeon's blood", "ခိုသွေးရောင်"),
            ("pigeons blood", "ခိုသွေးရောင်"),
            ("Mogok ruby", "မိုးကုတ်ပတ္တမြား"),
            ("Burmese ruby", "မြန်မာ့ပတ္တမြား"),
            ("ruby ring", "ပတ္တမြားလက်စွပ်"),
            ("sapphire ring", "နီလာလက်စွပ်"),
            ("gold ring", "ရွှေလက်စွပ်"),
            ("gem market", "ရတနာဈေး"),
            ("gem mining", "ကျောက်တူးဖော်ခြင်း"),
            ("heat treatment", "အပူပေးပြုပြင်ခြင်း"),
            ("no heat", "အပူမပေးထား"),
            ("price per carat", "တစ်ကရက်ဈေး"),
            ("per carat", "တစ်ကရက်လျှင်"),
            ("carat weight", "ကရက်အလေးချိန်"),
            ("gem certificate", "ကျောက်စစ်လက်မှတ်"),
            ("lab report", "ဓာတ်ခွဲစစ်ဆေးချက်"),
            ("jewelry shop", "ရတနာဆိုင်"),
            ("jewellery shop", "ရတနာဆိုင်"),
            ("Mandalay Region", "မန္တလေးတိုင်းဒေသကြီး"),
            ("Pyin Oo Lwin", "ပြင်ဦးလွင်"),
            ("Thabeikkyin", "သပိတ်ကျင်း"),
            ("Bernardmyo", "ဗားနဒ်မြို့"),
            ("Kyatpyin", "ကျပ်ပြင်"),
            ("Momeik", "မိုးမိတ်"),
            ("Mogok", "မိုးကုတ်"),
            ("gemstones", "ကျောက်မျက်ရတနာများ"),
            ("gemstone", "ကျောက်မျက်ရတနာ"),
            ("ruby", "ပတ္တမြား"), ("sapphire", "နီလာ"),
            ("spinel", "စပင်နယ်"), ("peridot", "ပြောင်ခေါင်းစိမ်း"),
            ("garnet", "ဥဒေါင်ကျောက်"),
            ("tourmaline", "ဖရဲအူ"), ("painite", "ပိန်းနိုက်"),
            ("corundum", "ကိုရန်းဒမ်"), ("jadeite", "ဂျိတ်ဒိုက်"),
            ("jade", "ကျောက်စိမ်း"), ("diamond", "စိန်"),
            ("emerald", "မြ"), ("pearl", "ပုလဲ"),
            ("amethyst", "ခရမ်းစွဲ"), ("topaz", "ဥဿဖယား"),
            ("unheated", "အပူမပေးထား"),
            ("untreated", "ပြုပြင်မထား"),
            ("clarity", "ကြည်လင်မှု"),
            ("carat", "ကရက်"), ("carats", "ကရက်"),
            ("necklace", "ဆွဲကြိုး"), ("earrings", "နားကပ်"),
            ("pendant", "ဆွဲသီး"), ("bracelet", "လက်ကောက်"),
            ("jewellery", "လက်ဝတ်ရတနာ"),
            ("jewelry", "လက်ဝတ်ရတနာ"),
            ("Demographics", "လူဦးရေဆိုင်ရာ"),
            ("District", "ခရိုင်"), ("Township", "မြို့နယ်"),
            ("certificate", "လက်မှတ်"),
            ("Burma", "မြန်မာ")]:
        text = _sub(rf"\b{re.escape(loan)}\b", word, text, flags=re.I)
    for abbr, word in [("GIA", "ဂျီအိုင်အေ"),
                       ("AIGS", "အေအိုင်ဂျီအက်စ်"),
                       ("SSEF", "အက်စ်အက်စ်အီးအက်ဖ်")]:
        text = _sub(rf"\b{abbr}\b", word, text)
    # Carat abbreviation anchored to a number (5.02 ct, 2 ct) only.
    text = _sub(r"(?<=\d|[\u1000-\u109f])\s*ct\b", " ကရက်", text,
                  flags=re.I)
    # Origin label on a gem certificate (origin: Burma).
    text = _sub(r"\borigin(?=\s*:)", "မူရင်းဒေသ", text, flags=re.I)
    # Inle labels (round 21, အင်းလေးကန် article culture/festival/
    # geology sections + English infobox/travel labels): spoken
    # Burmese, voice only. Long phrases first; bare "lake"/"state"/
    # "people" stay Latin as too generic alone.
    for loan, word in [
            ("Man and the Biosphere Reserve",
             "လူသားနှင့် ဇီဝအဝန်းအဝိုင်း နယ်မြေ"),
            ("Biosphere Reserve", "ဇီဝအဝန်းအဝိုင်း နယ်မြေ"),
            ("jumping cats monastery", "ကြောင်ခုန်ကျောင်း"),
            ("Phaung Daw U", "ဖောင်တော်ဦး"),
            ("Hpaung Daw U", "ဖောင်တော်ဦး"),
            ("Phaung Daw Oo", "ဖောင်တော်ဦး"),
            ("Nga Phe Kyaung", "ငါးဖယ်ချောင်း"),
            ("Shwe Indein", "ရွှေအင်းတိန်"),
            ("Inle Lake", "အင်းလေးကန်"),
            ("Inlay Lake", "အင်းလေးကန်"),
            ("Shan State", "ရှမ်းပြည်နယ်"),
            ("Shan Hills", "ရှမ်းတောင်တန်း"),
            ("leg-rowing", "ခြေထောက်လှော်ခြင်း"),
            ("leg rowing", "ခြေထောက်လှော်ခြင်း"),
            ("floating gardens", "ရေပေါ်စိုက်ခင်း"),
            ("floating garden", "ရေပေါ်စိုက်ခင်း"),
            ("floating islands", "ကျွန်းမျောများ"),
            ("floating island", "ကျွန်းမျော"),
            ("floating market", "ရေပေါ်ဈေး"),
            ("stilt houses", "ရေပေါ်အိမ်များ"),
            ("stilt house", "ရေပေါ်အိမ်"),
            ("long-tail boat", "စက်လှေ"),
            ("longtail boat", "စက်လှေ"),
            ("boat station", "လှေဆိပ်"),
            ("boat tour", "လှေခရီး"),
            ("tourist zone", "ခရီးသွားဇုန်"),
            ("bird watching", "ငှက်ကြည့်ခြင်း"),
            ("hot springs", "ရေပူစမ်း"),
            ("hot spring", "ရေပူစမ်း"),
            ("weaving village", "ယက္ကန်းရွာ"),
            ("endemic species", "ဒေသရင်းမျိုးစိတ်"),
            ("water hyacinth", "ဗေဒါ"),
            ("tectonic origin", "တက်တိုးနစ်ဖြစ်တည်မှု"),
            ("fault lines", "ပြတ်ရွေ့ကြောများ"),
            ("fault line", "ပြတ်ရွေ့ကြော"),
            ("surface area", "မျက်နှာပြင်ဧရိယာ"),
            ("htamin gyin", "ထမင်းချဉ်"),
            ("hnapyan gyaw", "နှစ်ပြန်ကြော်"),
            ("nga hpein", "ငါးဖိန်း"),
            ("Nyaungshwe", "ညောင်ရွှေ"),
            ("Nyaung Shwe", "ညောင်ရွှေ"),
            ("Taunggyi", "တောင်ကြီး"),
            ("Heho", "ဟဲဟိုး"),
            ("Indein", "အင်းတိန်"),
            ("Intha", "အင်းသား"),
            ("Pa-O", "ပအိုဝ်"),
            ("Danu", "ဓနု"),
            ("Taungyo", "တောင်ရိုး"),
            ("Inle", "အင်းလေး"),
            ("Inlay", "အင်းလေး"),
            ("polymictic", "ပိုလီမစ်တစ်"),
            ("graben", "ဂရာဘန်"),
            ("karst", "ကာ့စ်"),
            ("limestone", "ထုံးကျောက်"),
            ("Ramsar site", "ရမ်ဆာနယ်မြေ"),
            ("Ramsar", "ရမ်ဆာ"),
            ("silversmith", "ငွေပန်းထိမ်"),
            ("cheroot", "ဆေးပေါ့လိပ်"),
            ("airport", "လေဆိပ်"),
            ("jetty", "လှေဆိပ်"),
            ("festival", "ပွဲတော်"),
            ("depth", "အနက်")]:
        text = _sub(rf"\b{re.escape(loan)}\b", word, text, flags=re.I)
    # Burmese tofu labels (round 27, Wikipedia "Burmese tofu"):
    # spoken Burmese, voice only. Long phrases first, and before
    # the Mohinga block so "tofu fritters" is not eaten as
    # "tofu အကြော်" and before "byaw" (ဗျော) below. Bare
    # "tofu"/"rice"/"salad" stay Latin: bare tofu alone is
    # ambiguous (တို့ဖူး chickpea vs ပဲပြား soy), compounds
    # convert. "won ta hpo" (ဝမ်တဖိုး) is phonetic, pending
    # native-ear confirmation.
    for loan, word in [
            ("Burmese tofu salad", "တို့ဖူးသုပ်"),
            ("Burmese tofu crackers", "တို့ဖူးခြောက်"),
            ("Burmese tofu fritters", "တို့ဖူးကြော်"),
            ("Burmese tofu", "တို့ဖူး"),
            ("Shan tofu salad", "ရှမ်းတို့ဖူးသုပ်"),
            ("Shan tofu", "ရှမ်းတို့ဖူး"),
            ("Chinese tofu", "ပဲပြား"),
            ("stinky tofu", "ဆီတို့ဖူး"),
            ("tofu salad", "တို့ဖူးသုပ်"),
            ("tofu fritters", "တို့ဖူးကြော်"),
            ("tofu crackers", "တို့ဖူးခြောက်"),
            ("rice tofu", "ဆန်တဖိုး"),
            ("warm tofu", "တို့ဖူးနွေး"),
            ("soft tofu", "တို့ဖူးပျော့"),
            ("to hpu gyaw thouk", "တို့ဖူးကြော်သုပ်"),
            ("to hpu gyauk kyaw", "တို့ဖူးခြောက်ကြော်"),
            ("to hpu gyauk", "တို့ဖူးခြောက်"),
            ("to hpu gyaw", "တို့ဖူးကြော်"),
            ("to hpu thouk", "တို့ဖူးသုပ်"),
            ("to hpu thoke", "တို့ဖူးသုပ်"),
            ("to hpu nway", "တို့ဖူးနွေး"),
            ("to hpu byaw", "တို့ဖူးပျော့"),
            ("to hpu gyet", "တို့ဖူးချက်"),
            ("si to hpu", "ဆီတို့ဖူး"),
            ("won ta hpo", "ဝမ်တဖိုး"),
            ("hsan ta hpo", "ဆန်တဖိုး"),
            ("hsan to hpu", "ဆန်တဖိုး"),
            ("pe bya", "ပဲပြား"),
            ("pe hmont", "ပဲမှုန့်"),
            ("hsan hmont", "ဆန်မှုန့်"),
            ("mont hmont", "မုန့်မှုန့်"),
            ("kala be", "ကုလားပဲ"),
            ("zadaw be", "စားတော်ပဲ"),
            ("chana dal", "ကုလားပဲ"),
            ("besan flour", "ကုလားပဲမှုန့်"),
            ("yellow split peas", "စားတော်ပဲ"),
            ("split peas", "ပဲခြမ်း"),
            ("soy milk", "ပဲနို့"),
            ("beancurd", "ပဲပြား"),
            ("bean curd", "ပဲပြား"),
            ("glutinous rice", "ကောက်ညှင်း"),
            ("kauk hnyin baung", "ကောက်ညှင်းပေါင်း"),
            ("kauk hnyin", "ကောက်ညှင်း"),
            ("nan gyi thouk", "နန်းကြီးသုပ်"),
            ("nan gyi thoke", "နန်းကြီးသုပ်"),
            ("Shan khauk swe", "ရှမ်းခေါက်ဆွဲ"),
            ("Shan noodles", "ရှမ်းခေါက်ဆွဲ"),
            ("pickled mustard greens", "မုန်ညင်းချဉ်"),
            ("monnyingyin", "မုန်ညင်းချဉ်"),
            ("peanut oil", "မြေပဲဆီ"),
            ("dark soy sauce", "ပဲငံပြာရည်အနက်"),
            ("soy sauce", "ပဲငံပြာရည်"),
            ("rice vinegar", "ဆန်ရှာလကာရည်"),
            ("Yunnan", "ယူနန်"),
            ("polenta", "ပိုလင်တာ"),
            ("besan", "ကုလားပဲမှုန့်"),
            ("to hpu", "တို့ဖူး"),
            ("tohu", "တို့ဖူး")]:
        text = _sub(rf"\b{re.escape(loan)}\b", word, text, flags=re.I)
    # Longyi labels (round 25, Wikipedia "Longyi"): spoken
    # Burmese, voice only. Long phrases first; "Mon longyi" must
    # win before the weekday table reads bare "Mon" as Monday.
    # Bare "silk"/"cotton"/"skirt" stay Latin as too generic.
    for loan, word in [
            ("paso hkadaung kyaik", "ပုဆိုးခါးတောင်းကျိုက်"),
            ("taungshay paso", "တောင်ရှည်ပုဆိုး"),
            ("Bangauk paso", "ဘန်ကောက်ပုဆိုး"),
            ("Kala paso", "ကုလားပုဆိုး"),
            ("Kaka zin", "ကာကာဇင်"),
            ("a htet sint", "အထက်ဆင့်"),
            ("Mon longyi", "မွန်လုံချည်"),
            ("Rakhine longyi", "ရခိုင်လုံချည်"),
            ("Kachin longyi", "ကချင်လုံချည်"),
            ("Inle longyi", "အင်းလေးလုံချည်"),
            ("Yaw longyi", "ယောလုံချည်"),
            ("Seikkhun longyi", "စိတ္တခွန်လုံချည်"),
            ("Dawei longyi", "ထားဝယ်လုံချည်"),
            ("Zin Me longyi", "ဇင်းမယ်လုံချည်"),
            ("yei le", "ရေလဲ"),
            ("zat pwe", "ဇာတ်ပွဲ"),
            ("Chiang Mai", "ချင်းမိုင်"),
            ("htamein", "ထဘီ"),
            ("htamain", "ထဘီ"),
            ("acheik", "အချိတ်"),
            ("pahso", "ပုဆိုး"),
            ("paso", "ပုဆိုး"),
            ("putso", "ပုဆိုး"),
            ("batik", "ပါတိတ်"),
            ("sarong", "ဆာရောင်"),
            ("dhoti", "ဒိုတီ"),
            ("georgette", "ဂျော်ဂျက်"),
            ("satin", "ဆာတင်"),
            ("crepe", "ကရစ်"),
            ("calico", "ကာလီကို"),
            ("mercerised", "မာစရိုက်"),
            ("mercerized", "မာစရိုက်")]:
        text = _sub(rf"\b{re.escape(loan)}\b", word, text, flags=re.I)
    # Mohinga labels (round 26, Wikipedia "Mohinga"): spoken
    # Burmese, voice only. Long phrases first; "Mon mohinga"
    # must win before the weekday table reads bare "Mon" as
    # Monday, and capitalised "In mohinga" (အင်း) must never
    # eat the preposition in "in mohinga". Bare "soup"/"fish"/
    # "breakfast" stay Latin as too generic alone.
    text = _sub(r"\bIn mohinga\b", "အင်းမုန့်ဟင်းခါး", text)
    for loan, word in [
            ("Myaungmya Daw Cho", "မြောင်းမြ ဒေါ်ချို"),
            ("Bogalay Daw Nyo", "ဘိုကလေး ဒေါ်ညို"),
            ("tawchet mohinga", "တောချက်မုန့်ဟင်းခါး"),
            ("Rakhine mohinga", "ရခိုင်မုန့်ဟင်းခါး"),
            ("Bogale mohinga", "ဘိုကလေးမုန့်ဟင်းခါး"),
            ("Bogalay mohinga", "ဘိုကလေးမုန့်ဟင်းခါး"),
            ("Myaungmya mohinga", "မြောင်းမြမုန့်ဟင်းခါး"),
            ("Pyapon mohinga", "ဖျာပုံမုန့်ဟင်းခါး"),
            ("Pathein mohinga", "ပုသိမ်မုန့်ဟင်းခါး"),
            ("Yangon mohinga", "ရန်ကုန်မုန့်ဟင်းခါး"),
            ("Hinthada mohinga", "ဟင်္သာတမုန့်ဟင်းခါး"),
            ("Madauk mohinga", "မဒေါက်မုန့်ဟင်းခါး"),
            ("Nyaunglebin mohinga", "ညောင်လေးပင်မုန့်ဟင်းခါး"),
            ("Pyuntaza mohinga", "ပြွန်တန်ဆာမုန့်ဟင်းခါး"),
            ("Taungoo mohinga", "တောင်ငူမုန့်ဟင်းခါး"),
            ("Dawei mohinga", "ထားဝယ်မုန့်ဟင်းခါး"),
            ("Kayin mohinga", "ကရင်မုန့်ဟင်းခါး"),
            ("Mawlamyine mohinga", "မော်လမြိုင်မုန့်ဟင်းခါး"),
            ("Mon mohinga", "မွန်မုန့်ဟင်းခါး"),
            ("Thaton mohinga", "သထုံမုန့်ဟင်းခါး"),
            ("Anya mohinga", "အညာမုန့်ဟင်းခါး"),
            ("mont hin gar", "မုန့်ဟင်းခါး"),
            ("mohinga zun", "မုန့်ဟင်းခါးဇွန်း"),
            ("mont hin", "မုန့်ဟင်း"),
            ("mont di", "မုန့်တီ"),
            ("mont ti", "မုန့်တီ"),
            ("Lower Myanmar", "မြန်မာနိုင်ငံ အောက်ပိုင်း"),
            ("Upper Myanmar", "မြန်မာနိုင်ငံ အထက်ပိုင်း"),
            ("national dish", "အမျိုးသား အစားအစာ"),
            ("rice vermicelli", "မုန့်ဖတ်"),
            ("chickpea flour", "ကုလားပဲမှုန့်"),
            ("gram flour", "ကုလားပဲမှုန့်"),
            ("banana stem", "ငှက်ပျောအူ"),
            ("fish paste", "ငါးပိ"),
            ("fish sauce", "ငံပြာရည်"),
            ("black pepper", "ငရုတ်ကောင်း"),
            ("pickled jujube", "ဇီးချဉ်"),
            ("pickled jujubes", "ဇီးချဉ်"),
            ("bean sprouts", "ပဲပင်ပေါက်"),
            ("green beans", "ပဲသီး"),
            ("Pyu city-states", "ပျူ မြို့ပြနိုင်ငံများ"),
            ("Pyu city states", "ပျူ မြို့ပြနိုင်ငံများ"),
            ("Bago Region", "ပဲခူးတိုင်း"),
            ("Chin State", "ချင်းပြည်နယ်"),
            ("Kayin State", "ကရင်ပြည်နယ်"),
            ("Mon State", "မွန်ပြည်နယ်"),
            ("Rakhine State", "ရခိုင်ပြည်နယ်"),
            ("U Ponnya", "ဦးပုည"),
            ("U Min", "ဦးမင်း"),
            ("Bagyidaw", "ဘကြီးတော်"),
            ("Konbaung", "ကုန်းဘောင်"),
            ("alinga", "အလင်္ကာ"),
            ("lemongrass", "စပါးလင်"),
            ("catfish", "ငါးခူ"),
            ("hilsa", "ငါးသလောက်"),
            ("ngapi", "ငါးပိ"),
            ("urad dal", "မတ်ပဲ"),
            ("youtiao", "အီကြာကွေး"),
            ("jaggery", "ထန်းလျက်"),
            ("turmeric", "နနွင်း"),
            ("cilantro", "နံနံပင်"),
            ("coriander", "နံနံပင်"),
            ("fritters", "အကြော်"),
            ("fritter", "အကြော်"),
            ("laksa", "လက်ဆာ"),
            ("mohinga", "မုန့်ဟင်းခါး"),
            ("mohnga", "မုန့်ဟင်းခါး"),
            ("Myaungmya", "မြောင်းမြ"),
            ("Nyaunglebin", "ညောင်လေးပင်"),
            ("Kyaukpadaung", "ကျောက်ပန်းတောင်း"),
            ("Mawlamyine", "မော်လမြိုင်"),
            ("Hinthada", "ဟင်္သာတ"),
            ("Pyuntaza", "ပြွန်တန်ဆာ"),
            ("Myingyan", "မြင်းခြံ"),
            ("Bogale", "ဘိုကလေး"),
            ("Bogalay", "ဘိုကလေး"),
            ("Pathein", "ပုသိမ်"),
            ("Pyapon", "ဖျာပုံ"),
            ("Taungoo", "တောင်ငူ"),
            ("Madauk", "မဒေါက်"),
            ("Thaton", "သထုံ"),
            ("Monywa", "မုံရွာ"),
            ("Wetlet", "ဝက်လက်"),
            ("Shwebo", "ရွှေဘို"),
            ("Rakhine", "ရခိုင်"),
            ("Dawei", "ထားဝယ်"),
            ("Kayin", "ကရင်"),
            ("Bago", "ပဲခူး")]:
        text = _sub(rf"\b{re.escape(loan)}\b", word, text, flags=re.I)
    # Lethwei labels (round 22, Wikipedia "Lethwei" infobox/
    # history/rules): spoken Burmese, voice only. "Mon State"
    # must run before the weekday table, where bare "Mon" is
    # Monday. Long phrases first; bare "boxing"/"round"/"draw"
    # stay Latin as too generic alone.
    for loan, word in [
            ("Myanmar Traditional Lethwei Federation",
             "မြန်မာ့ရိုးရာ လက်ဝှေ့အဖွဲ့ချုပ်"),
            ("World Lethwei Championship",
             "ကမ္ဘာ့လက်ဝှေ့ ချန်ပီယံရှစ်"),
            ("Golden Belt Championship",
             "ရွှေခါးပတ် ချန်ပီယံရှစ်"),
            ("Art of Nine Limbs", "အင်္ဂါကိုးပါး အနုပညာ"),
            ("Burmese boxing", "မြန်မာ့ရိုးရာ လက်ဝှေ့"),
            ("ONE Championship", "ဝမ်းချန်ပီယံရှစ်"),
            ("Flagship Tournament", "အလံလုပွဲ"),
            ("paso hkadaung kyaik", "ပုဆိုးခါးတောင်းကျိုက်"),
            ("full-contact", "အပြည့်အဝ ထိတွေ့ထိုးသတ်မှု"),
            ("combat sport", "တိုက်ခိုက်ရေး အားကစား"),
            ("Kayin State", "ကရင်ပြည်နယ်"),
            ("Karen State", "ကရင်ပြည်နယ်"),
            ("Mon State", "မွန်ပြည်နယ်"),
            ("Kyar Ba Nyein", "ကျားဘငြိမ်း"),
            ("Tun Tun Min", "ထွန်းထွန်းမင်း"),
            ("Dave Leduc", "ဒေ့ဗ် လီဒတ်"),
            ("lekkha moun", "လက်ခမောင်း"),
            ("Lethwei yay", "လက်ဝှေ့ရေး"),
            ("han yay", "ဟန်ရေး"),
            ("yoe yar", "ရိုးရာ"),
            ("Htoe Kwin", "ထိုးကွင်း"),
            ("Let-hwei", "လက်ဝှေ့"),
            ("Lek Whay", "လက်ဝှေ့"),
            ("Lethwei", "လက်ဝှေ့"),
            ("Muay Thai", "မွေထိုင်း"),
            ("bareknuckle", "လက်သီးဗလာ"),
            ("headbutts", "ခေါင်းတိုက်ချက်များ"),
            ("headbutt", "ခေါင်းတိုက်ချက်"),
            ("knockout", "အလဲထိုး"),
            ("clinching", "ပူးကပ်ချုပ်ကိုင်ခြင်း"),
            ("groin protector", "ပေါင်ကြားအကာ"),
            ("gum shield", "သွားဖုံးအကာ"),
            ("sand pits", "သဲကွင်းများ"),
            ("sand pit", "သဲကွင်း"),
            ("thaing", "သိုင်း"),
            ("bando", "ဗန်တို"),
            ("banshay", "ဗန်ရှည်"),
            ("naban", "နပန်း"),
            ("longyi", "လုံချည်"),
            ("gauze", "ပတ်တီး"),
            ("hemp", "လျှော်ကြိုး"),
            ("referee", "ဒိုင်လူကြီး")]:
        text = _sub(rf"\b{re.escape(loan)}\b", word, text, flags=re.I)
    # Chinlone labels (round 23, Wikipedia "Chinlone"): spoken
    # Burmese, voice only. Long phrases first; bare "ball"/"team"/
    # "circle"/"sport" stay Latin as too generic alone. "Burma"
    # alone already became မြန်မာ above, so both forms are listed.
    for loan, word in [
            ("Australian Caneball Championships",
             "သြစတြေးလျ ခြင်းလုံး ချန်ပီယံရှစ်"),
            ("Burma Athletic Association",
             "မြန်မာအားကစား အဖွဲ့ချုပ်"),
            ("မြန်မာ Athletic Association",
             "မြန်မာအားကစား အဖွဲ့ချုပ်"),
            ("traditional national sport",
             "ရိုးရာ အမျိုးသား အားကစား"),
            ("national sport", "အမျိုးသား အားကစား"),
            ("hand-woven rattan", "လက်ရက် ကြိမ်"),
            ("hand woven rattan", "လက်ရက် ကြိမ်"),
            ("non-competitive", "ယှဉ်ပြိုင်မှုမရှိ"),
            ("noncompetitive", "ယှဉ်ပြိုင်မှုမရှိ"),
            ("performance-based", "ဖျော်ဖြေမှုအခြေပြု"),
            ("physical education", "ကာယပညာ"),
            ("closing ceremony", "ပိတ်ပွဲအခမ်းအနား"),
            ("opening ceremony", "ဖွင့်ပွဲအခမ်းအနား"),
            ("martial arts", "သိုင်းပညာ"),
            ("martial art", "သိုင်းပညာ"),
            ("sepak takraw", "ပိုက်ကျော်ခြင်း"),
            ("sepak raga", "ဆီပက်ရာဂါ"),
            ("hacky-sack", "ဟက်ကီဆက်"),
            ("hacky sack", "ဟက်ကီဆက်"),
            ("Mystic Ball", "မစ်စတစ်ဘော"),
            ("Supa Strikas", "စူပါစတြိုက်ကာ"),
            ("U Ah Yein", "ဦးအယိန်း"),
            ("SEA Games", "ဆီးဂိမ်း"),
            ("da cau", "ဒါကော"),
            ("wein kat", "ဝိုင်းခတ်"),
            ("wein-kat", "ဝိုင်းခတ်"),
            ("tapandaing", "တစ်ပင်တိုင်"),
            ("caneball", "ခြင်းလုံး"),
            ("cane ball", "ခြင်းလုံး"),
            ("Chinlone", "ခြင်းလုံး"),
            ("takraw", "တက်ခရော"),
            ("kator", "ကာတော်"),
            ("sipa", "စီပါ"),
            ("rattan", "ကြိမ်"),
            ("rulebook", "စည်းမျဉ်းစာအုပ်"),
            ("rule book", "စည်းမျဉ်းစာအုပ်"),
            ("Loikaw", "လွိုင်ကော်"),
            ("Canberra", "ကင်ဘာရာ"),
            ("Australian", "သြစတြေးလျ"),
            ("Australia", "သြစတြေးလျ")]:
        text = _sub(rf"\b{re.escape(loan)}\b", word, text, flags=re.I)
    # Music labels (round 24, Wikipedia "Music of Myanmar"):
    # spoken Burmese, voice only. Long phrases first; bare
    # "music"/"band"/"drum" stay Latin as too generic alone.
    # Time signatures are စည်း patterns, never fractions.
    for loan, word in [
            ("4/4 time signature", "နာရီစည်း"),
            ("2/4 time signature", "ဝါးလက်စည်း"),
            ("8/16 time signature", "ဝါးလက်အမြန်"),
            ("time signature", "စည်းချက်"),
            ("pyissin turiya", "ပဉ္စင်တူရိယာ"),
            ("hsaing waing", "ဆိုင်းဝိုင်း"),
            ("chauk lone bat", "ခြောက်လုံးပတ်"),
            ("chauk lon pat", "ခြောက်လုံးပတ်"),
            ("maung hsaing", "မောင်းဆိုင်း"),
            ("saung gauk", "စောင်းကောက်"),
            ("talaing than", "တလိုင်းသံ"),
            ("thachin gyi", "သချင်းကြီး"),
            ("lwan chin", "လွမ်းချင်း"),
            ("nat chin", "နတ်ချင်း"),
            ("myin gin", "မြင်းခင်း"),
            ("pat pyo", "ပတ်ပျိုး"),
            ("pat waing", "ပတ်ဝိုင်း"),
            ("kyi waing", "ကြေးဝိုင်း"),
            ("nat pwe", "နတ်ပွဲ"),
            ("twe-lone", "တွဲလုံး"),
            ("twe lone", "တွဲလုံး"),
            ("na-yi-se", "နာရီစည်း"),
            ("wa-let-se", "ဝါးလက်စည်း"),
            ("wa-let-a-myan", "ဝါးလက်အမြန်"),
            ("twenty-one", "နှစ်ဆယ့်တစ်"),
            ("twenty one", "နှစ်ဆယ့်တစ်"),
            ("Mahagita", "မဟာဂီတ"),
            ("Mahāgīta", "မဟာဂီတ"),
            ("Ayutthaya", "အယုဒ္ဓယ"),
            ("sidawgyi", "စည်တော်ကြီး"),
            ("sidaw", "စည်တော်"),
            ("hnegyi", "နှဲကြီး"),
            ("migyaung", "မိကျောင်း"),
            ("pattala", "ပတ္တလား"),
            ("thachin", "သချင်း"),
            ("yodaya", "ယိုးဒယား"),
            ("saung", "စောင်း"),
            ("palwe", "ပလွေ"),
            ("tayaw", "တယော"),
            ("bole", "ဘောလယ်"),
            ("byaw", "ဗျော"),
            ("hne", "နှဲ"),
            ("stereo", "စတီရီယို")]:
        text = _sub(rf"\b{re.escape(loan)}\b", word, text, flags=re.I)
    # "1,500 years (ago)": the count is spoken by the number rules
    # below, only the unit word needs Burmese here.
    text = _sub(r"(\d[\d,]*)\s+years\s+ago\b", r"\1 နှစ်အကြာက",
                text, flags=re.I)
    text = _sub(r"(\d[\d,]*)\s+years\b", r"\1 နှစ်", text, flags=re.I)
    # Pilgrimage/travel labels (Kyaiktiyo article infobox + trip
    # writing): spoken Burmese, voice only. "live" converts only
    # before လွှင့်, where it is the broadcast loanword, not the verb.
    for loan, word in [("Kyaiktiyo", "ကျိုက်ထီးရိုး"),
                       ("Golden Rock", "ရွှေကျောက်တုံး"),
                       ("pagoda", "စေတီတော်"),
                       ("Myanmar", "မြန်မာ"),
                       ("sect", "ဂိုဏ်း"),
                       ("entrance fee", "ဝင်ကြေး"),
                       ("camera fee", "ကင်မရာကြေး"),
                       ("per person", "တစ်ယောက်လျှင်"),
                       ("round trip", "အသွားအပြန်"),
                       ("one way", "အသွား"),
                       ("foreigner", "နိုင်ငံခြားသား"),
                       ("local", "ဒေသခံ"),
                       ("gold leaf", "ရွှေလွှာ"),
                       ("donation box", "အလှူခံပုံး"),
                       ("cable car", "ကေဘယ်ကား"),
                       ("pickup truck", "ပစ်ကပ်ကား"),
                       ("sunrise", "နေထွက်"),
                       ("sunset", "နေဝင်"),
                       ("view point", "ရှုမျှော်ခင်းနေရာ"),
                       ("viewpoint", "ရှုမျှော်ခင်းနေရာ"),
                       ("check-in", "ချက်အင်"),
                       ("check in", "ချက်အင်"),
                       ("booking", "ဘွတ်ကင်"),
                       ("hotel", "ဟိုတယ်"),
                       ("season", "ရာသီ"),
                       ("weekend", "ဝီကန့်"),
                       ("selfie", "ဆယ်ဖီ")]:
        text = _sub(rf"\b{loan}\b", word, text, flags=re.I)
    text = _sub(r"\blive(?=\s*လွှင့်)", "လိုက်ဖ်", text, flags=re.I)
    # Promo phrase is a deal, not arithmetic: buy 1 get 1 free.
    text = _sub(r"\bbuy\s+(\d+)\s+get\s+(\d+)(?:\s+free)?\b",
                  lambda m: (number_to_burmese(int(m.group(1)))
                             + " ခု ဝယ်၊ "
                             + number_to_burmese(int(m.group(2)))
                             + " ခု အခမဲ့"), text, flags=re.I)
    # Recipe/game labels: Step 1, Part 1, Level 5, step by step.
    text = _sub(r"\bstep by step\b", "တစ်ဆင့်ချင်း", text, flags=re.I)
    text = _sub(r"\bStep(?=\s+\d)", "အဆင့်", text)
    text = _sub(r"\bPart(?=\s+\d)", "အပိုင်း", text)
    text = _sub(r"\bLevel(?=\s+\d)", "လယ်ဗယ်", text)
    # A social @mention is spoken as the name; the @ is layout.
    # (An email @ is preceded by a word character and stays for the
    # အက် rule below.)
    text = _sub(r"(?<![\w.])@([A-Za-z][\w.]*)", r"\1", text)
    # ISBN / DOI are labels, digit by digit, never quantities or ranges:
    # ISBN 978-0-13-468599-1, DOI: 10.1000/xyz123.
    def _isbn(m: re.Match) -> str:
        groups = m.group(1).split("-")
        return "ISBN " + "၊ ".join(
            " ".join(_DIGIT_WORDS[int(d)] for d in g) for g in groups)
    text = _sub(r"\bISBN\s*(\d[\d-]*\d)\b", _isbn, text)
    def _doi(m: re.Match) -> str:
        body = _sub(r"\d+", lambda d: " " + " ".join(
            _DIGIT_WORDS[int(c)] for c in d.group(0)), m.group(1))
        return ("ဒီအိုအိုင် " + body.replace(".", " ဒေါ့ ")
                .replace("/", " စလက်ရှ် ").replace("-", "၊ "))
    text = _sub(r"\bDOI:\s*(\S+)", _doi, text, flags=re.I)
    # IP address 192.168.1.1: four dotted groups joined by ဒေါ့,
    # never a chain of decimals. (A 4-part version reads the same.)
    text = _sub(
        r"\b(\d{1,3})\.(\d{1,3})\.(\d{1,3})\.(\d{1,3})\b",
        lambda m: " ဒေါ့ ".join(number_to_burmese(int(g))
                                 for g in m.groups()), text)
    # a.m./p.m. prove a clock hour: 7 p.m., 7:30 a.m.
    text = _sub(r"\b(\d{1,2}(?::\d{2})?)\s*a\.m\.", r"\1 AM", text,
                  flags=re.I)
    text = _sub(r"\b(\d{1,2}(?::\d{2})?)\s*p\.m\.", r"\1 PM", text,
                  flags=re.I)
    # Score/rating slash is "out of", never a fraction: ရမှတ် 85/100,
    # rating 4.5/5. A true fraction (1/2) keeps its ပုံ reading.
    def _score(m: re.Match) -> str:
        num = (_decimal_words(m.group(2)) if "." in m.group(2)
               else number_to_burmese(int(m.group(2))))
        return (m.group(1) + " " + number_to_burmese(int(m.group(3)))
                + " မှာ " + num)
    text = _sub(r"(ရမှတ်|အမှတ်|rating|score)\s*(\d+(?:\.\d+)?)/(\d+)\b",
                  _score, text, flags=re.I)
    text = _sub(r"\b(\d+\.\d+)/(\d+)\b",
                  lambda m: (number_to_burmese(int(m.group(2))) + " မှာ "
                             + _decimal_words(m.group(1))), text)
    # Season/episode code and quantity xN: S02E03, အရေအတွက် x5.
    text = _sub(r"\bS(\d{1,2})E(\d{1,3})\b",
                  lambda m: (f"အတွဲ {number_to_burmese(int(m.group(1)))} "
                             f"အပိုင်း {number_to_burmese(int(m.group(2)))}"),
                  text)
    text = _sub(r"\bx(\d+)\b",
                  lambda m: number_to_burmese(int(m.group(1))) + " ခု", text)
    # Masked account/card tail: ****1234 read digit by digit.
    text = _sub(r"\*{2,}(\d+)",
                  lambda m: ("နောက်ဆုံးဂဏန်း " + " ".join(
                      _DIGIT_WORDS[int(d)] for d in m.group(1))), text)
    # ID/passport numbers are labels, digit by digit, never quantities.
    text = _sub(r"\b(passport|ID|OTP|PIN)\s+([A-Z]{0,3})(\d{4,})\b",
                  lambda m: (m.group(1) + " " + (m.group(2) + " " if m.group(2) else "")
                             + " ".join(_DIGIT_WORDS[int(d)]
                                        for d in m.group(3))),
                  text, flags=re.I)
    # International phone, any country code: +66 62 663 9579,
    # +81 90 1234 5678, +1 415 555 0132 — digit by digit, before the
    # space-thousands rule can join the groups into one huge quantity.
    def _intl_phone(m: re.Match) -> str:
        digits = _sub(r"\D", "", m.group(0))
        if len(digits) < 7:
            return m.group(0)
        return " ".join(_DIGIT_WORDS[int(d)] for d in digits)
    text = _sub(r"(?<!\d)\+\d{1,3}(?:[ -]\d{1,4}){2,}\b", _intl_phone, text)
    text = _sub(r"(?<!\d)\+\d{10,15}\b", _intl_phone, text)
    # Space-separated thousands (Mandalay infobox: လူဦးရေ ၁ ၂၂၅ ၅၅၃).
    # First group 1-2 digits and not leading-zero, so a spaced phone
    # (09 123 456 789) and a list (100 200 300) are never joined.
    text = _sub(r"(?<!\d)(?<![0-9] )([1-9]\d?)((?: \d{3}){2,})\b",
                  lambda m: m.group(1) + m.group(2).replace(" ", ""), text)
    # Time-zone offsets (Mandalay infobox: MST (UTC+6:30), GMT+7, UTC-5):
    # the offset is a duration, never a clock time or a minus.
    def _tz(m: re.Match) -> str:
        sign = "အပေါင်း" if m.group(2) == "+" else "အနုတ်"
        hour = int(m.group(3))
        minute = int(m.group(4)) if m.group(4) else 0
        out = f"ယူတီစီ {sign} {number_to_burmese(hour)}နာရီ"
        if minute == 30:
            out += "ခွဲ"
        elif minute:
            out += f" {number_to_burmese(minute)}မိနစ်"
        return out
    # Spelled-out offset (Bagan infobox: UTC+ ၆ နာရီ ၃၀ မိနစ်) — the
    # compact rule below would leave a doubled နာရီ.
    text = _sub(r"\b(UTC|GMT)\s*([+-])\s*(\d{1,2})\s*နာရီ"
                  r"(?:\s*(\d{1,2})\s*မိနစ်)?", _tz, text)
    # Dotted offset (Mogok infobox: UTC+6.30) is the same duration.
    text = _sub(r"\b(UTC|GMT)\s*([+-])\s*(\d{1,2})(?:[:.](\d{2}))?\b",
                  _tz, text)
    # Offset range tail (ASEAN infobox: UTC +06:30 to +09:00) and
    # plain number ranges written with "to" (9 to 5): မှ, and the
    # second offset keeps its အပေါင်း.
    # The first offset is already Burmese words by now (…နာရီခွဲ to
    # +09:00), so the left anchor accepts those endings too.
    text = _sub(r"([\d:]|နာရီ|ခွဲ|မိနစ်)\s+to\s+(?=\+?\d)", r"\1မှ ",
                  text)
    text = _sub(r"(?<=\s)\+(?=\d{1,2}:\d{2})", "အပေါင်း ", text)
    # Fiscal periods: FY2026, 2026/27 ဘဏ္ဍာနှစ်, Q1, H1.
    text = _sub(r"\bFY\s*(\d{4})\b",
                  lambda m: f"ဘဏ္ဍာနှစ် {number_to_burmese(int(m.group(1)))}",
                  text)
    text = _sub(r"\b(20\d\d)/(\d{2})\b(?=\s*ဘဏ္ဍာနှစ်)",
                  lambda m: (f"{number_to_burmese(int(m.group(1)))} "
                             f"{number_to_burmese(int(m.group(2)))}"), text)
    _quarter = {"1": "ပထမ", "2": "ဒုတိယ", "3": "တတိယ", "4": "စတုတ္ထ"}
    text = _sub(r"\bQ([1-4])\b",
                  lambda m: _quarter[m.group(1)] + " သုံးလပတ်", text)
    text = _sub(r"\bH([12])\b(?=\s*\d{4})",
                  lambda m: ("ပထမ" if m.group(1) == "1" else "ဒုတိယ")
                  + " နှစ်ဝက်", text)
    text = _sub(r"\bH1/H2\b", "ပထမ နှစ်ဝက် နှင့် ဒုတိယ နှစ်ဝက်", text)
    # Bare fiscal/academic year 2026/27 (second part is the next year),
    # never a fraction. Other year/NN shapes stay fractions.
    def _fiscal_year(m: re.Match) -> str:
        year, tail = int(m.group(1)), int(m.group(2))
        if tail not in (year % 100, (year + 1) % 100):
            return m.group(0)
        return (f"ဘဏ္ဍာနှစ် {number_to_burmese(year)} "
                f"{number_to_burmese(tail)}")
    text = _sub(r"\b(20\d\d)/(\d{2})\b", _fiscal_year, text)
    # Decade and century: 1990s, 21st century.
    text = _sub(r"\b(\d{4})s\b",
                  lambda m: number_to_burmese(int(m.group(1)))
                  + " ပြည့်နှစ်များ", text)
    _century_ord = {"1": "ပထမ", "2": "ဒုတိယ", "3": "တတိယ", "4": "စတုတ္ထ",
                    "5": "ပဉ္စမ", "6": "ဆဋ္ဌမ", "7": "သတ္တမ", "8": "အဋ္ဌမ",
                    "9": "နဝမ", "10": "ဒသမ"}
    text = _sub(
        r"\b(\d+)(?:st|nd|rd|th)\s+century\b",
        lambda m: _century_ord.get(
            m.group(1), number_to_burmese(int(m.group(1))) + "မြောက်")
        + " ရာစု", text, flags=re.I)
    # Blood pressure is two numbers, never a fraction: 120/80 mmHg.
    text = _sub(r"\b(\d{2,3})/(\d{2,3})\s*mmHg\b",
                  lambda m: (f"{number_to_burmese(int(m.group(1)))} "
                             f"{number_to_burmese(int(m.group(2)))} "
                             "မီလီမီတာ မာကျူရီ"), text)
    text = _sub(r"(သွေးပေါင်[^0-9]{0,12})(\d{2,3})/(\d{2,3})\b",
                  lambda m: (m.group(1)
                             + f"{number_to_burmese(int(m.group(2)))} "
                             + number_to_burmese(int(m.group(3)))), text)
    text = _sub(r"\bSpO2\b", "အက်စ်ပီအိုတူး", text)
    # Per-unit rates/density (Mandalay infobox: ၇၅၀၀/km ၂, 19000/sq mi;
    # also $50/day, 100 km/day, 5000 ကျပ်/နေ့). Before fraction/currency
    # rules can eat the slash or the number.
    _per = {"km2": "တစ်စတုရန်းကီလိုမီတာလျှင်", "km 2": "တစ်စတုရန်းကီလိုမီတာလျှင်",
            "sq mi": "တစ်စတုရန်းမိုင်လျှင်", "sq km": "တစ်စတုရန်းကီလိုမီတာလျှင်",
            "m2": "တစ်စတုရန်းမီတာလျှင်", "sq ft": "တစ်စတုရန်းပေလျှင်",
            "day": "တစ်နေ့လျှင်", "hour": "တစ်နာရီလျှင်",
            "month": "တစ်လလျှင်", "year": "တစ်နှစ်လျှင်",
            "week": "တစ်ပတ်လျှင်", "person": "တစ်ယောက်လျှင်"}
    _per_re = "|".join(sorted(_per, key=len, reverse=True))
    _sym = {"$": "ဒေါ်လာ ", "€": "ယူရို ", "£": "ပေါင် ", "฿": "ဘတ် "}
    text = _sub(rf"([$€£฿])?\s*(\d+(?:\.\d+)?)\s*/\s*({_per_re})\b",
                  lambda m: (_sym.get(m.group(1), "")
                             + (_decimal_words(m.group(2)) if "." in m.group(2)
                                else number_to_burmese(int(m.group(2))))
                             + " " + _per[m.group(3)]), text)
    _unit_word = {"km": "ကီလိုမီတာ", "m": "မီတာ", "mi": "မိုင်",
                  "ft": "ပေ", "kg": "ကီလိုဂရမ်", "L": "လီတာ"}
    text = _sub(rf"(\d+(?:\.\d+)?)\s*(km|mi|ft|kg|m|L)\s*/\s*({_per_re})\b",
                  lambda m: ((_decimal_words(m.group(1)) if "." in m.group(1)
                              else number_to_burmese(int(m.group(1))))
                             + " " + _unit_word[m.group(2)]
                             + " " + _per[m.group(3)]), text)
    text = _sub(r"([\u1000-\u109f])\s*/\s*(နေ့|လ|နှစ်|နာရီ|ယောက်)"
                  r"(?=$|[\s.,;:!?)\]])",
                  r"\1 တစ်\g<2>လျှင်", text)
    # Currency-code rate: 50 USD/month.
    _code_word = {"USD": "ဒေါ်လာ", "MMK": "ကျပ်", "THB": "ဘတ်",
                  "SGD": "စင်ကာပူဒေါ်လာ", "EUR": "ယူရို", "JPY": "ယန်း"}
    text = _sub(rf"(\d+(?:\.\d+)?)\s*(USD|MMK|THB|SGD|EUR|JPY)\s*/\s*({_per_re})\b",
                  lambda m: ((_decimal_words(m.group(1)) if "." in m.group(1)
                              else number_to_burmese(int(m.group(1))))
                             + " " + _code_word[m.group(2)]
                             + " " + _per[m.group(3)]), text)
    # Seat/gate labels keep their letter: Gate 12A is not 12 ampere.
    text = _sub(r"\b(Gate|Seat)\s*(\d+)([A-Z])\b", r"\1 \2" + "\ue001" + r"\3", text)
    text = _sub(r"(တိုက်ခန်း|အခန်း|ခုံ)\s*(\d+)([A-Z])\b",
                  r"\1 \2" + "\ue001" + r"\3", text)
    # Letter-grade plus and connector names: အဆင့် A+, USB-C, Wi-Fi 6E.
    text = _sub(r"(အဆင့်|grade)\s*([A-F])\+",
                  r"\1 \2 အပေါင်း", text, flags=re.I)
    text = _sub(r"\b([A-Z]{2,})-([A-Z])\b", r"\1 \2", text)
    text = _sub(r"\b6E\b", "ခြောက် E", text)
    # IP rating / protocol version and electrical phase: IP68, IPv4,
    # 3-phase — the number is a label, spoken after its name.
    text = _sub(r"\bIP(\d+)\b", r"အိုင်ပီ \1", text)
    text = _sub(r"\bIPv(\d)\b",
                  lambda m: "အိုင်ပီ ဗွီ " + _DIGIT_WORDS[int(m.group(1))], text)
    text = _sub(r"(\d)-phase\b", r"\1 ဖေ့စ်", text, flags=re.I)
    # Class label: Grade 10 is အတန်း, not a spoken English word.
    text = _sub(r"\bGrade(?=\s+\d)", "အတန်း", text, flags=re.I)
    # Flight/plate codes read digit by digit: 8M333, VZ822, 5G-1234.
    def _code_digits(digits: str) -> str:
        return " ".join(_DIGIT_WORDS[int(d)] for d in digits)
    text = _sub(r"\b(\d)([A-Z])(\d{3})\b",
                  lambda m: (_DIGIT_WORDS[int(m.group(1))] + " " + m.group(2)
                             + " " + _code_digits(m.group(3))), text)
    text = _sub(r"\b([A-Z]{2})(\d{3,4})\b",
                  lambda m: m.group(1) + " " + _code_digits(m.group(2)), text)
    text = _sub(r"\b(\d[A-Z]|[A-Z]{1,3})-(\d{3,5})\b",
                  lambda m: m.group(1) + " " + _code_digits(m.group(2)), text)
    # Product/model codes: A4, B12, S24, PS5, H1N1 — the letter is
    # spoken by name, the number as a number. Flight codes (VZ822)
    # and IP68 were already consumed above; Gate 12A is digit-first.
    _letter = {"A": "အေ", "B": "ဘီ", "C": "စီ", "D": "ဒီ", "E": "အီး",
               "F": "အက်ဖ်", "G": "ဂျီ", "H": "အိတ်ချ်", "I": "အိုင်",
               "J": "ဂျေ", "K": "ကေ", "L": "အယ်လ်", "M": "အမ်",
               "N": "အင်", "O": "အို", "P": "ပီ", "Q": "ကျူ", "R": "အာ",
               "S": "အက်စ်", "T": "တီ", "U": "ယူ", "V": "ဗွီ",
               "W": "ဒဗလျူ", "X": "အိတ်စ်", "Y": "ဝိုင်", "Z": "ဇက်ဒ်"}
    text = _sub(
        r"\b([A-Z])(\d)([A-Z])(\d)\b",
        lambda m: (_letter[m.group(1)] + " " + m.group(2) + " "
                   + _letter[m.group(3)] + " " + m.group(4)), text)
    text = _sub(
        r"\b([A-Z]{1,2})(\d{1,2})\b",
        lambda m: "".join(_letter[c] for c in m.group(1)) + " "
        + m.group(2), text)
    # Burmese word hyphen digit (ကိုဗစ်-19) is a label join, not minus.
    text = _sub(r"([\u1000-\u109f])-(?=\d)", r"\1 ", text)
    # Spoken acronym hyphen letter (USB-C -> ယူအက်စ်ဘီ စီ).
    text = _sub(r"([\u1000-\u109f])-([A-Z])\b",
                  lambda m: m.group(1) + " " + _letter[m.group(2)], text)
    # USSD codes: *123# digit by digit, symbols spoken.
    text = _sub(r"\*(\d+)#",
                  lambda m: "ကြယ်ပွင့် " + _code_digits(m.group(1)) + " ဟက်ရှ်",
                  text)
    # Exact-price suffix and neighbouring currencies: 1,500/- Rs. 500 Tk 500.
    text = _sub(r"(\d)/-", r"\1", text)
    text = _sub(r"\bRs\.?\s*(?=\d)", "ရူပီး ", text)
    text = _sub(r"\bTk\.?\s*(?=\d)", "တာကာ ", text)
    # Superscripts and math glyphs: 10², 2³, √2, π, ∞.
    text = _sub(r"(\d)²", r"\1 နှစ်ထပ်", text)
    text = _sub(r"(\d)³", r"\1 သုံးထပ်", text)
    text = _sub(r"([A-Za-z])²", r"\1 နှစ်ထပ်", text)
    text = _sub(r"√\s*(\d+)",
                  lambda m: number_to_burmese(int(m.group(1)))
                  + " ရဲ့ နှစ်ထပ်ကိန်းရင်း", text)
    text = text.replace("π", "ပိုင်").replace("∞", "အဆုံးမရှိ")
    # Subscript digits in formulae (H₂O, CO₂, H₂SO₄) and circled list
    # numbers (① ② ③) are spoken numbers, never left as glyphs.
    for i, sub in enumerate("₀₁₂₃₄₅₆₇₈₉"):
        text = text.replace(sub, " " + _DIGIT_WORDS[i] + " ")
    for i, circled in enumerate("①②③④⑤⑥⑦⑧⑨⑩", start=1):
        text = text.replace(circled, " " + number_to_burmese(i) + " ")
    # Area shorthand before the domain rule can read sq.m. as a website.
    text = _sub(r"\bsq\.?\s*m\.?(?!\w)|\bsqm\b", "စတုရန်းမီတာ", text)
    # Abbreviations people write in articles/citations.
    for abbr, word in [(r"\be\.g\.", "ဥပမာ"), (r"\bi\.e\.", "ဆိုလိုတာက"),
                       (r"\bpp\.(?=\s*\d)", "စာမျက်နှာ"),
                       (r"\bFig\.(?=\s*\d)", "ပုံ"),
                       (r"\bChapter(?=\s+\d)", "အခန်း"),
                       (r"\bpage(?=\s+\d)", "စာမျက်နှာ"),
                       (r"\bnoon\b", "နေ့လယ်"), (r"\bmidnight\b", "သန်းခေါင်")]:
        text = _sub(abbr, word, text, flags=re.I)
    # Era markers + circa (Shwedagon article: BC ၆ ရာစု, c. 1362).
    for era, word in [("BCE", "ဘီစီအီး"), ("BC", "ဘီစီ"), ("AD", "အေဒီ"),
                      ("CE", "စီအီး")]:
        text = _sub(rf"\b{era}\b", word, text)
    text = _sub(r"\bc\.(?=\s*\d)", "ခန့်မှန်း", text)
    text = _sub(r"\bcirca\b", "ခန့်မှန်း", text, flags=re.I)
    text = _sub(r"\bWi-?Fi\b", "Wi Fi", text, flags=re.I)
    text = _sub(r"\bpH\b", "ပီအိပ်ချ်", text)
    # Version context: v2.0 / Python 3.12 read the minor as a number
    # (သုံး ဒသမ ဆယ့်နှစ်), never as a domain or digit-by-digit decimal.
    text = _sub(r"\bv(\d+(?:\.\d+)+)\b",
                  lambda m: " ဒသမ ".join(number_to_burmese(int(d))
                                           for d in m.group(1).split(".")),
                  text)
    text = _sub(r"\b(Version|Python)\s+(\d+)\.(\d+)\b(?!\.\d)",
                  lambda m: (f"{m.group(1)} {number_to_burmese(int(m.group(2)))}"
                             f" ဒသမ {number_to_burmese(int(m.group(3)))}"),
                  text, flags=re.I)
    # House/plot labels: အိမ်နံပါတ် 123/45 is a label, not a fraction.
    text = _sub(r"(အိမ်နံပါတ်|အမှတ်|No\.)\s*(\d+)/(\d+)",
                  lambda m: (f"{m.group(1)} {number_to_burmese(int(m.group(2)))}"
                             f" စလက်ရှ် {number_to_burmese(int(m.group(3)))}"),
                  text)
    # URLs / emails / hashtags / mentions: speak the separators, never
    # leave @ . / # for the TTS to guess at. Screen keeps the original.
    text = _sub(r"https?://", "", text)
    text = _sub(r"([A-Za-z0-9._%+-]+)@([A-Za-z0-9.-]+)",
                  lambda m: m.group(1) + " အက် " + m.group(2).replace(".", " ဒေါ့ "),
                  text)
    text = _sub(r"\b[A-Za-z][A-Za-z0-9-]*(?:\.[A-Za-z0-9-]+)+(?:/\S*)?",
                  lambda m: (m.group(0).replace(".", " ဒေါ့ ")
                             .replace("/", " စလက်ရှ် ")), text)
    text = _sub(r"#(?=[A-Za-z\u1000-\u109f])", "", text)
    text = _sub(r"@(?=[A-Za-z])", "အက် ", text)
    # Protect the word after ဒေါ့ from unit rules (emandalay.gov.mm is
    # not millimetres) and drop URL query strings before "=" is spoken.
    text = text.replace(" ဒေါ့ ", " ဒေါ့\ue000")
    text = _sub(r"\?[A-Za-z0-9_=&%+-]+", "", text)
    # Unicode vulgar fractions: ½ ¼ ¾ ⅓ ⅔ ⅛.
    for frac, (num, den) in {"½": (1, 2), "¼": (1, 4), "¾": (3, 4),
                             "⅓": (1, 3), "⅔": (2, 3), "⅛": (1, 8)}.items():
        text = text.replace(frac, f"{number_to_burmese(den)}ပုံ"
                                  f"{number_to_burmese(num)}ပုံ")
    # Thousands separators first, so 1,234.56 -> 1234.56 before decimals.
    text = _sub(r"(\d),(\d)", r"\1\2", text)
    text = _sub(r"(\d),(\d)", r"\1\2", text)
    # Dotted YMD date 2026.12.13 (before the version rule eats it).
    text = _sub(r"\b(\d{4})\.(\d{1,2})\.(\d{1,2})\b",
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
    text = _sub(r"\b\d+(?:\.\d+){2,}\b", _version, text)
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
    text = _sub(rf"\b(\d{{1,2}})(?:st|nd|rd|th)?\s+({_mon})\.?\s+(\d{{4}})\b",
                  lambda m: _en_date(m.group(1), m.group(2), m.group(3)),
                  text, flags=re.I)
    text = _sub(rf"\b({_mon})\.?\s+(\d{{1,2}})(?:st|nd|rd|th)?,?\s+(\d{{4}})\b",
                  lambda m: _en_date(m.group(2), m.group(1), m.group(3)),
                  text, flags=re.I)
    text = _sub(rf"\b(\d{{1,2}})(?:st|nd|rd|th)\s+({_mon})\b\.?",
                  lambda m: _en_date(m.group(1), m.group(2), None),
                  text, flags=re.I)
    # Day + month with no year: 13 Dec / Dec 13 (never "May" the verb:
    # month names here must be capitalised, as dates are written).
    text = _sub(rf"\b(\d{{1,2}})\s+({_mon})\b\.?(?!\s*\d{{4}})",
                  lambda m: _en_date(m.group(1), m.group(2), None)
                  if m.group(2)[0].isupper() else m.group(0),
                  text, flags=re.I)
    text = _sub(rf"\b({_mon})\.?\s+(\d{{1,2}})\b(?!\s*,?\s*\d{{4}})",
                  lambda m: _en_date(m.group(2), m.group(1), None)
                  if m.group(1)[0].isupper() else m.group(0),
                  text, flags=re.I)
    # Weekday names/abbreviations: Fri 13 Dec, Sunday.
    # Capitalised only, so English prose ("the sun rises") is never eaten.
    for day, word in [("Monday", "တနင်္လာ"), ("Tuesday", "အင်္ဂါ"),
                      ("Wednesday", "ဗုဒ္ဓဟူး"), ("Thursday", "ကြာသပတေး"),
                      ("Friday", "သောကြာ"), ("Saturday", "စနေ"),
                      ("Sunday", "တနင်္ဂနွေ"), ("Mon", "တနင်္လာ"),
                      ("Tue", "အင်္ဂါ"), ("Tues", "အင်္ဂါ"),
                      ("Wed", "ဗုဒ္ဓဟူး"), ("Thu", "ကြာသပတေး"),
                      ("Thur", "ကြာသပတေး"), ("Fri", "သောကြာ"),
                      ("Sat", "စနေ"), ("Sun", "တနင်္ဂနွေ")]:
        text = _sub(rf"\b{day}\b\.?(?!\s*နေ့)", word + "နေ့", text)
    # Dates: ISO 2026-12-12, slash 12/12/2026 (day/month/year, Myanmar
    # order) and 2026/12/12, dotted 12.12.2026. Invalid dates (2026-13-45)
    # must not crash: they fall through to plain number reading.
    def _iso(m: re.Match) -> str:
        return _date_words(int(m.group(1)), int(m.group(2)),
                           int(m.group(3))) or m.group(0)
    text = _sub(r"\b(\d{4})-(\d{1,2})-(\d{1,2})\b\s*(?:ရက်နေ့|ရက်)?",
                  _iso, text)
    text = _sub(r"\b(\d{4})/(\d{1,2})/(\d{1,2})\b", _iso, text)

    def _dmy(m: re.Match) -> str:
        # Myanmar order day/month first; only when that is impossible
        # (12/14/2026) read it as a US month/day date.
        return (_date_words(int(m.group(3)), int(m.group(2)),
                            int(m.group(1)))
                or _date_words(int(m.group(3)), int(m.group(1)),
                               int(m.group(2)))
                or m.group(0))
    text = _sub(r"\b(\d{1,2})/(\d{1,2})/(\d{4})\b", _dmy, text)
    text = _sub(r"\b(\d{1,2})\.(\d{1,2})\.(\d{4})\b", _dmy, text)
    text = _sub(r"\b(\d{1,2})-(\d{1,2})-(\d{4})\b", _dmy, text)
    # Two-digit year: 13/12/26 = 13 Dec 2026 (articles), not a fraction.
    text = _sub(r"\b(\d{1,2})/(\d{1,2})/(\d{2})\b",
                  lambda m: _date_words(2000 + int(m.group(3)),
                                        int(m.group(2)), int(m.group(1)))
                  or m.group(0), text)
    # Dashed phone numbers read digit by digit, never as ranges/minus:
    # 09-123-456-789, +95-9-1234567 (first group short, unlike a year).
    def _phone(m: re.Match) -> str:
        digits = _sub(r"\D", "", m.group(0))
        if len(digits) < 7:
            return m.group(0)
        return " ".join(_DIGIT_WORDS[int(d)] for d in digits)
    text = _sub(r"(?<!\d)(?:\+95|0\d{1,2})(?:-\d+){1,}\b", _phone, text)
    # Spaced phone 09 123 456 789 / +95 9 425 123 456 (the +95 form has
    # a single-digit second group) and contiguous +959123456789.
    text = _sub(r"(?<!\d)\+95(?: \d{1,4}){2,}\b", _phone, text)
    text = _sub(r"(?<!\d)09(?: \d{2,4}){2,}\b", _phone, text)
    text = _sub(r"\+95\d{7,11}\b", _phone, text)
    # Spaced year range (Aung San article: ၁၉၃၅ - ၃၆ ပညာသင်နှစ်) is
    # မှ, never အနုတ်. Small-number spaced minus stays math.
    text = _sub(r"\b(\d{4})\s*-\s*(\d{2,4})\b", r"\1မှ \2", text)
    # Spaced century range (Thingyan article: အေဒီ ၁၁ - ၁၃ ရာစု,
    # ၁၉ ရာစု - ၂၀ ရာစု) and spaced unit range (၅ - ၁၀ ယောက်) are
    # မှ, never အနုတ်. Bare small-number minus (5 - 3) stays math.
    text = _sub(r"\b(\d{1,2})\s+(ရာစု)\s*-\s*(\d{1,2})\s+(ရာစု)",
                  r"\1 \2မှ \3 \4", text)
    text = _sub(r"\b(\d{1,2})\s*-\s*(\d{1,2})\s+(ရာစု)",
                  r"\1မှ \2 \3", text)
    text = _sub(
        r"\b(\d+)\s+-\s+(\d+)\s+"
        r"(ယောက်|ကောင်|ခု|ရက်|နှစ်|လ|နာရီ|မိနစ်|ကျပ်|ဒေါ်လာ|မိုင်|ကီလိုမီတာ)",
        r"\1မှ \2 \3", text)
    # Weekday range Mon-Fri (already converted above) is မှ, not a pause.
    text = _sub(r"(နေ့)\s*[-–—]\s*(?=(?:တနင်္လာ|အင်္ဂါ|ဗုဒ္ဓဟူး|ကြာသပတေး|သောကြာ|စနေ|တနင်္ဂနွေ)နေ့)",
                  r"\1မှ ", text)
    # Same range written with bare Burmese weekday names, no နေ့:
    # တနင်္လာ-သောကြာ, စနေ-တနင်္ဂနွေ ပိတ်တယ်.
    _weekdays = "တနင်္ဂနွေ|တနင်္လာ|အင်္ဂါ|ဗုဒ္ဓဟူး|ကြာသပတေး|သောကြာ|စနေ"
    text = _sub(rf"({_weekdays})\s*[-–—]\s*(?=(?:{_weekdays}))",
                  r"\1မှ ", text)
    # Division sign in Burmese word order: 10 ÷ 2 = ဆယ်ကို နှစ်နဲ့ စား.
    text = _sub(r"(\d+)\s*÷\s*(\d+)", r"\1 ကို \2 နဲ့ စား", text)
    # En/em-dash ranges: 1825–1826, 1362–63.
    text = _sub(r"(\d)\s*[–—]\s*(\d)", r"\1မှ \2", text)
    # Ratios before clock time can eat them: triple 3:2:1, and a map
    # scale 1:50 after မြေပုံ/scale/အချိုး is a ratio, not 1:50 AM.
    text = _sub(r"\b(\d+):(\d+):(\d+)\b(?!\s*(?:AM|PM))",
                  lambda m: " အချိုး ".join(
                      number_to_burmese(int(g)) for g in m.groups())
                  # 7:45:10 (two-digit minute+second) is a clock time.
                  if not (len(m.group(2)) == 2 and len(m.group(3)) == 2
                          and int(m.group(2)) <= 59
                          and int(m.group(3)) <= 59)
                  else m.group(0), text)
    text = _sub(r"(မြေပုံ|အချိုး|scale)\s*(\d+):(\d+)\b",
                  lambda m: (m.group(1) + " "
                             + number_to_burmese(int(m.group(2)))
                             + " အချိုး "
                             + number_to_burmese(int(m.group(3)))),
                  text, flags=re.I)
    # Burmese-typed clock time uses visarga as the colon: ၇း၃၀.
    def _burmese_colon_time(m: re.Match) -> str:
        hour, minute = int(m.group(1)), int(m.group(2))
        if hour > 24 or minute > 59:
            return m.group(0)
        if minute == 0:
            return f"{number_to_burmese(hour)}နာရီ"
        if minute == 30:
            return f"{number_to_burmese(hour)}နာရီခွဲ"
        return (f"{number_to_burmese(hour)}နာရီ "
                f"{number_to_burmese(minute)}မိနစ်")
    text = _sub(r"\b(\d{1,2})း(\d{2})\b", _burmese_colon_time, text)
    # Dotted time proved by a following နာရီ: 7.30 နာရီ (not a decimal).
    text = _sub(r"\b(\d{1,2})\.(\d{2})(?=\s*နာရီ)",
                  lambda m: _burmese_colon_time(
                      re.match(r"(\d{1,2})း(\d{2})",
                               m.group(1) + "း" + m.group(2))), text)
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
            # 12 AM is midnight and 12 PM is noon, not morning/evening.
            if hour == 12:
                part = "သန်းခေါင် " if m.group(4).upper() == "AM" else "နေ့လယ် "
            else:
                part = "မနက် " if m.group(4).upper() == "AM" else "ညနေ "
            out = part + out
        return out
    # Time range 10:00-11:00 / 7:30-8:30 AM: မှ, AM/PM covers both ends.
    _time_re = r"(\d{1,2}):(\d{2})(?::(\d{2}))?(?:\s*([AaPp][Mm]))?"
    def _time_range(m: re.Match) -> str:
        ampm = m.group(3)
        suffix = f" {ampm}" if ampm else ""
        first = _time(re.match(_time_re, m.group(1) + suffix))
        second = _time(re.match(_time_re, m.group(2) + suffix))
        second = _sub(r"^(မနက်|ညနေ|သန်းခေါင်|နေ့လယ်) ", "", second)  # said once, at front
        return first + "မှ " + second
    text = _sub(r"\b(\d{1,2}:\d{2}(?::\d{2})?)\s*-\s*"
                  r"(\d{1,2}:\d{2}(?::\d{2})?)(?:\s*([AaPp][Mm]))?\b",
                  _time_range, text)
    text = _sub(r"\b(\d{1,2}):(\d{2})(?::(\d{2}))?(?:\s*([AaPp][Mm]))?\b",
                  _time, text)
    # Bare hour + AM/PM: 9 AM / 9am-5pm (range hyphen -> မှ, never အနုတ်).
    def _bare_hour(m: re.Match) -> str:
        hour = int(m.group(1))
        if hour > 12:
            return m.group(0)
        if hour == 12:
            part = "သန်းခေါင် " if m.group(2).upper() == "AM" else "နေ့လယ် "
        else:
            part = "မနက် " if m.group(2).upper() == "AM" else "ညနေ "
        return part + f"{number_to_burmese(hour)}နာရီ"
    text = _sub(r"\b(\d{1,2})\s*([AaPp][Mm])\b", _bare_hour, text)
    text = _sub(r"(နာရီခွဲ|နာရီ|မိနစ်)\s*-\s*(?=(?:မနက်|ညနေ|သန်းခေါင်|နေ့လယ်) )",
                  r"\1မှ ", text)
    # Ratio/score left over: 3:2 -> သုံး အချိုး နှစ် (no colon spoken).
    text = _sub(r"\b(\d+):(\d+)\b",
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
    text = _sub(r"\b(\d{1,2})\.(\d{2})\s*([AaPp][Mm])\b",
                  _dotted_time, text)
    # Approximate range with ~ : 50%~60%, 5~10 ယောက် — a range that is
    # approximate, never "ငါးဆယ် ရာခိုင်နှုန်းခန့်မှန်း ခြောက်ဆယ်".
    def _approx_range(m: re.Match) -> str:
        def num(v: str) -> str:
            return (_decimal_words(v) if "." in v
                    else number_to_burmese(int(v)))
        unit = " ရာခိုင်နှုန်း" if m.group(2) else ""
        return ("ခန့်မှန်း " + num(m.group(1)) + unit + "မှ "
                + num(m.group(3)) + unit)
    text = _sub(r"(\d+(?:\.\d+)?)\s*(%)?\s*~\s*(\d+(?:\.\d+)?)(?:\s*%)?",
                  _approx_range, text)
    # Math symbols read as words, in Burmese word order for < and >.
    text = _sub(r"(\d+|[A-Za-z])\s*≤\s*(\d+|[A-Za-z])",
                  r"\1 သည် \2 ထက် မကြီးသည်", text)
    text = _sub(r"(\d+|[A-Za-z])\s*≥\s*(\d+|[A-Za-z])",
                  r"\1 သည် \2 ထက် မငယ်သည်", text)
    text = _sub(r"(\d+|[A-Za-z])\s*≠\s*(\d+|[A-Za-z])",
                  r"\1 သည် \2 နှင့် မတူသည်", text)
    text = text.replace("≈", " ခန့်မှန်း ")
    text = _sub(r"(\d+)\s*<\s*(\d+)", r"\1 သည် \2 ထက် ငယ်သည်", text)
    text = _sub(r"(\d+)\s*>\s*(\d+)", r"\1 သည် \2 ထက် ကြီးသည်", text)
    text = _sub(r"(\d)\s*\+\s*(\d)", r"\1 ပေါင်း \2", text)
    text = text.replace("=", " ညီမျှ ").replace("&", " နှင့် ")
    text = _sub(r"~\s*(?=\d)", "ခန့်မှန်း ", text)
    text = text.replace("±", " အပေါင်းအနုတ် ")
    # Percent range before negatives: 50% - 60% is a range, not minus.
    text = _sub(
        r"(\d+(?:\.\d+)?)\s*%\s*[-–—]\s*(\d+(?:\.\d+)?)\s*%",
        lambda m: ((_decimal_words(m.group(1)) if "." in m.group(1)
                    else number_to_burmese(int(m.group(1))))
                   + " ရာခိုင်နှုန်းမှ "
                   + (_decimal_words(m.group(2)) if "." in m.group(2)
                      else number_to_burmese(int(m.group(2))))
                   + " ရာခိုင်နှုန်း"), text)
    # Percent range with the % only on the second number (50-60%):
    # the % proves it is not a score, and it must not be left behind.
    text = _sub(
        r"(\d+(?:\.\d+)?)\s*[-–—]\s*(\d+(?:\.\d+)?)\s*%",
        lambda m: ((_decimal_words(m.group(1)) if "." in m.group(1)
                    else number_to_burmese(int(m.group(1))))
                   + "မှ "
                   + (_decimal_words(m.group(2)) if "." in m.group(2)
                      else number_to_burmese(int(m.group(2))))
                   + " ရာခိုင်နှုန်း"), text)
    # Currency first (it owns its decimal): $50 / $3.50 / €100 / ฿1000.
    # A leading minus is အနုတ် (-$50), never a leftover hyphen; a
    # minus glued to a previous digit is a range, not a sign.
    for symbol, word in [("$", "ဒေါ်လာ"), ("€", "ယူရို"), ("£", "ပေါင်"),
                         ("¥", "ယန်း"), ("฿", "ဘတ်")]:
        text = _sub(
            r"(?<!\d)(-)?" + re.escape(symbol) + r"\s*(\d+(?:\.\d+)?)",
            lambda m, w=word: ("အနုတ် " if m.group(1) else "") + w + " "
            + (_decimal_words(m.group(2)) if "." in m.group(2)
               else number_to_burmese(int(m.group(2)))),
            text)
    # Duration shorthand 1h30m / 1h 30m / 2h / 90s (before m can
    # become metre; decade 1990s was already spoken above). The
    # spaced form proves minutes: 30m alone could be 30 metres.
    text = _sub(r"\b(\d+)\s*h\s*(\d+)\s*m\b", r"\1 နာရီ \2 မိနစ်", text)
    text = _sub(r"(?<=\d)h\b", " နာရီ", text)
    text = _sub(r"(?<=\d)s\b", " စက္ကန့်", text)
    # Single-letter units, digit-anchored and before decimals convert
    # (112.17 m, 3.5 V): a Burmese word + "A"/"in" is never a unit.
    # 4G/5G and digit-anchored abbreviations (min/sec/hr/L never eat
    # a name like "Min" or a word like "second" in prose).
    text = _sub(r"(\d)G/(\d)G", r"\1G နှင့် \2G", text)
    text = _sub(r"(?<=\d)\s*G\b", " ဂျီ", text)
    for unit, word in [("hrs", "နာရီ"), ("hr", "နာရီ"), ("mins", "မိနစ်"),
                       ("min", "မိနစ်"), ("secs", "စက္ကန့်"), ("sec", "စက္ကန့်"),
                       ("L", "လီတာ"), ("l", "လီတာ")]:
        text = _sub(rf"(?<=\d)\s*{unit}\b", " " + word, text)
    # "3 in 1" coffee/shampoo is a product name, never inches:
    # spoken သရီး အင် ဝမ်း. Must run before the inch rule below.
    _en_digit = {"2": "တူး", "3": "သရီး", "4": "ဖိုး", "5": "ဖိုက်",
                 "6": "ဆစ်စ်", "7": "ဆဲဗင်း", "8": "အိတ်", "9": "နိုင်း"}
    text = _sub(r"\b([2-9])[ -]in[ -]1\b",
                  lambda m: _en_digit[m.group(1)] + " အင် ဝမ်း", text,
                  flags=re.I)
    for unit, word in [("m", "မီတာ"), ("V", "ဗို့"), ("W", "ဝပ်"),
                       ("A", "အမ်ပီယာ"), ("in", "လက်မ")]:
        text = _sub(rf"(?<=\d)\s*{unit}\b(?!/)", " " + word, text)
    # Decimal percent, then plain decimal: 3.5% / 38.5 / .5 -> ဒသမ form
    text = _sub(r"(\d+\.\d+)\s*%",
                  lambda m: _decimal_words(m.group(1)) + " ရာခိုင်နှုန်း", text)
    text = _sub(r"(?<!\d)-\s*(\d+\.\d+)",
                  lambda m: "အနုတ် " + _decimal_words(m.group(1)), text)
    text = _sub(r"(?<!\d)\.(\d+)",
                  lambda m: "သုညဒသမ" + "".join(
                      _DIGIT_WORDS[int(d)] for d in m.group(1)), text)
    text = _sub(r"\d+\.\d+", lambda m: _decimal_words(m.group(0)), text)
    # Coordinates (Shwedagon infobox): 16°47′54″N -> ဒီဂရီ မိနစ် စက္ကန့် မြောက်.
    for letter, word in [("N", "မြောက်"), ("S", "တောင်"),
                         ("E", "အရှေ့"), ("W", "အနောက်")]:
        text = _sub(rf"″\s*{letter}\b", f" စက္ကန့် {word}", text)
    for letter, word in [("N", "မြောက်"), ("S", "တောင်"),
                         ("E", "အရှေ့"), ("W", "အနောက်")]:
        text = _sub(rf"′\s*{letter}\b", f" မိနစ် {word}", text)
    for prime, word in [("′", " မိနစ် "), ("″", " စက္ကန့် ")]:
        text = text.replace(prime, word)
    for letter, word in [("N", "မြောက်"), ("S", "တောင်"),
                         ("E", "အရှေ့"), ("W", "အနောက်")]:
        text = _sub(rf"°\s*{letter}\b", f" ဒီဂရီ {word}", text)
    # Height in feet/inches: 5'6" (paired quotes only, not a quotation).
    text = _sub(r"(\d)'(\d)\"", r"\1 ပေ \2 လက်မ", text)
    # Temperature: 30°C / 100°F
    text = _sub(r"°\s*C\b", " ဒီဂရီ စင်တီဂရိတ်", text)
    text = _sub(r"°\s*F\b", " ဒီဂရီ ဖာရင်ဟိုက်", text)
    text = _sub(r"°", " ဒီဂရီ ", text)  # bare angle: 45°, 16°47′
    # ASEAN+3 style: a plus glued to a Burmese word is spoken
    # အပေါင်း, never dropped into a glued number (အာဆီယံသုံး).
    text = _sub(r"([\u1000-\u109f])\+\s*(?=\d)", r"\1 အပေါင်း ", text)
    # Phone country code: +95 -> ကိုးဆယ့်ငါး (plus sign not spoken).
    text = _sub(r"\+\s*(?=\d)", "", text)
    text = _sub(r"\b24/7\b", "တစ်နေ့လုံး", text)  # idiom, not a fraction
    # Fraction: 1/2 -> နှစ်ပုံတစ်ပုံ
    text = _sub(r"\b(\d+)/(\d+)\b",
                  lambda m: f"{number_to_burmese(int(m.group(2)))}ပုံ{number_to_burmese(int(m.group(1)))}ပုံ", text)
    # Sports score is two numbers side by side, never a range:
    # ဘောလုံးပွဲ ၂-၀, အနိုင်အရှုံး 3-1, တင်းနစ် 6-4, 6-3. Only with a
    # score word nearby, a win/lose verb after, or repeated sets —
    # a plain ascending range (ကလေး ၅-၁၀ ယောက်) stays မှ.
    def _score_pair(a: str, b: str) -> str:
        return f"{number_to_burmese(int(a))} {number_to_burmese(int(b))}"
    text = _sub(
        r"(ဘောလုံး|တင်းနစ်|ပွဲ|အနိုင်|အရှုံး|ဂိုး|ရမှတ်|ပထမပိုင်း|ဒုတိယပိုင်း|အသင်း)"
        r"([^\d]{0,16}?)(\d{1,3})-(\d{1,3})\b",
        lambda m: m.group(1) + m.group(2) + _score_pair(m.group(3), m.group(4)),
        text)
    text = _sub(
        r"\b(\d{1,3})-(\d{1,3})(?=\s*(?:နဲ့|ဖြင့်)\s*(?:နိုင်|ရှုံး|အနိုင်ရ|ပြီးခဲ့))",
        lambda m: _score_pair(m.group(1), m.group(2)), text)
    text = _sub(
        r"\b(\d{1,2})-(\d{1,2})(\s*[,၊]\s*)(\d{1,2})-(\d{1,2})\b",
        lambda m: (_score_pair(m.group(1), m.group(2)) + "၊ "
                   + _score_pair(m.group(4), m.group(5))), text)
    # Triple range 100-200-300 (dates/phones already handled above).
    text = _sub(r"\b(\d+)-(\d+)-(\d+)\b",
                  lambda m: (f"{number_to_burmese(int(m.group(1)))}မှ "
                             f"{number_to_burmese(int(m.group(2)))}မှ "
                             f"{number_to_burmese(int(m.group(3)))}"), text)
    # Range: 100-200 -> တစ်ရာမှ နှစ်ရာ (dates already handled above)
    text = _sub(r"\b(\d+)-(\d+)\b",
                  lambda m: f"{number_to_burmese(int(m.group(1)))}မှ {number_to_burmese(int(m.group(2)))}", text)
    text = _sub(r"(\d+)-(\d+)\b",  # triple range 100-200-300
                  lambda m: f"{number_to_burmese(int(m.group(1)))}မှ {number_to_burmese(int(m.group(2)))}", text)
    # Negative: -5 -> အနုတ် ငါး
    text = _sub(r"(?<![\dA-Za-z])-\s*(\d+)", lambda m: "အနုတ် " + number_to_burmese(int(m.group(1))), text)
    text = _sub(r"(?<=[A-Za-z])-(?=\d)", " ", text)  # COVID-19
    # English ordinals: 1st..10th Pali forms, above that N မြောက်.
    _ord = {"1": "ပထမ", "2": "ဒုတိယ", "3": "တတိယ", "4": "စတုတ္ထ",
            "5": "ပဉ္စမ", "6": "ဆဋ္ဌမ", "7": "သတ္တမ", "8": "အဋ္ဌမ",
            "9": "နဝမ", "10": "ဒသမ"}
    text = _sub(
        r"\b(\d+)(?:st|nd|rd|th)\b",
        lambda m: _ord.get(m.group(1),
                           number_to_burmese(int(m.group(1))) + "မြောက်"),
        text)
    # Scale words: 1.5 million / 2 billion / $9.731 trillion (ASEAN
    # GDP) / 5 thousand.
    for scale, word in [("million", "သန်း"), ("billion", "ဘီလီယံ"),
                        ("trillion", "ထရီလီယံ"), ("thousand", "ထောင်")]:
        text = _sub(rf"\b{scale}\b", word, text, flags=re.I)
    # Currency codes and trailing symbol: USD 50 / 50 USD / 50$ / 100 Ks.
    for code, word in [("USD", "ဒေါ်လာ"), ("MMK", "ကျပ်"), ("THB", "ဘတ်"),
                       ("SGD", "စင်ကာပူဒေါ်လာ"), ("EUR", "ယူရို"),
                       ("JPY", "ယန်း"), ("GBP", "ပေါင်"), ("CNY", "ယွမ်"),
                       ("INR", "ရူပီး"), ("KRW", "ဝမ်")]:
        text = _sub(rf"\b{code}\s*(?=\d)", word + " ", text, flags=re.I)
        # Decimal amounts are already Burmese words by now (35.5 THB ->
        # သုံးဆယ့်ငါးဒသမငါး THB), so anchor to a Burmese word too.
        text = _sub(rf"(?<=\d|[\u1000-\u109f])\s*{code}\b",
                      " " + word, text, flags=re.I)
    text = _sub(r"\bKs\.?\s*(?=\d)", "ကျပ် ", text, flags=re.I)
    text = _sub(r"(?<=\d|[\u1000-\u109f])\s*Ks\b", " ကျပ်", text,
                  flags=re.I)
    text = _sub(r"(\d+(?:\.\d+)?)\s*\$",
                  lambda m: "ဒေါ်လာ " + (_decimal_words(m.group(1))
                                         if "." in m.group(1)
                                         else number_to_burmese(int(m.group(1)))),
                  text)
    # Neighbouring scale words: 1 lakh = တစ်သိန်း, 1 crore = တစ်ကုဋေ.
    for scale, word in [("lakhs", "သိန်း"), ("lakh", "သိန်း"),
                        ("crores", "ကုဋေ"), ("crore", "ကုဋေ")]:
        text = _sub(rf"(?<=\d|[\u1000-\u109f])\s*{scale}\b",
                      " " + word, text, flags=re.I)
    text = _sub(r"(?<=\d|[\u1000-\u109f])\s*percentage points\b",
                  " ရာခိုင်နှုန်းပွိုင့်", text, flags=re.I)
    # Compound units first (km/h, m3/s, km2 as in Burmese Wikipedia
    # infoboxes), then plain units incl. ft/mi.
    for unit, word in [("mg/dL", "မီလီဂရမ် တစ်ဒက်ဆီလီတာလျှင်"),
                       ("mmol/L", "မီလီမိုလ် တစ်လီတာလျှင်"),
                       ("km/h", "ကီလိုမီတာ တစ်နာရီနှုန်း"),
                       ("cu ft/s", "ကုဗပေ တစ်စက္ကန့်နှုန်း"),
                       ("ft3/s", "ကုဗပေ တစ်စက္ကန့်နှုန်း"),
                       ("m3/s", "ကုဗမီတာ တစ်စက္ကန့်နှုန်း"),
                       ("m/s2", "မီတာ စက္ကန့်နှစ်ထပ်နှုန်း"),
                       ("m/s²", "မီတာ စက္ကန့်နှစ်ထပ်နှုန်း"),
                       ("ft/s", "ပေ တစ်စက္ကန့်နှုန်း"),
                       ("m/s", "မီတာ တစ်စက္ကန့်နှုန်း"),
                       ("cu ft", "ကုဗပေ"), ("cu m", "ကုဗမီတာ"),
                       ("cu yd", "ကုဗကိုက်"), ("m3", "ကုဗမီတာ"),
                       ("m³", "ကုဗမီတာ"), ("ft3", "ကုဗပေ"),
                       ("km2", "စတုရန်းကီလိုမီတာ"), ("km²", "စတုရန်းကီလိုမီတာ"),
                       ("m2", "စတုရန်းမီတာ"), ("m²", "စတုရန်းမီတာ"),
                       ("sq mi", "စတုရန်းမိုင်"), ("sq km", "စတုရန်းကီလိုမီတာ"),
                       ("km 2", "စတုရန်းကီလိုမီတာ"), ("m 2", "စတုရန်းမီတာ"),
                       ("cm2", "စတုရန်းစင်တီမီတာ"), ("cm 2", "စတုရန်းစင်တီမီတာ"),
                       ("sq ft", "စတုရန်းပေ"), ("sq m", "စတုရန်းမီတာ")]:
        text = text.replace(unit, " " + word)
    # Multiplication: 2x3 / 3 x 4 -> မြှောက်; trailing 1.5x -> ဆ.
    text = _sub(r"(\d)\s*[x×]\s*(\d)", r"\1 မြှောက် \2", text)
    text = _sub(r"(\d)\s*[x×](?![\dA-Za-z])", r"\1ဆ", text)
    # Decimal already became Burmese words: 1.5x -> တစ်ဒသမငါးဆ.
    text = _sub(r"([\u1000-\u109f])x(?![\dA-Za-z])", r"\1ဆ", text)
    # Number labels: No. 5 / #5 -> နံပါတ် ငါး.
    text = _sub(r"\bNo\.\s*(?=\d)", "နံပါတ် ", text)
    text = _sub(r"\bNo\.\s*(?=[A-Z])", "နံပါတ် ", text)
    text = _sub(r"#\s*(?=\d)", "နံပါတ် ", text)
    # Units, anchored to a digit or Burmese number word (decimals have
    # already become Burmese words). Standalone only for unambiguous
    # labels: "ha ha" laughter and a domain's ".mm" (emandalay.gov.mm)
    # must never become hectares/millimetres.
    for unit, word in [("kg", "ကီလိုဂရမ်"), ("km", "ကီလိုမီတာ"), ("cm", "စင်တီမီတာ"),
                       ("mm", "မီလီမီတာ"), ("ml", "မီလီလီတာ"), ("ft", "ပေ"),
                       ("mi", "မိုင်"), ("lb", "ပေါင်"), ("ha", "ဟက်တာ"),
                       ("MB", "မဂ္ဂါဘိုက်"), ("GB", "ဂစ်ဂါဘိုက်"),
                       ("KB", "ကီလိုဘိုက်"), ("TB", "တယ်ရာဘိုက်"),
                       ("Hz", "ဟတ်ဇ်"), ("mph", "မိုင် တစ်နာရီနှုန်း"),
                       ("kph", "ကီလိုမီတာ တစ်နာရီနှုန်း"),
                       ("kmh", "ကီလိုမီတာ တစ်နာရီနှုန်း"),
                       ("mg", "မီလီဂရမ်"), ("mcg", "မိုက်ခရိုဂရမ်"),
                       ("µg", "မိုက်ခရိုဂရမ်"), ("bpm", "ဘီပီအမ်"),
                       ("kcal", "ကီလိုကယ်လိုရီ"), ("cal", "ကယ်လိုရီ"),
                       ("IU", "အိုင်ယူ"), ("tablets", "လုံး"),
                       ("tablet", "လုံး"), ("tbsp", "ထမင်းစားဇွန်း"),
                       ("tsp", "လက်ဖက်ရည်ဇွန်း"), ("fl oz", "အရည်အောင်စ"),
                       ("cups", "ခွက်"), ("cup", "ခွက်"),
                       ("oz", "အောင်စ"), ("g", "ဂရမ်")]:
        text = _sub(rf"(?<=\d|[\u1000-\u109f])\s*{unit}\b",
                      " " + word, text)
    for unit, word in [("km", "ကီလိုမီတာ"), ("cm", "စင်တီမီတာ"),
                       ("kg", "ကီလိုဂရမ်"), ("ml", "မီလီလီတာ"),
                       ("ft", "ပေ"), ("MB", "မဂ္ဂါဘိုက်"),
                       ("GB", "ဂစ်ဂါဘိုက်"), ("KB", "ကီလိုဘိုက်"),
                       ("TB", "တယ်ရာဘိုက်"), ("Hz", "ဟတ်ဇ်")]:
        text = _sub(rf"(?<!ဒေါ့ )\b{unit}\b", " " + word, text)
    # Tech/social units anchored to a digit or Burmese number word:
    # 3.2GHz, 5000mAh, 60 fps, 15 knots, 5 nautical miles, 80% RH,
    # 5 stars, 5 pcs, 50% off, 4K, 1080p, 1.2K / 3.4M counts.
    for unit, word in [("GW", "ဂစ်ဂါဝပ်"), ("MW", "မဂ္ဂါဝပ်"),
                       ("kW", "ကီလိုဝပ်"),
                       ("GHz", "ဂစ်ဂါဟတ်ဇ်"), ("MHz", "မဂ္ဂါဟတ်ဇ်"),
                       ("kHz", "ကီလိုဟတ်ဇ်"), ("mAh", "မီလီအမ်ပီယာနာရီ"),
                       ("fps", "ဖရိမ် တစ်စက္ကန့်နှုန်း"),
                       ("knots", "နော့"), ("knot", "နော့"),
                       ("nautical miles", "ရေမိုင်"),
                       ("nautical mile", "ရေမိုင်"),
                       ("stars", "ကြယ်"), ("star", "ကြယ်"),
                       ("pcs", "ခု"), ("sets", "စုံ"), ("pairs", "စုံ")]:
        text = _sub(rf"(?<=\d|[\u1000-\u109f])\s*{unit}\b",
                      " " + word, text, flags=re.I)
    # Plain % converts at the very end, so match the symbol here.
    text = _sub(r"%\s*RH\b", "%", text)
    text = _sub(r"%\s*off\b", "% လျှော့ဈေး", text, flags=re.I)
    text = _sub(r"\b([248])K\b", r"\1 ကေ", text)
    text = _sub(r"\b(\d{3,4})p\b", r"\1 ပီ", text)
    for suffix, word in [("K", "ထောင်"), ("M", "သန်း"), ("B", "ဘီလီယံ")]:
        text = _sub(rf"([\u1000-\u109f]){suffix}\b", rf"\1 {word}", text)
        text = _sub(rf"(\d){suffix}\b", rf"\1 {word}", text)
    # Percent written out, bedroom/floor shorthand in listings.
    text = _sub(r"(?<=\d|[\u1000-\u109f])\s*per\s*cent\b",
                  " ရာခိုင်နှုန်း", text, flags=re.I)
    text = _sub(r"(?<=\d|[\u1000-\u109f])\s*percent\b",
                  " ရာခိုင်နှုန်း", text, flags=re.I)
    text = _sub(r"(\d)\s*BR\b", r"\1 အိပ်ခန်း", text)
    text = _sub(r"(အလွှာ|floor)\s*(\d{1,2})F\b",
                  lambda m: m.group(1) + " " + m.group(2) + " လွှာ",
                  text, flags=re.I)
    # English unit words (Inle infobox: 2,900 feet, 12,000 hectares).
    # Anchored to a digit/Burmese word so prose "foot" is never eaten.
    for unit, word in [("cubic metres per second",
                        "ကုဗမီတာ တစ်စက္ကန့်နှုန်း"),
                       ("cubic meters per second",
                        "ကုဗမီတာ တစ်စက္ကန့်နှုန်း"),
                       ("cubic metres", "ကုဗမီတာ"),
                       ("cubic meters", "ကုဗမီတာ"),
                       ("cubic feet", "ကုဗပေ"),
                       ("square kilometres", "စတုရန်းကီလိုမီတာ"),
                       ("square kilometers", "စတုရန်းကီလိုမီတာ"),
                       ("square metres", "စတုရန်းမီတာ"),
                       ("square meters", "စတုရန်းမီတာ"),
                       ("square miles", "စတုရန်းမိုင်"),
                       ("square feet", "စတုရန်းပေ"),
                       ("feet", "ပေ"), ("foot", "ပေ"), ("inches", "လက်မ"),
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
        text = _sub(rf"(?<=\d|[\u1000-\u109f])\s*{unit}\b",
                      " " + word, text, flags=re.I)
    # Voice-only punctuation cleanup: dashes/ellipsis are pauses,
    # quotation marks are not spoken. Screen keeps the writer's marks.
    text = text.replace("...", "၊ ").replace("…", "၊ ")
    # Latin list comma is the same pause as ၊ in voice text (thousands
    # and date commas were already consumed above).
    text = _sub(r"\s+၊", "၊", text.replace(",", "၊"))
    # Rating stars are spoken; hearts are decoration. A right arrow
    # between two places/things is သို့ (ရန်ကုန် → မန္တလေး); other
    # arrows are layout.
    text = _sub(r"[★☆]", " ကြယ် ", text)
    text = _sub(r"[♥❤]", " ", text)
    # Emoji are decoration, never speech (ကောင်းတယ် 😀): strip the
    # pictograph planes and joiners/variation selectors they carry.
    text = _sub(r"[\U0001F000-\U0001FAFF\u2B00-\u2BFF\uFE0F\u200D]",
                  " ", text)
    text = _sub(r"(?<=\S)\s*→\s*(?=\S)", " သို့ ", text)
    text = _sub(r"[→←↑↓]", " ", text)
    text = _sub(r"[–—]", "၊ ", text)
    text = _sub(r"([\u1000-\u109f])\s*-\s*([\u1000-\u109f])",
                  r"\1၊ \2", text)
    text = _sub(r'["“”\']', "", text)
    # Leftover colon (အင်္ဂလိပ်: General, email:) is a pause; clock and
    # ratio colons were already spoken above.
    text = text.replace(":", "၊ ")
    # Burmese/Burmese slash (အာရှ/ရန်ကုန် timezone) is a separator
    # pause; per-unit slashes were already spoken above.
    text = _sub(r"([\u1000-\u109f])\s*/\s*([\u1000-\u109f])",
                  r"\1 \2", text)
    # UNESCO-style criteria (iii)(iv)(vi) are roman numerals, spoken
    # as numbers before brackets are dropped as layout.
    _roman = {"i": 1, "ii": 2, "iii": 3, "iv": 4, "v": 5, "vi": 6,
              "vii": 7, "viii": 8, "ix": 9, "x": 10}
    text = _sub(r"\((i{1,3}|iv|v|vi{1,3}|ix|x)\)",
                  lambda m: " " + number_to_burmese(_roman[m.group(1)]) + " ",
                  text)
    # Brackets are layout, not speech: (၁၁) ဆက်, [၁] citation marks.
    text = _sub(r"[()\[\]{}]", " ", text)
    # A URL query string (?q=1) is not read aloud.
    text = _sub(r"\?[A-Za-z0-9_=&%+-]+", "", text)
    text = text.replace("\ue000", " ").replace("\ue001", " ")
    # Leading-zero and long digit strings (phone numbers): digit by digit.
    text = _sub(r"\b0\d+\b",
                  lambda m: " ".join(_DIGIT_WORDS[int(d)] for d in m.group(0)), text)
    # (9+ digit plain numbers are spoken as numbers — 100,000,000 ကျပ် —
    # digit-by-digit is only for leading-zero / dashed phone strings.)
    for split, joined in CONTINUOUS.items():
        text = text.replace(split, joined)
    # Percentages first, then plain numbers/years as continuous words.
    text = _sub(
        r"(\d+)\s*%",
        lambda m: number_to_burmese(int(m.group(1))) + " ရာခိုင်နှုန်း",
        text,
    )
    # "1985ခုနှစ်" -> "တစ်ထောင့်ကိုးရာရှစ်ဆယ့်ငါး ခုနှစ်" (separate phrase)
    text = _sub(
        r"\d+(?=[\u1000-\u109f])",
        lambda m: number_to_burmese(int(m.group(0))) + " ",
        text,
    )
    text = _sub(r"\d+", lambda m: number_to_burmese(int(m.group(0))), text)
    for word, aid in sorted(VOICE_AIDS.items(), key=lambda kv: -len(kv[0])):
        text = text.replace(word, aid)
    # No space before a pause mark (list marker ၁။ ပထမ, not တစ် ။).
    text = _sub(r"\s+([၊။])", r"\1", text)
    # Dropped foreign text can leave doubled/leading pauses behind.
    text = _sub(r"၊\s*၊", "၊", text)
    text = _sub(r"၊\s*။", "။", text)
    text = _sub(r"^၊\s*", "", text)
    return _sub(r"\s+", " ", text).strip()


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
