"""Exact-pronunciation (အတိအကျ) rules, locked in as tests.

Every case here was corrected by a native Burmese ear during real
documentary narration production. If a change breaks one, it is wrong.
"""

from myanvoice import normalize, number_to_burmese, split_sentences


def test_continuous_words_never_split():
    # ပထမဆုံး is one word: never "ပထမ ဆုံး", never dropping ပ.
    assert normalize("ပထမ ဆုံး အကြိမ်").voice == "ပထမဆုံး အကြိမ်"
    assert normalize("ပထမ၊ ဆုံး အကြိမ်").voice == "ပထမဆုံး အကြိမ်"
    assert normalize("ပထမဆုံး အကြိမ်").voice == "ပထမဆုံး အကြိမ်"
    # ဆံတော် is continuous.
    assert normalize("ဆံ တော်").voice == "ဆံတော်"
    # Names stay joined.
    assert "ဦးပိန်တံတား" in normalize("ဦးပိန်တံတားပေါ်မှာ").voice
    assert "ပုဂံ အင်ပါယာ" in normalize("ပုဂံ အင်ပါယာ").voice
    assert "ပိတောက်" in normalize("ပိတောက်ပန်း").voice
    assert "ရေစိုရွှဲ" in normalize("ရေစိုရွှဲနေတဲ့").voice


def test_voice_aids_only_in_voice_text():
    result = normalize("ဒါကြောင့် နိုဘယ်ဆု ရခဲ့တယ်။")
    assert result.screen == "ဒါကြောင့် နိုဘယ်ဆု ရခဲ့တယ်။"
    assert result.voice == "ဒါ ကြောင့် နိုဘယ်၊ ဆု ရခဲ့တယ်။"


def test_numbers_as_continuous_words():
    assert number_to_burmese(25) == "နှစ်ဆယ့်ငါး"
    assert number_to_burmese(1086) == "တစ်ထောင့်ရှစ်ဆယ့်ခြောက်"
    assert number_to_burmese(1985) == "တစ်ထောင့်ကိုးရာရှစ်ဆယ့်ငါး"
    assert normalize("25% တိုးလာတယ်").voice == "နှစ်ဆယ့်ငါး ရာခိုင်နှုန်း တိုးလာတယ်"
    # Burmese digits too.
    assert normalize("၁၀၈၆ တိုင်").voice == "တစ်ထောင့်ရှစ်ဆယ့်ခြောက် တိုင်"


def test_year_screen_keeps_digits_separate():
    result = normalize("1985ခုနှစ်မှာ ဖြစ်ခဲ့တယ်။")
    assert result.screen == "1985 ခုနှစ်မှာ ဖြစ်ခဲ့တယ်။"
    assert result.voice.startswith("တစ်ထောင့်ကိုးရာရှစ်ဆယ့်ငါး ခုနှစ်")


def test_split_sentences():
    assert split_sentences("တစ်ကြောင်း။ နောက်တစ်ကြောင်း။") == [
        "တစ်ကြောင်း။",
        "နောက်တစ်ကြောင်း။",
    ]


def test_decimal_time_date_and_long_numbers():
    # Found by the 2026-12-12 self-audit: these used to be wrong or crash.
    assert normalize("3.5 ရာခိုင်နှုန်း").voice == "သုံးဒသမငါး ရာခိုင်နှုန်း"
    assert normalize("အပူချိန် 38.5 ဒီဂရီ").voice == "အပူချိန် သုံးဆယ့်ရှစ်ဒသမငါး ဒီဂရီ"
    assert normalize("မနက် 7:30 နာရီ").voice == "မနက် ခုနစ်နာရီခွဲ နာရီ"
    assert normalize("7:45").voice == "ခုနစ်နာရီ လေးဆယ့်ငါးမိနစ်"
    assert "ဒီဇင်ဘာ ဆယ့်နှစ် ရက်" in normalize("2026-12-12 ရက်နေ့").voice
    assert normalize("ဖုန်း 091234567").voice.startswith("ဖုန်း သုည ကိုး တစ်")


