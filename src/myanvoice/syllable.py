"""Burmese syllable segmentation.

Myanmar text has no spaces between words, so syllable breaking is a
critical first step before pronunciation conversion (Thu et al., HMM
based Myanmar TTS, Interspeech 2015). Burmese syllables are generally
consonant onset (+ medials) + vowel combination + optional coda, with
tone marks (့ creaky, း high) at the end.

This is a rule-based segmenter for narration text. It is approximate for
rare stacked/kinzi forms; the pronunciation lexicon in normalize.py and
native-ear evaluation remain the authority for exact pronunciation.
"""

from __future__ import annotations

import re

_CONSONANT = r"[\u1000-\u1021\u103f]"  # incl. ဿ (U+103F, ပိဿာ)
# Onset: consonant, optionally stacked (virama + consonant), medials,
# vowel signs, optional coda (consonant + asat), optional tone mark.
# Writers often type -င့် as င + ့ + ် (tone before asat), so the coda
# accepts both orders: စောင့် / တင့် must stay one syllable.
_SYLLABLE = re.compile(
    rf"""
    (?:{_CONSONANT}(?:\u1039{_CONSONANT})?   # onset (+ stacked)
       [\u103b-\u103e]*                       # medials ျ ြ ွ ှ
       [\u102b-\u1036\u1032-\u1035]*          # vowel signs
       (?:{_CONSONANT}?\u103a                # coda + asat ် (တော် = တ+ော+်)
          |{_CONSONANT}[\u1037\u1038]\u103a   # coda + tone + asat (စောင့်)
          |{_CONSONANT}\u1039(?={_CONSONANT}))?  # stacked coda (ပစ္စည်း = ပစ်+စည်း)
       \u1039?[\u1037\u1038]?                  # kinzi virama, tone ့ း
    )
    | [\u1023-\u102a]                        # independent vowel (+ coda:
       (?:{_CONSONANT}\u1039(?={_CONSONANT})   #   ဥက္ကဋ္ဌ = ဥက္+ကဋ္+ဌ
          |{_CONSONANT}\u103a)?[\u1037\u1038]?
    | [^\u1000-\u109f\s]                      # punctuation / latin / digit
    """,
    re.VERBOSE,
)


def syllables(text: str) -> list[str]:
    """Split Burmese text into syllables.

    >>> syllables("မြန်မာ")
    ['မြန်', 'မာ']
    >>> syllables("ပထမဆုံး")
    ['ပ', 'ထ', 'မ', 'ဆုံး']
    >>> syllables("ဆံတော်")
    ['ဆံ', 'တော်']
    """
    out: list[str] = []
    for token in text.split():
        pos = 0
        while pos < len(token):
            m = _SYLLABLE.match(token, pos)
            if not m or m.end() == pos:  # unknown char: keep as-is
                out.append(token[pos])
                pos += 1
                continue
            out.append(m.group(0))
            pos = m.end()
    return out


def syllable_coverage(texts: list[str]) -> dict:
    """Unique syllables + counts, for phonetically balanced corpus design.

    Thu et al. selected 5,276 sentences from 160,000 for 99.8% syllable
    coverage; MyanVoice uses the same idea when building recording sets.
    """
    from collections import Counter

    counter: Counter[str] = Counter()
    for text in texts:
        counter.update(s for s in syllables(text) if any("\u1000" <= c <= "\u109f" for c in s))
    return {"unique_syllables": len(counter), "total_syllables": sum(counter.values()),
            "counts": dict(counter.most_common())}
