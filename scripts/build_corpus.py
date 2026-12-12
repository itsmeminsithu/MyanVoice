#!/usr/bin/env python3
"""Build the MyanVoice Burmese sentence bank.

Deterministic, template-based generation covering as much Burmese as
possible for recording/training/evaluation: hard words in context,
numbers, years, dates, money, places, history names, everyday speech,
education, questions, and tone contrasts. Every line is original
template text written for this project (no scraped copyrighted text),
so the bank itself is open-source with the repo.

Output: data/sentence_bank.txt (one sentence per line) + coverage stats.
"""

from __future__ import annotations

import itertools
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from myanvoice.normalize import number_to_burmese  # noqa: E402
from myanvoice.syllable import syllable_coverage  # noqa: E402

PLACES = ["ရန်ကုန်", "မန္တလေး", "ပုဂံ", "နေပြည်တော်", "မော်လမြိုင်", "ပုသိမ်",
          "တောင်ကြီး", "မြစ်ကြီးနား", "စစ်တွေ", "ဟားခါး", "လွိုင်ကော်", "ဘားအံ",
          "မကွေး", "စစ်ကိုင်း", "ပဲခူး", "ထားဝယ်", "အင်းလေး", "ကျိုက်ထီးရိုး",
          "ဦးပိန်တံတား", "ရွှေတိဂုံ", "ဧရာဝတီမြစ်", "သံလွင်မြစ်", "ချင်းတွင်းမြစ်"]
PEOPLE = ["အနော်ရထာမင်း", "ကျန်စစ်သားမင်း", "ဘုရင့်နောင်", "အလောင်းဘုရား",
          "ဗိုလ်ချုပ်အောင်ဆန်း", "ဆရာတော်", "အဘွား", "အဘိုး", "ဆရာမ", "ကလေးငယ်"]
HARD = ["ပထမဆုံး", "ဆံတော်", "ပိတောက်", "ရေစိုရွှဲ", "ဒါကြောင့်", "နိုဘယ်ဆု",
        "လက်ဖက်ရည်", "သင်္ကြန်", "မင်္ဂလာပါ", "ကျေးဇူးတင်ပါတယ်", "ဇာစ်မြစ်",
        "နေဝင်ချိန်", "တံတားတစ်လျှောက်", "အံ့သြစရာ", "သမိုင်းဝင်"]
EVERYDAY = [
    "မင်္ဂလာပါ၊ နေကောင်းပါသလား။",
    "ကျေးဇူးတင်ပါတယ်၊ နောက်မှ တွေ့ကြရအောင်။",
    "ဒီနေ့ ရာသီဥတု အလွန် ကောင်းပါတယ်။",
    "ထမင်း စားပြီးပြီလား၊ လက်ဖက်ရည် သောက်ကြရအောင်။",
    "ကျောင်းသားတွေ စာကြည့်တိုက်မှာ စာဖတ်နေကြပါတယ်။",
    "မိုးရွာနေလို့ ထီး ယူသွားပါ။",
    "ဈေးမှာ လူတွေ အများကြီး ရှိပါတယ်။",
    "ဖုန်းဆက်ပြီး အကြောင်းကြားပေးပါ။",
]
TEMPLATES = [
    "{place}ဟာ မြန်မာနိုင်ငံရဲ့ ထင်ရှားတဲ့ နေရာ တစ်ခု ဖြစ်ပါတယ်။",
    "{person}အကြောင်းကို လူတိုင်း သိသင့်ပါတယ်။",
    "ဒီအကြောင်းမှာ {hard} ဆိုတဲ့ စကားလုံး ပါဝင်ပါတယ်။",
    "{place}ကို သွားရောက်လည်ပတ်သူတွေ များပြားပါတယ်။",
    "{person}ရဲ့ ကြိုးစားမှုကို လေးစားရပါတယ်။",
]


def build() -> list[str]:
    lines: list[str] = list(EVERYDAY)
    for template, values in [
        (TEMPLATES[0], PLACES), (TEMPLATES[3], PLACES),
        (TEMPLATES[1], PEOPLE), (TEMPLATES[4], PEOPLE),
        (TEMPLATES[2], HARD),
    ]:
        key = "place" if "{place}" in template else "person" if "{person}" in template else "hard"
        lines += [template.format(**{key: v}) for v in values]

    # Numbers, years, percents, money, counts — spoken as continuous words.
    for n in [1, 2, 3, 5, 7, 10, 11, 15, 20, 25, 50, 99, 100, 101, 365, 500,
              1000, 1086, 1829, 1985, 2026, 10000, 21196, 100000]:
        w = number_to_burmese(n)
        lines.append(f"ဒီမှာ {w} ခု ရှိပါတယ်။")
        lines.append(f"စုစုပေါင်း {w} ကျပ် ကုန်ကျပါတယ်။")
    for year in [1044, 1287, 1539, 1752, 1824, 1885, 1948, 1962, 1988, 2021]:
        lines.append(f"{number_to_burmese(year)} ခုနှစ်မှာ အရေးကြီးတဲ့ ဖြစ်ရပ် ဖြစ်ခဲ့ပါတယ်။")
    for pct in [5, 10, 25, 50, 75, 100]:
        lines.append(f"ဒီနှစ်မှာ {number_to_burmese(pct)} ရာခိုင်နှုန်း တိုးလာပါတယ်။")

    # Tone / minimal-contrast style lines (creaky ့, high း, plain).
    for word in ["ကာ", "ကား", "ကာ့", "လာ", "လား", "လာ့", "မာ", "မား", "မာ့",
                 "သူ", "သူး", "နေ့", "နေး", "ရေ", "ရေးး"]:
        lines.append(f"{word} ဆိုတဲ့ စကားလုံးကို သေချာ နားထောင်ပါ။")

    # Questions and narration openers/closers for documentary style.
    for place, hard in itertools.islice(itertools.product(PLACES, HARD), 40):
        lines.append(f"{place}မှာ {hard} အကြောင်း ပြောပြပါမယ်။")
    lines += [
        "ဒီသမိုင်းကို သိရင် သင်လည်း အံ့သြသွားပါလိမ့်မယ်။",
        "နောက်တစ်ပုဒ်မှာ ထပ်ပြီး တွေ့ကြရအောင်။",
        "သင်ရော ဒီအကြောင်းကို ကြားဖူးပါသလား။",
    ]
    # Deduplicate, keep order.
    return list(dict.fromkeys(lines))


def main() -> None:
    lines = build()
    out = Path(__file__).resolve().parents[1] / "data" / "sentence_bank.txt"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    stats = syllable_coverage(lines)
    print(json.dumps({"sentences": len(lines),
                      "unique_syllables": stats["unique_syllables"],
                      "total_syllables": stats["total_syllables"]},
                     ensure_ascii=False))


if __name__ == "__main__":
    main()