def test_money_fraction_range_negative_units():
    # Day 1 round 2 self-audit (user: keep checking, keep it running).
    assert normalize("ဈေးနှုန်း 1,500 ကျပ်").voice == "ဈေးနှုန်း တစ်ထောင့်ငါးရာ ကျပ်"
    assert normalize("-5 ဒီဂရီ").voice == "အနုတ် ငါး ဒီဂရီ"
    assert normalize("1/2 ခွက်").voice == "နှစ်ပုံတစ်ပုံ ခွက်"
    assert normalize("100-200 ယောက်").voice == "တစ်ရာမှ နှစ်ရာ ယောက်"
    assert normalize("$50").voice == "ဒေါ်လာ ငါးဆယ်"
    assert normalize("10 kg").voice == "ဆယ် ကီလိုဂရမ်"
    assert normalize("3rd အကြိမ်").voice == "တတိယ အကြိမ်"
    assert normalize("1,500,000 ကျပ်").voice == "တစ်သန်းငါးသိန်း ကျပ်"
    assert normalize("-2.5").voice == "အနုတ် နှစ်ဒသမငါး"


def test_spelling_variants_voice_only():
    n = normalize("ကျနော် တခု လိုချင်တယ်")
    assert n.screen == "ကျနော် တခု လိုချင်တယ်"
    assert n.voice == "ကျွန်တော် တစ်ခု လိုချင်တယ်"


def test_round5_dates_times_money_symbols():
    # 2026-12-12 evening self-audit (proverb reading round).
    assert normalize("2026-13-45").voice  # invalid date must not crash
    assert "ဒီဇင်ဘာ ဆယ့်နှစ် ရက်" in normalize("12/12/2026").voice
    assert "ဒီဇင်ဘာ ဆယ့်နှစ် ရက်" in normalize("2026/12/12").voice
    assert "ဒီဇင်ဘာ ဆယ့်နှစ် ရက်" in normalize("12.12.2026").voice
    assert normalize("10:30:45").voice == "ဆယ်နာရီ သုံးဆယ်မိနစ် လေးဆယ့်ငါးစက္ကန့်"
    assert normalize("0:30").voice == "ဆယ့်နှစ်နာရီခွဲ"
    assert normalize("9:00 AM").voice == "မနက် ကိုးနာရီ"
    assert normalize("9:00 PM").voice == "ညနေ ကိုးနာရီ"
    assert normalize("3:2").voice == "သုံး အချိုး နှစ်"
    assert normalize("1,234.56").voice == "တစ်ထောင့်နှစ်ရာသုံးဆယ့်လေးဒသမငါးခြောက်"
    assert normalize("$3.50").voice == "ဒေါ်လာ သုံးဒသမငါးသုည"
    assert normalize("€100").voice == "ယူရို တစ်ရာ"
    assert normalize("฿1000").voice == "ဘတ် တစ်ထောင်"
    assert normalize("30°C").voice == "သုံးဆယ် ဒီဂရီ စင်တီဂရိတ်"
    assert normalize(".5").voice == "သုညဒသမငါး"
    assert normalize("50% - 60%").voice == "ငါးဆယ် ရာခိုင်နှုန်းမှ ခြောက်ဆယ် ရာခိုင်နှုန်း"
    assert normalize("5th").voice == "ပဉ္စမ"
    assert normalize("21st").voice == "နှစ်ဆယ့်တစ်မြောက်"
    assert "+" not in normalize("ဖုန်း +95 9").voice
    # Legacy visual-order medial (old blogs): ြမန်မာ -> မြန်မာ in voice.
    assert normalize("ြမန်မာ").voice == "မြန်မာ"
    assert normalize("ြမန်မာ").screen == "ြမန်မာ"


def test_syllable_ngat_and_great_sa():
    from myanvoice.syllable import syllables
    assert syllables("စောင့်") == ["စောင့်"]
    assert syllables("တင့်") == ["တင့်"]
    assert syllables("ပိဿာ") == ["ပိ", "ဿာ"]
    assert syllables("ကဿပ") == ["က", "ဿ", "ပ"]
