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


def test_round6_units_currency_dates_versions():
    # 2026-12-13 self-audit (Ayeyarwady Wikipedia reading round):
    # infobox units km/ft/mi/m3/s/km2 and mixed English left symbols spoken.
    assert normalize("60 km/h").voice == "ခြောက်ဆယ် ကီလိုမီတာ တစ်နာရီနှုန်း"
    assert normalize("10km/h").voice == "ဆယ် ကီလိုမီတာ တစ်နာရီနှုန်း"
    assert normalize("5 ft").voice == "ငါး ပေ"
    assert normalize("3.5kg").voice == "သုံးဒသမငါး ကီလိုဂရမ်"
    assert normalize("၁၃,၀၀၀ m3/s").voice == "တစ်သောင်းသုံးထောင် ကုဗမီတာ တစ်စက္ကန့်နှုန်း"
    assert normalize("50$").voice == "ဒေါ်လာ ငါးဆယ်"
    assert normalize("USD 50").voice == "ဒေါ်လာ ငါးဆယ်"
    assert normalize("100 Ks").voice == "တစ်ရာ ကျပ်"
    assert normalize("1.5 million").voice == "တစ်ဒသမငါး သန်း"
    assert normalize("COVID-19").voice == "ကိုဗစ် ဆယ့်ကိုး"  # round 14
    assert normalize("-5").voice == "အနုတ် ငါး"  # real minus still works
    assert normalize("Version 2.0.1").voice == "Version နှစ် ဒသမ သုည ဒသမ တစ်"
    assert normalize("45°").voice == "လေးဆယ့်ငါး ဒီဂရီ"
    assert normalize("2x3").voice == "နှစ် မြှောက် သုံး"
    assert normalize("1.5x").voice == "တစ်ဒသမငါးဆ"
    assert "ဇန်နဝါရီ တစ် ရက်" in normalize("Jan 1, 2026").voice
    assert "ဇန်နဝါရီ ဆယ့်နှစ် ရက်" in normalize("12 Jan 2026").voice
    assert normalize("1st January").voice == "ဇန်နဝါရီ တစ် ရက်"
    assert normalize("No. 5").voice == "နံပါတ် ငါး"
    assert normalize("စားပီးပီ").voice == "စားပြီးပြီ"
    assert normalize("စားပီးပီ").screen == "စားပီးပီ"
    assert normalize("24/7").voice == "တစ်နေ့လုံး"
    assert normalize("147 m").voice == "တစ်ရာလေးဆယ့်ခုနစ် မီတာ"

def test_round7_shwedagon_coordinates_urls_phones_big_numbers():
    # 2026-12-13 self-audit (Shwedagon Wikipedia reading round).
    v = normalize("16°47′54″N 96°08′59″E").voice
    assert "မိနစ်" in v and "စက္ကန့် မြောက်" in v and "စက္ကန့် အရှေ့" in v
    assert "′" not in v and "″" not in v and "°" not in v
    assert normalize("BC ၆ ရာစု").voice == "ဘီစီ ခြောက် ရာစု"
    assert normalize("c. 1362").voice.startswith("ခန့်မှန်း")
    assert "မှ" in normalize("1825–1826").voice
    assert "ဒေါ့" in normalize("www.minsithu.org").voice
    assert "အက်" in normalize("a@gmail.com").voice
    assert normalize("#မြန်မာ").voice == "မြန်မာ"
    assert normalize("ဖုန်း 09-123-456-789").voice == \
        "ဖုန်း သုည ကိုး တစ် နှစ် သုံး လေး ငါး ခြောက် ခုနစ် ရှစ် ကိုး"
    assert "ဒီဇင်ဘာ" in normalize("12-12-2026").voice  # date, not phone
    assert normalize("½ ခွက်").voice == "နှစ်ပုံတစ်ပုံ ခွက်"
    assert normalize("5 MB").voice == "ငါး မဂ္ဂါဘိုက်"
    assert normalize("220 V").voice == "နှစ်ရာနှစ်ဆယ် ဗို့"
    assert normalize("10 in").voice == "ဆယ် လက်မ"
    assert normalize("5 + 3 = 8").voice == "ငါး ပေါင်း သုံး ညီမျှ ရှစ်"
    assert normalize("10 < 20").voice == "ဆယ် သည် နှစ်ဆယ် ထက် ငယ်သည်"
    assert normalize("~100").voice == "ခန့်မှန်း တစ်ရာ"
    assert normalize("ဟုကဲ့ သွားပီ").voice == "ဟုတ်ကဲ့ သွားပြီ"
    assert normalize("ဟုကဲ့").screen == "ဟုကဲ့"
    assert normalize("7.30 AM").voice == "မနက် ခုနစ်နာရီခွဲ"
    assert normalize("100,000,000 ကျပ်").voice == "ဆယ်ကုဋေ ကျပ်"
    assert number_to_burmese(1_000_000_000) == "တစ်ရာကုဋေ"
    assert normalize("112.17 m").voice.endswith("မီတာ")

    # Re-check regressions: loose unit/phone rules ate normal text.
    assert normalize("သူက A အဆင့် ရတယ်").voice == "သူက A အဆင့် ရတယ်"
    assert "လက်မ" not in normalize("စာအုပ် in English").voice
    assert "သုည" not in normalize("100-200-300").voice

def test_round8_inle_units_phones_time_ranges():
    # 2026-12-13 self-audit (Inle Lake reading round): infobox feet/
    # hectares/km 2, coordinates without seconds, spaced phones.
    assert normalize("116 km 2").voice == "တစ်ရာဆယ့်ခြောက် စတုရန်းကီလိုမီတာ"
    assert normalize("2,900 feet").voice == "နှစ်ထောင့်ကိုးရာ ပေ"
    assert normalize("12,000 hectares").voice == "တစ်သောင်းနှစ်ထောင် ဟက်တာ"
    assert normalize("1,000 sq ft").voice == "တစ်ထောင် စတုရန်းပေ"
    v = normalize("20°33′N 96°55′E").voice
    assert "မိနစ် မြောက်" in v and "မိနစ် အရှေ့" in v and "′" not in v
    assert normalize("MMK 5000").voice == "ကျပ် ငါးထောင်"
    assert normalize("Ks. 1,500").voice == "ကျပ် တစ်ထောင့်ငါးရာ"
    assert normalize("THB 100").voice == "ဘတ် တစ်ရာ"
    assert normalize("3 hrs 30 mins").voice == "သုံး နာရီ သုံးဆယ် မိနစ်"
    assert normalize("2.5 L").voice == "နှစ်ဒသမငါး လီတာ"
    assert normalize("10:00-11:00").voice == "ဆယ်နာရီမှ ဆယ့်တစ်နာရီ"
    assert normalize("7:30-8:30 AM").voice == "မနက် ခုနစ်နာရီခွဲမှ ရှစ်နာရီခွဲ"
    assert normalize("9 AM - 5 PM").voice == "မနက် ကိုးနာရီမှ ညနေ ငါးနာရီ"
    assert normalize("9am-5pm").voice == "မနက် ကိုးနာရီမှ ညနေ ငါးနာရီ"
    assert normalize("ဖုန်း 09 123 456 789").voice == \
        "ဖုန်း သုည ကိုး တစ် နှစ် သုံး လေး ငါး ခြောက် ခုနစ် ရှစ် ကိုး"
    assert normalize("09-1234567").voice.startswith("သုည ကိုး")
    assert normalize("+959123456789").voice.startswith("ကိုး ငါး ကိုး")
    assert "ဒီဇင်ဘာ ဆယ့်သုံး ရက်" in normalize("13/12/26").voice
    assert "ဒီဇင်ဘာ ဆယ့်သုံး ရက်" in normalize("2026.12.13").voice
    assert normalize("Python 3.12").voice == "Python သုံး ဒသမ ဆယ့်နှစ်"
    assert normalize("v2.0").voice == "ဗားရှင်း နှစ်ဒသမသုည"
    assert normalize("4G/5G").voice == "လေး ဂျီ နှင့် ငါး ဂျီ"
    assert normalize("၅၀%–၆၀%").voice == \
        "ငါးဆယ် ရာခိုင်နှုန်းမှ ခြောက်ဆယ် ရာခိုင်နှုန်း"
    assert "စလက်ရှ်" in normalize("အိမ်နံပါတ် ၁၂၃/၄၅").voice
    assert normalize("မသိဝူး ခင်ညား").voice == "မသိဘူး ခင်ဗျာ"
    assert normalize("မသိဝူး").screen == "မသိဝူး"
    # Re-check guards: names/prose must not be eaten by unit rules.
    assert normalize("Min SiThu").voice == "Min SiThu"
    assert "သုည" not in normalize("100-200-300").voice

def test_round9_mandalay_density_timezone_codes():
    # 2026-12-13 self-audit (Mandalay reading round): infobox density
    # 7500/km2, UTC+6:30, space thousands, domain .mm eaten as mm.
    assert normalize("၇၅၀၀/km ၂").voice == \
        "ခုနစ်ထောင့်ငါးရာ တစ်စတုရန်းကီလိုမီတာလျှင်"
    assert normalize("19000/sq mi").voice == \
        "တစ်သောင်းကိုးထောင် တစ်စတုရန်းမိုင်လျှင်"
    assert normalize("UTC+6:30").voice == "ယူတီစီ အပေါင်း ခြောက်နာရီခွဲ"
    assert normalize("GMT+7").voice == "ယူတီစီ အပေါင်း ခုနစ်နာရီ"
    assert normalize("UTC-5").voice == "ယူတီစီ အနုတ် ငါးနာရီ"
    assert "တစ်သန်း" in normalize("လူဦးရေ ၁ ၂၂၅ ၅၅၃ ယောက်").voice
    assert normalize("emandalay.gov.mm").voice == \
        "emandalay ဒေါ့ gov ဒေါ့ mm"
    assert normalize("ha ha ရယ်တယ်").voice == "ha ha ရယ်တယ်"
    assert normalize("သွေးပေါင် 120/80 mmHg").voice == \
        "သွေးပေါင် တစ်ရာနှစ်ဆယ် ရှစ်ဆယ် မီလီမီတာ မာကျူရီ"
    assert normalize("72 bpm").voice == "ခုနစ်ဆယ့်နှစ် ဘီပီအမ်"
    assert normalize("2000 kcal").voice == "နှစ်ထောင် ကီလိုကယ်လိုရီ"
    assert normalize("100 mg").voice == "တစ်ရာ မီလီဂရမ်"
    assert normalize("Gate 12A").voice == "Gate ဆယ့်နှစ် A"
    assert normalize("5A current").voice == "ငါး အမ်ပီယာ current"
    assert normalize("လေယာဉ် 8M333").voice == "လေယာဉ် ရှစ် M သုံး သုံး သုံး"
    assert normalize("VZ822").voice == "VZ ရှစ် နှစ် နှစ်"
    assert normalize("FY2026").voice == "ဘဏ္ဍာနှစ် နှစ်ထောင့်နှစ်ဆယ့်ခြောက်"
    assert normalize("Q1 2026").voice == "ပထမ သုံးလပတ် နှစ်ထောင့်နှစ်ဆယ့်ခြောက်"
    assert normalize("အချိုး 3:2:1").voice == "အချိုး သုံး အချိုး နှစ် အချိုး တစ်"
    assert normalize("7:45:10").voice == \
        "ခုနစ်နာရီ လေးဆယ့်ငါးမိနစ် ဆယ်စက္ကန့်"
    assert normalize("scale 1:50").voice == "scale တစ် အချိုး ငါးဆယ်"
    assert normalize("၇း၃၀").voice == "ခုနစ်နာရီခွဲ"
    assert normalize("Fri 13 Dec").voice == "သောကြာနေ့ ဒီဇင်ဘာ ဆယ့်သုံး ရက်"
    assert normalize("the sun rises").voice == "the sun rises"
    assert normalize("may 5 people").voice == "may ငါး people"
    assert normalize("$50/day").voice == "ဒေါ်လာ ငါးဆယ် တစ်နေ့လျှင်"
    assert normalize("5000 ကျပ်/နေ့").voice == "ငါးထောင် ကျပ် တစ်နေ့လျှင်"
    assert normalize("60 mph").voice == "ခြောက်ဆယ် မိုင် တစ်နာရီနှုန်း"
    assert normalize("35 sqm").voice == "သုံးဆယ့်ငါး စတုရန်းမီတာ"
    assert normalize("50 percent").voice == "ငါးဆယ် ရာခိုင်နှုန်း"
    assert normalize("*123#").voice == "ကြယ်ပွင့် တစ် နှစ် သုံး ဟက်ရှ်"
    assert normalize("ဖုန်း +95 9 425 123 456").voice.startswith("ဖုန်း ကိုး ငါး ကိုး")
    assert normalize("သင်းချိုင်း").voice == "သင်္ချိုင်း"
    assert normalize("သင်းချိုင်း").screen == "သင်းချိုင်း"
    # Re-check guards: lists/phones must not join as space thousands.
    assert normalize("100 200 300").voice == "တစ်ရာ နှစ်ရာ သုံးရာ"
    assert "သုည ကိုး" in normalize("ဖုန်း 09 123 456 789").voice


def test_round10_yangon_datetime_scores_tech_slang():
    # Yangon infobox/article patterns.
    assert normalize("အချိန်ဇုန် အာရှ/ရန်ကုန်").voice == "အချိန်ဇုန် အာရှ ရန်ကုန်"
    assert normalize("ပင်လယ်ဝမှ ၂၁-မိုင် ဝေးသည်").voice == \
        "ပင်လယ်ဝမှ နှစ်ဆယ့်တစ် မိုင် ဝေးသည်"
    assert normalize("• မြို့ပေါ် ၅,၁၆၀,၅၁၂").voice == \
        "မြို့ပေါ် ငါးသန်းတစ်သိန်းခြောက်သောင်းငါးရာဆယ့်နှစ်"
    # ISO datetime is date + clock, never a minus chain.
    assert normalize("2026-12-14T07:30:00").voice == \
        "နှစ်ထောင့်နှစ်ဆယ့်ခြောက် ခုနှစ် ဒီဇင်ဘာ ဆယ့်လေး ရက် ခုနစ်နာရီခွဲ"
    # 12 AM = midnight, 12 PM = noon.
    assert normalize("12:00 AM").voice == "သန်းခေါင် ဆယ့်နှစ်နာရီ"
    assert normalize("12:00 PM").voice == "နေ့လယ် ဆယ့်နှစ်နာရီ"
    assert normalize("7 p.m.").voice == "ညနေ ခုနစ်နာရီ"
    # Score/rating slash is "out of"; a true fraction keeps ပုံ.
    assert normalize("ရမှတ် 85/100").voice == "ရမှတ် တစ်ရာ မှာ ရှစ်ဆယ့်ငါး"
    assert normalize("rating 4.5/5").voice == "rating ငါး မှာ လေးဒသမငါး"
    assert normalize("1/2").voice == "နှစ်ပုံတစ်ပုံ"
    # US date only when Myanmar order is impossible.
    assert normalize("12/14/2026").voice == \
        normalize("14/12/2026").voice
    # Titles, labels, masked tails, ID digit-by-digit.
    assert normalize("Dr. Aung").voice == "ဒေါက်တာ Aung"
    assert normalize("ဖုန်း ext. 123").voice == "ဖုန်း လိုင်းခွဲ တစ်ရာနှစ်ဆယ့်သုံး"
    assert normalize("အကောင့် ****1234").voice == \
        "အကောင့် နောက်ဆုံးဂဏန်း တစ် နှစ် သုံး လေး"
    assert normalize("passport AB1234567").voice == \
        "passport AB တစ် နှစ် သုံး လေး ငါး ခြောက် ခုနစ်"
    assert normalize("အတိုးနှုန်း 10% p.a.").voice == \
        "အတိုးနှုန်း ဆယ် ရာခိုင်နှုန်း တစ်နှစ်လျှင်"
    # Rooms/grades/connectors keep their letter.
    assert normalize("တိုက်ခန်း 4B").voice == "တိုက်ခန်း လေး B"
    assert normalize("အဆင့် A+").voice == "အဆင့် A အပေါင်း"
    assert normalize("USB-C").voice == "ယူအက်စ်ဘီ စီ"  # round 14
    assert normalize("Wi-Fi 6E").voice == "ဝိုင်ဖိုင် ခြောက် E"
    assert normalize("Grade 10").voice == "အတန်း ဆယ်"
    # Tech/social units and counts.
    assert normalize("CPU 3.2GHz").voice == "CPU သုံးဒသမနှစ် ဂစ်ဂါဟတ်ဇ်"
    assert normalize("battery 5000mAh").voice == \
        "battery ငါးထောင် မီလီအမ်ပီယာနာရီ"
    assert normalize("60 fps").voice == "ခြောက်ဆယ် ဖရိမ် တစ်စက္ကန့်နှုန်း"
    assert normalize("4K").voice == "လေး ကေ"
    assert normalize("1080p").voice == "တစ်ထောင့်ရှစ်ဆယ် ပီ"
    assert normalize("like 1.2K").voice == "like တစ်ဒသမနှစ် ထောင်"
    assert normalize("followers 10K").voice == "followers ဆယ် ထောင်"
    assert normalize("S02E03").voice == "အတွဲ နှစ် အပိုင်း သုံး"
    assert normalize("အရေအတွက် x5").voice == "အရေအတွက် ငါး ခု"
    assert normalize("စိုထိုင်းဆ 80% RH").voice == \
        "စိုထိုင်းဆ ရှစ်ဆယ် ရာခိုင်နှုန်း"
    assert normalize("50% off").voice == "ငါးဆယ် ရာခိုင်နှုန်း လျှော့ဈေး"
    assert normalize("15 knots").voice == "ဆယ့်ငါး နော့"
    # Fiscal year, halves, decade, century.
    assert normalize("2026/27").voice == \
        "ဘဏ္ဍာနှစ် နှစ်ထောင့်နှစ်ဆယ့်ခြောက် နှစ်ဆယ့်ခုနစ်"
    assert normalize("H1/H2").voice == "ပထမ နှစ်ဝက် နှင့် ဒုတိယ နှစ်ဝက်"
    assert normalize("1990s").voice == \
        "တစ်ထောင့်ကိုးရာကိုးဆယ် ပြည့်နှစ်များ"
    assert normalize("21st century").voice == "နှစ်ဆယ့်တစ်မြောက် ရာစု"
    # Chat spelling/elongation: voice standard, screen keeps writer's.
    assert normalize("မဂ်လာပါ").voice == "မင်္ဂလာပါ"
    assert normalize("မဂ်လာပါ").screen == "မဂ်လာပါ"
    assert normalize("စျေးနှုန်း").voice == "ဈေးနှုန်း"
    assert normalize("ဘလောက်လဲ").voice == "ဘယ်လောက်လဲ"
    assert normalize("ကောင်းးးတယ်!!!").voice == "ကောင်းတယ်!"


def test_round11_aung_san_stacked_duration_codes_slang():
    # Stacked (virama) consonant is the coda of the previous syllable.
    from myanvoice.syllable import syllables
    assert syllables("ပစ္စည်း") == ["ပစ္", "စည်း"]
    assert syllables("မေတ္တာ") == ["မေတ္", "တာ"]
    assert syllables("ဥက္ကဋ္ဌ") == ["ဥက္", "ကဋ္", "ဌ"]
    assert syllables("သက္ကရာဇ်") == ["သက္", "က", "ရာဇ်"]
    assert syllables("အင်္ဂလိပ်") == ["အင်္", "ဂ", "လိပ်"]  # kinzi unchanged
    # Aung San article: spaced academic-year range is မှ, never အနုတ်;
    # small-number spaced minus stays math.
    assert normalize("၁၉၃၅ - ၃၆ ပညာသင်နှစ်").voice == \
        "တစ်ထောင့်ကိုးရာသုံးဆယ့်ငါး မှ သုံးဆယ့်ခြောက် ပညာသင်နှစ်"
    assert normalize("5 - 3").voice == "ငါး အနုတ် သုံး"
    assert normalize("(အင်္ဂလိပ်: General Aung San)").voice == \
        "အင်္ဂလိပ်၊ General Aung San"
    # Duration shorthand; decade guard still wins over 90s-style s.
    assert normalize("1h30m").voice == "တစ် နာရီ သုံးဆယ် မိနစ်"
    assert normalize("90s").voice == "ကိုးဆယ် စက္ကန့်"
    assert "ပြည့်နှစ်များ" in normalize("1990s").voice
    # Codes digit by digit; No. before a letter label.
    assert normalize("OTP 482913").voice == "OTP လေး ရှစ် နှစ် ကိုး တစ် သုံး"
    assert normalize("PIN 1234").voice == "PIN တစ် နှစ် သုံး လေး"
    assert normalize("လက်မှတ် No. A-123").voice == \
        "လက်မှတ် နံပါတ် A တစ် နှစ် သုံး"
    # Weekday range, division, neighbouring scale, lowercase ks.
    assert normalize("Mon-Fri").voice == "တနင်္လာနေ့မှ သောကြာနေ့"
    assert normalize("10 ÷ 2").voice == "ဆယ် ကို နှစ် နဲ့ စား"
    assert normalize("1 lakh").voice == "တစ် သိန်း"
    assert normalize("50000ks").voice == "ငါးသောင်း ကျပ်"
    assert normalize("2.5 percentage points").voice == \
        "နှစ်ဒသမငါး ရာခိုင်နှုန်းပွိုင့်"
    # Chat future မာလား glued to verb; spaced မာ လား (hard?) untouched.
    assert normalize("စားမာလား").voice == "စားမှာလား"
    assert normalize("ဘယ်သွားမာလဲ").voice == "ဘယ်သွားမှာလဲ"
    assert normalize("ဒါ မာ လား").voice == "ဒါ မာ လား"
    assert normalize("သိဘူး").voice == "မသိဘူး"
    assert normalize("မသိဘူး").voice == "မသိဘူး"


def test_round12_bagan_scores_phones_symbols_slang():
    # Sports score is two numbers side by side, never a range; a plain
    # ascending range with a counter stays မှ.
    assert normalize("ဘောလုံးပွဲ ၂-၀ နဲ့ ပြီးခဲ့တယ်။").voice == \
        "ဘောလုံးပွဲ နှစ် သုည နဲ့ ပြီးခဲ့တယ်။"
    assert normalize("အနိုင်အရှုံး 3-1 နဲ့ နိုင်ခဲ့တယ်။").voice == \
        "အနိုင်အရှုံး သုံး တစ် နဲ့ နိုင်ခဲ့တယ်။"
    assert normalize("တင်းနစ် 6-4, 6-3 နဲ့ နိုင်တယ်။").voice == \
        "တင်းနစ် ခြောက် လေး၊ ခြောက် သုံး နဲ့ နိုင်တယ်။"
    assert normalize("ကလေး ၅-၁၀ ယောက်").voice == "ကလေး ငါးမှ ဆယ် ယောက်"
    assert normalize("100-200 ယောက်").voice == "တစ်ရာမှ နှစ်ရာ ယောက်"
    # Bare Burmese weekday range, no နေ့.
    assert normalize("တနင်္လာ-သောကြာ ဖွင့်ပါတယ်။").voice == \
        "တနင်္လာမှ သောကြာ ဖွင့်ပါတယ်။"
    assert normalize("စနေ-တနင်္ဂနွေ ပိတ်တယ်").voice == \
        "စနေမှ တနင်္ဂနွေ ပိတ်တယ်"
    # International phones digit by digit, any country code; the
    # space-thousands rule must never join +1 415 555 0132.
    assert normalize("+66 62 663 9579").voice == \
        "ခြောက် ခြောက် ခြောက် နှစ် ခြောက် ခြောက် သုံး ကိုး ငါး ခုနစ် ကိုး"
    assert normalize("+1 415 555 0132").voice == \
        "တစ် လေး တစ် ငါး ငါး ငါး ငါး သုည တစ် သုံး နှစ်"
    assert normalize("extension 123").voice == "လိုင်းခွဲ တစ်ရာနှစ်ဆယ့်သုံး"
    # ISBN/DOI labels digit by digit.
    assert normalize("ISBN 978-0-13-468599-1").voice == \
        "ISBN ကိုး ခုနစ် ရှစ်၊ သုည၊ တစ် သုံး၊ လေး ခြောက် ရှစ် ငါး ကိုး ကိုး၊ တစ်"
    assert normalize("DOI: 10.1000/xyz123").voice == \
        "ဒီအိုအိုင် တစ် သုည ဒေါ့ တစ် သုည သုည သုည စလက်ရှ် xyz တစ် နှစ် သုံး"
    # Abbreviations, acronyms, spoon units, phase, IP.
    assert normalize("A vs. B").voice == "A နှင့် B"
    assert normalize("ပန်းသီး etc.").voice == "ပန်းသီး စသည်ဖြင့်"
    assert "ယူနက်စကို" in normalize("UNESCO ကမ္ဘာ့အမွေအနှစ်").voice
    assert normalize("who is it").voice == "who is it"  # pronoun guard
    assert normalize("2 tbsp").voice == "နှစ် ထမင်းစားဇွန်း"
    assert normalize("1 tsp").voice == "တစ် လက်ဖက်ရည်ဇွန်း"
    assert normalize("3-phase").voice == "သုံး ဖေ့စ်"
    assert normalize("IP68").voice == "အိုင်ပီ ခြောက်ဆယ့်ရှစ်"  # round 14
    assert normalize("IPv4 နဲ့ IPv6").voice == "အိုင်ပီ ဗွီ လေး နဲ့ အိုင်ပီ ဗွီ ခြောက်"
    # Chat variants: ဝူး negatives, ပီ for ပြီ (voice only).
    n = normalize("မရှိဝူး ရပီ ကောင်းပီ")
    assert n.screen == "မရှိဝူး ရပီ ကောင်းပီ"
    assert n.voice == "မရှိဘူး ရပြီ ကောင်းပြီ"
    # Approximate range, math relations, formulae glyphs.
    assert normalize("50%~60%").voice == \
        "ခန့်မှန်း ငါးဆယ် ရာခိုင်နှုန်းမှ ခြောက်ဆယ် ရာခိုင်နှုန်း"
    assert normalize("5~10 ယောက်").voice == "ခန့်မှန်း ငါးမှ ဆယ် ယောက်"
    assert normalize("~100 ယောက်").voice == "ခန့်မှန်း တစ်ရာ ယောက်"
    assert normalize("π ≈ 3.14").voice == "ပိုင် ခန့်မှန်း သုံးဒသမတစ်လေး"
    assert normalize("x ≤ 5").voice == "x သည် ငါး ထက် မကြီးသည်"
    assert normalize("5 ≠ 6").voice == "ငါး သည် ခြောက် နှင့် မတူသည်"
    assert normalize("H₂O").voice == "H နှစ် O"
    assert normalize("① ② ③").voice == "တစ် နှစ် သုံး"
    assert normalize("5★ အဆင့်").voice == "ငါး ကြယ် အဆင့်"
    assert normalize("ရန်ကုန် → မန္တလေး").voice == "ရန်ကုန် သို့ မန္တလေး"
    # Decimal amount + currency code (decimal already Burmese words).
    assert normalize("35.5 THB ပါ").voice == "သုံးဆယ့်ငါးဒသမငါး ဘတ် ပါ"
    assert normalize("50.5 USD").voice == "ငါးဆယ်ဒသမငါး ဒေါ်လာ"
    # Latin list comma is a ၊ pause in voice text.
    assert normalize("စာရင်း: ၁, ၂, ၃").voice == "စာရင်း၊ တစ်၊ နှစ်၊ သုံး"
    # Bagan article formats: roman criteria, spelled-out UTC offset,
    # letter ဝ typed for zero ၀ (real ဝ words untouched).
    assert normalize("စံနှုန်း (iii)(iv)(vi)").voice == "စံနှုန်း သုံး လေး ခြောက်"
    assert normalize("UTC+ ၆ နာရီ ၃၀ မိနစ်").voice == \
        "ယူတီစီ အပေါင်း ခြောက်နာရီခွဲ"
    assert normalize("မိုးရေချိန် ၅၀ဝ မှ ၁,ဝဝဝ မီလီမီတာ").voice == \
        "မိုးရေချိန် ငါးရာ မှ တစ်ထောင် မီလီမီတာ"
    assert normalize("၅ ဝန်ထမ်း").voice == "ငါး ဝန်ထမ်း"


def test_round13_asean_roman_ip_emoji_slang():
    # Percent range with % only on the second number; score guard.
    assert normalize("50-60%").voice == "ငါးဆယ်မှ ခြောက်ဆယ် ရာခိုင်နှုန်း"
    assert normalize("ဘောလုံးပွဲ ၂-၀").voice == "ဘောလုံးပွဲ နှစ် သုည"
    # Roman numerals after a label word; pronoun I stays Latin.
    assert normalize("အခန်း IV").voice == "အခန်း လေး"
    assert normalize("Chapter IV").voice == "အခန်း လေး"
    assert normalize("World War II").voice == "ဒုတိယကမ္ဘာစစ်"  # round 64: name, not War+နှစ်
    assert normalize("I am here").voice == "I am here"
    # Loanwords in Burmese sounds; addresses keep အက်/ဒေါ့.
    assert normalize("e-mail ပို့ပါ").voice == "အီးမေးလ် ပို့ပါ"
    assert normalize("Wi-Fi မရဘူး").voice == "ဝိုင်ဖိုင် မရဘူး"
    assert normalize("itsmeminsithu@gmail.com").voice == \
        "itsmeminsithu အက် gmail ဒေါ့ com"
    assert normalize("OK လား").voice == "အိုကေ လား"
    assert normalize("e-ASEAN").voice == "အီး အာဆီယံ"
    # Version label, negative currency, spaced duration, IP address.
    assert normalize("v1.2.3").voice == "ဗားရှင်း တစ် ဒသမ နှစ် ဒသမ သုံး"
    assert normalize("-$50").voice == "အနုတ် ဒေါ်လာ ငါးဆယ်"
    assert normalize("1h 30m").voice == "တစ် နာရီ သုံးဆယ် မိနစ်"
    assert normalize("192.168.1.1").voice == \
        "တစ်ရာကိုးဆယ့်နှစ် ဒေါ့ တစ်ရာခြောက်ဆယ့်ရှစ် ဒေါ့ တစ် ဒေါ့ တစ်"
    # Abbreviations; the name Min is never a minimum.
    assert normalize("approx. 50").voice == "ခန့်မှန်း ငါးဆယ်"
    assert normalize("min 5 max 10").voice == "အနည်းဆုံး ငါး အများဆုံး ဆယ်"
    assert normalize("Min SiThu").voice == "Min SiThu"
    # Emoji are decoration; list markers keep no space before ။.
    assert normalize("ကောင်းတယ် 😀").voice == "ကောင်းတယ်"
    assert normalize("၁။ ပထမ ၂။ ဒုတိယ").voice == "တစ်။ ပထမ နှစ်။ ဒုတိယ"
    # ASEAN article formats: trillion, offset range, ASEAN+3, GDP/ICT.
    assert normalize("$9.731 trillion").voice == \
        "ဒေါ်လာ ကိုးဒသမခုနစ်သုံးတစ် ထရီလီယံ"
    assert normalize("UTC +06:30 to +09:00").voice == \
        "ယူတီစီ အပေါင်း ခြောက်နာရီခွဲမှ အပေါင်း ကိုးနာရီ"
    assert normalize("အာဆီယံ+၃").voice == "အာဆီယံ အပေါင်း သုံး"
    assert normalize("GDP နဲ့ ICT").voice == "ဂျီဒီပီ နဲ့ အိုင်စီတီ"
    assert normalize("9 to 5").voice == "ကိုး မှ ငါး"
    # Chat slang: မယ် shortened to မေ, လား to လာ; real words safe.
    n = normalize("သွားမေ နေကောင်းလာ")
    assert n.screen == "သွားမေ နေကောင်းလာ"
    assert n.voice == "သွားမယ် နေကောင်းလား"
    assert normalize("သူလာတယ်").voice == "သူလာတယ်"
    assert normalize("မေလမှာ").voice == "မေလမှာ"
    # Spelling variants incl. the ASEAN article's own Bangkok forms.
    assert normalize("သဌေး ဘာလည်း").voice == "သူဌေး ဘာလဲ"
    assert normalize("ဗန်ကောက်မြို့").voice == "ဘန်ကောက်မြို့"
    assert normalize("တိုးတတ်မှု").voice == "တိုးတက်မှု"


def test_round14_thingyan_foreign_brands_codes():
    # Foreign scripts dropped in voice only; baht sign kept.
    n = normalize("ထိုင်း (ဆုန်ကရန် - ထိုင်း: สงกรานต์) မှာ ကျင်းပပါတယ်။")
    assert "สงกรานต์" in n.screen and "สงกรานต์" not in n.voice
    assert normalize("တရုတ်: 中文 ဖြစ်ပါတယ်။").voice == "တရုတ်၊ ဖြစ်ပါတယ်။"
    assert normalize("฿1000").voice == "ဘတ် တစ်ထောင်"
    # Spaced century/unit ranges are မှ; bare minus stays math.
    assert "အနုတ်" not in normalize("၁၁ - ၁၃ ရာစု အတွင်း").voice
    assert "အနုတ်" not in normalize("၁၉ ရာစု - ၂၀ ရာစု").voice
    assert "အနုတ်" not in normalize("ကလေး ၅ - ၁၀ ယောက်").voice
    assert normalize("5 - 3 = 2").voice == "ငါး အနုတ် သုံး ညီမျှ နှစ်"
    # Product codes: letter by name, number as number.
    assert normalize("A4 စာရွက်").voice == "အေ လေး စာရွက်"
    assert normalize("Samsung Galaxy S24").voice == \
        "ဆမ်ဆောင်း ဂလက်ဆီ အက်စ် နှစ်ဆယ့်လေး"
    assert normalize("PS5").voice == "ပီအက်စ် ငါး"
    assert normalize("H1N1 ရောဂါ").voice == "အိတ်ချ် တစ် အင် တစ် ရောဂါ"
    # Brands/acronyms in Burmese sounds, voice only.
    n = normalize("Facebook မှာ YouTube နဲ့ TikTok ကြည့်ပါ။")
    assert n.screen.startswith("Facebook")
    assert n.voice == "ဖေ့စ်ဘွတ် မှာ ယူကျူ့ နဲ့ တိက်တော့ ကြည့်ပါ။"
    assert normalize("iPhone 15 Pro Max").voice == \
        "အိုင်ဖုန်း ဆယ့်ငါး ပရို မက်စ်"
    assert normalize("HDMI ကြိုး").voice == "အိတ်ချ်ဒီအမ်အိုင် ကြိုး"
    assert normalize("COVID-19").voice == "ကိုဗစ် ဆယ့်ကိုး"
    # Typed dash, markdown emphasis, @mention; masking stars kept.
    assert normalize("အော်--- ဒီလိုလား။").voice == "အော်၊ ဒီလိုလား။"
    assert normalize("စာသား **အထူ** ဖြစ်ပါတယ်။").voice == \
        "စာသား အထူ ဖြစ်ပါတယ်။"
    assert "နောက်ဆုံးဂဏန်း" in normalize("အကောင့် ****1234").voice
    assert normalize("@minsithu ကို ပြောပါ။").voice == "minsithu ကို ပြောပါ။"
    assert "အက်" in normalize("a@gmail.com ကို ပို့ပါ။").voice
    # Currency symbol keeps the space before it.
    assert normalize("ဈေးနှုန်း $5 မှ $10 အထိ").voice == \
        "ဈေးနှုန်း ဒေါ်လာ ငါး မှ ဒေါ်လာ ဆယ် အထိ"
    # Thingyan spelling variants, voice only.
    n = normalize("သင်းကြန် ပွဲတော်")
    assert n.screen == "သင်းကြန် ပွဲတော်" and n.voice == "သင်္ကြန် ပွဲတော်"
    # Guards.
    assert normalize("Gate 12A").voice == "Gate ဆယ့်နှစ် A"
    assert normalize("ပထမဆုံး").voice == "ပထမဆုံး"


def test_round15_food_units_labels_variants():
    # "3 in 1" is a product name, never inches; real inches stay.
    assert normalize("ကော်ဖီ 3 in 1 တစ်ထုပ်").voice == \
        "ကော်ဖီ သရီး အင် ဝမ်း တစ်ထုပ်"
    assert normalize("ခေါင်းလျှော်ရည် 3-in-1").voice == \
        "ခေါင်းလျှော်ရည် သရီး အင် ဝမ်း"
    assert normalize("ခါး 32 in").voice == "ခါး သုံးဆယ့်နှစ် လက်မ"
    assert normalize("အရပ် 5 ft 4 in").voice == "အရပ် ငါး ပေ လေး လက်မ"
    # Kitchen/lab units, digit-anchored; World Cup is never a cup.
    assert normalize("1 cup ရေ").voice == "တစ် ခွက် ရေ"
    assert normalize("8 oz နို့").voice == "ရှစ် အောင်စ နို့"
    assert normalize("12 fl oz နို့").voice == "ဆယ့်နှစ် အရည်အောင်စ နို့"
    assert normalize("World Cup ကြည့်တယ်").voice == "World Cup ကြည့်တယ်"
    assert normalize("ဆီ 1 l ဝယ်တယ်").voice == "ဆီ တစ် လီတာ ဝယ်တယ်"
    assert normalize("သွေးတွင်းသကြား 110 mg/dL").voice == \
        "သွေးတွင်းသကြား တစ်ရာဆယ် မီလီဂရမ် တစ်ဒက်ဆီလီတာလျှင်"
    assert normalize("BMI 25.5 ရှိတယ်").voice == \
        "ဘီအမ်အိုင် နှစ်ဆယ့်ငါးဒသမငါး ရှိတယ်"
    assert normalize("MSG ထည့်ပါ").voice == "အမ်အက်စ်ဂျီ ထည့်ပါ"
    # Labels and promo phrase.
    assert normalize("Step 1 ဆန်ဆေးပါ").voice == "အဆင့် တစ် ဆန်ဆေးပါ"
    assert normalize("step by step လုပ်ပါ").voice == "တစ်ဆင့်ချင်း လုပ်ပါ"
    assert normalize("Part 1 ကြည့်ပါ").voice == "အပိုင်း တစ် ကြည့်ပါ"
    assert normalize("Level 5 ရောက်ပြီ").voice == "လယ်ဗယ် ငါး ရောက်ပြီ"
    assert normalize("buy 1 get 1 free").voice == \
        "တစ် ခု ဝယ်၊ တစ် ခု အခမဲ့"
    # Kitchen loanwords, voice only.
    n = normalize("rice cooker နဲ့ ချက်တယ်")
    assert n.screen == "rice cooker နဲ့ ချက်တယ်"
    assert n.voice == "ထမင်းပေါင်းအိုး နဲ့ ချက်တယ်"
    assert normalize("air fryer ထဲ ထည့်ပါ").voice == \
        "အဲယားဖရိုင်ယာ ထဲ ထည့်ပါ"
    assert normalize("microwave မှာ နွှေးပါ").voice == \
        "မိုက်ခရိုဝေ့ဖ် မှာ နွှေးပါ"
    assert normalize("instant noodles စားတယ်").voice == \
        "အင်စတန့် ခေါက်ဆွဲ စားတယ်"
    # Food spelling variants, voice only (screen keeps the writing).
    for written, spoken in [("မြန့်မာ့ မုန့်မျိုးစုံ", "မြန်မာ့ မုန့်မျိုးစုံ"),
                            ("စတုဒီသာ ကျွေးတယ်", "စတုဒိသာ ကျွေးတယ်"),
                            ("မြီးရှေ စားမယ်", "မြီးရှည် စားမယ်"),
                            ("ဆနွင်း ထည့်ပါ", "နနွင်း ထည့်ပါ"),
                            ("လဘက်သုပ် စားတယ်", "လက်ဖက်သုပ် စားတယ်"),
                            ("တိုဟူးသုပ်", "တို့ဖူးသုပ်"),
                            ("တို့ဟူး ကြော်", "တို့ဖူး ကြော်"),
                            ("မုန့်ဟင်းခါး စားတယ်", "မုန့်ဟင်းခါး စားတယ်")]:
        n = normalize(written)
        assert n.screen == written and n.voice == spoken, written
    # Guards.
    assert normalize("Gate 12A").voice == "Gate ဆယ့်နှစ် A"
    assert normalize("ပထမဆုံး").voice == "ပထမဆုံး"


def test_round16_ayeyarwady_units_labels_variants():
    # Discharge/volume units from the Ayeyarwady infobox.
    assert normalize("၄၅၉,၀၉၁ cu ft/s").voice == \
        "လေးသိန်းငါးသောင်းကိုးထောင့်ကိုးဆယ့်တစ် ကုဗပေ တစ်စက္ကန့်နှုန်း"
    assert normalize("10 cu m").voice == "ဆယ် ကုဗမီတာ"
    assert normalize("5 cu yd").voice == "ငါး ကုဗကိုက်"
    assert normalize("10 ft/s").voice == "ဆယ် ပေ တစ်စက္ကန့်နှုန်း"
    assert normalize("9.8 m/s2").voice == \
        "ကိုးဒသမရှစ် မီတာ စက္ကန့်နှစ်ထပ်နှုန်း"
    assert normalize("13,000 cubic metres per second").voice == \
        "တစ်သောင်းသုံးထောင် ကုဗမီတာ တစ်စက္ကန့်နှုန်း"
    assert normalize("404,200 square kilometres").voice == \
        "လေးသိန်းလေးထောင့်နှစ်ရာ စတုရန်းကီလိုမီတာ"
    # Dam/power units.
    assert normalize("3600 MW ဆည်").voice == \
        "သုံးထောင့်ခြောက်ရာ မဂ္ဂါဝပ် ဆည်"
    assert normalize("50 kW").voice == "ငါးဆယ် ကီလိုဝပ်"
    assert normalize("2 GW").voice == "နှစ် ဂစ်ဂါဝပ်"
    # Geography labels/names, voice only; Delta the airline is safe.
    n = normalize("Secondary source မေခမြစ်")
    assert n.screen == "Secondary source မေခမြစ်"
    assert n.voice == "ဒုတိယရင်းမြစ် မေခမြစ်"
    assert normalize("အင်္ဂလိပ်: Ayeyarwady သို့မဟုတ် Irrawaddy").voice == \
        "အင်္ဂလိပ်၊ ဧရာဝတီ သို့မဟုတ် အီရာဝဒီ"
    assert normalize("delta ဒေသ").voice == "မြစ်ဝကျွန်းပေါ် ဒေသ"
    assert normalize("Delta လေကြောင်း").voice == "Delta လေကြောင်း"
    assert normalize("upstream မှာ နေတယ်").voice == \
        "မြစ်အထက်ပိုင်း မှာ နေတယ်"
    # River spelling variants, voice only (screen keeps the writing).
    for written, spoken in [("မေခနှင့် မေလိခ", "မေခနှင့် မလိခ"),
                            ("တာပိန်မြစ် စီးဝင်တယ်", "တပိန်မြစ် စီးဝင်တယ်"),
                            ("ပျှမ်းမျှ ကိုက်", "ပျမ်းမျှ ကိုက်"),
                            ("အက်ဒမန်ပင်လယ်", "အန်ဒမန်ပင်လယ်"),
                            ("ပခုကူ မြို့", "ပခုက္ကူ မြို့"),
                            ("ဟင်သတ မြို့", "ဟင်္သာတ မြို့"),
                            ("ဧရာဝဒီ မြစ်", "ဧရာဝတီ မြစ်")]:
        n = normalize(written)
        assert n.screen == written and n.voice == spoken, written
    # Guards.
    assert normalize("ပထမဆုံး").voice == "ပထမဆုံး"
    assert normalize("Gate 12A").voice == "Gate ဆယ့်နှစ် A"
    assert normalize("World Cup ကြည့်တယ်").voice == "World Cup ကြည့်တယ်"


def test_round17_kyaiktiyo_travel_labels_variants():
    # Pilgrimage/travel labels spoken in Burmese, voice only.
    assert normalize("Sect ထေရဝါဒဗုဒ္ဓဘာသာ").voice == \
        "ဂိုဏ်း ထေရဝါဒဗုဒ္ဓဘာသာ"
    assert normalize("နိုင်ငံ Myanmar").voice == "နိုင်ငံ မြန်မာ"
    assert normalize("Kyaiktiyo Pagoda").voice == "ကျိုက်ထီးရိုး စေတီတော်"
    assert normalize("Golden Rock").voice == "ရွှေကျောက်တုံး"
    assert normalize("cable car စီးသည်").voice == "ကေဘယ်ကား စီးသည်"
    assert normalize("sunrise ကြည့်သည်").voice == "နေထွက် ကြည့်သည်"
    assert normalize("sunset အလှ").voice == "နေဝင် အလှ"
    assert normalize("view point မှ").voice == "ရှုမျှော်ခင်းနေရာ မှ"
    assert normalize("one way ၆,၀၀၀ ကျပ်").voice == \
        "အသွား ခြောက်ထောင် ကျပ်"
    assert normalize("round trip ၁၂,၀၀၀ ကျပ်").voice == \
        "အသွားအပြန် တစ်သောင်းနှစ်ထောင် ကျပ်"
    assert normalize("per person ၅,၀၀၀ ကျပ်").voice == \
        "တစ်ယောက်လျှင် ငါးထောင် ကျပ်"
    assert normalize("foreigner ဝင်ကြေး local အခမဲ့").voice == \
        "နိုင်ငံခြားသား ဝင်ကြေး ဒေသခံ အခမဲ့"
    assert normalize("entrance fee 10,000 ကျပ်").voice == \
        "ဝင်ကြေး တစ်သောင်း ကျပ်"
    assert normalize("ဟိုတယ် check-in နေ့လယ် ၂ နာရီ").voice == \
        "ဟိုတယ် ချက်အင် နေ့လယ် နှစ် နာရီ"
    assert normalize("live လွှင့်သည်").voice == "လိုက်ဖ် လွှင့်သည်"
    # Article/chat spelling variants, voice only.
    for written, spoken in [("မျူနယ်စီပယ် ကျိုက်ထိုမြို့",
                             "မြူနီစီပယ် ကျိုက်ထိုမြို့"),
                            ("အာနရောဂါစွဲကပ်လာသည်",
                             "အနာရောဂါစွဲကပ်လာသည်"),
                            ("အဓိဌာန်ပြု၍ ဆုတောင်းသည်",
                             "အဓိဋ္ဌာန်ပြု၍ ဆုတောင်းသည်"),
                            ("ဖူးမျှော်ရပုံ", "ဖူးမြော်ရပုံ"),
                            ("ကင်ပွန်းစခန်း", "ကင်မွန်းစခန်း"),
                            ("ကျိုက်ထီးယိုး ဘုရား", "ကျိုက်ထီးရိုး ဘုရား")]:
        n = normalize(written)
        assert n.screen == written and n.voice == spoken, written
    # Guards: bare "live" the verb and the native-ear rules stay.
    assert normalize("live in Yangon").voice == "live in Yangon"
    assert normalize("ပထမဆုံး").voice == "ပထမဆုံး"
    assert normalize("ဆံတော်").voice == "ဆံတော်"
    assert normalize("Gate 12A").voice == "Gate ဆယ့်နှစ် A"



def test_round18_thanaka_cosmetics_labels_variants():
    # Heritage phrases / scientific names spoken in Burmese, voice only.
    n = normalize("Practice of Thanakha culture in Myanmar")
    assert n.screen == "Practice of Thanakha culture in Myanmar"
    assert n.voice == "မြန်မာ့သနပ်ခါး ယဉ်ကျေးမှုဓလေ့"
    assert normalize("အင်္ဂလိပ်: Thanaka").voice == "အင်္ဂလိပ်၊ သနပ်ခါး"
    assert normalize("Hesperethusa crenulata").voice == \
        "ဟက်စ်ပီရူသူဆာ ခရီနူလာတာ"
    assert normalize("Rutaceae မျိုးရင်း").voice == "ရူတေးစီအီး မျိုးရင်း"
    assert normalize("Synonym: Naringi crenulata").voice == \
        "အခြားအမည်၊ နာရင်ဂီ ခရီနူလာတာ"
    assert normalize("UV absorption").voice == \
        "ခရမ်းလွန်ရောင်ခြည် စုပ်ယူမှု"
    assert normalize("coumarin နှင့် marmesin").voice == \
        "ကူမာရင် နှင့် မာမီဆင်"
    # Cosmetics pack labels / skincare loanwords.
    assert normalize("SPF 50 PA+++").voice == \
        "အက်စ်ပီအက်ဖ် ငါးဆယ် ပီအေ အပေါင်း အပေါင်း အပေါင်း"
    assert normalize("sunscreen လိမ်းပါ").voice == \
        "နေရောင်ကာခရင်မ် လိမ်းပါ"
    assert normalize("oily skin အတွက် serum").voice == \
        "အဆီပြန်အသားအရေ အတွက် စီရမ်"
    assert normalize("expiry date 2027-01-01").voice == \
        "သက်တမ်းကုန်ရက် နှစ်ထောင့်နှစ်ဆယ့်ခုနစ် ခုနှစ် ဇန်နဝါရီ တစ် ရက်"
    assert normalize("batch no 12345").voice == \
        "အသုတ်နံပါတ် တစ် နှစ် သုံး လေး ငါး"
    assert normalize("net wt. 100 g").voice == \
        "အသားတင်အလေးချိန် တစ်ရာ ဂရမ်"
    assert normalize("for external use only").voice == \
        "အပြင်ပိုင်းအသုံးပြုရန်သာ"
    assert normalize("made in Myanmar").voice == \
        "မြန်မာနိုင်ငံတွင် ထုတ်လုပ်သည်"
    assert normalize("use within 12 months").voice == \
        "ဆယ့်နှစ် လအတွင်း သုံးပါ"
    # Chat spelling variants, voice only.
    for written, spoken in [("သနခါး လိမ်းသည်", "သနပ်ခါး လိမ်းသည်"),
                            ("သနတ်ခါး တုံး", "သနပ်ခါး တုံး"),
                            ("ကျောက်ပျင် ပေါ်မှာ", "ကျောက်ပျဉ် ပေါ်မှာ"),
                            ("နံသာ သွေးသည်", "နံ့သာ သွေးသည်"),
                            ("ရှင်မဒေါင် သနပ်ခါး",
                             "ရှင်မတောင် သနပ်ခါး")]:
        n = normalize(written)
        assert n.screen == written and n.voice == spoken, written
    # Guards: native-ear rules and the million reading stay.
    assert normalize("ပထမဆုံး").voice == "ပထမဆုံး"
    assert normalize("ဆံတော်").voice == "ဆံတော်"
    assert normalize("Gate 12A").voice == "Gate ဆယ့်နှစ် A"
    assert normalize("12M").voice == "ဆယ့်နှစ် သန်း"


def test_round19_laphet_tea_nutrition_variants():
    n = normalize("Laphet Thoke")
    assert n.screen == "Laphet Thoke" and n.voice == "လက်ဖက်သုပ်"
    assert normalize("အင်္ဂလိပ်: Laphet").voice == "အင်္ဂလိပ်၊ လက်ဖက်"
    assert normalize("fermented tea leaves").voice == \
        "အချဉ်ဖောက်ထားသော လက်ဖက်ရွက်"
    assert normalize("Camellia sinensis").voice == \
        "ကမ်မီးလီးယား စီနင်ဆစ်"
    assert normalize("Antioxidants နှင့် Polyphenols").voice == \
        "ဓာတ်တိုးဆန့်ကျင်ပစ္စည်းများ နှင့် ပိုလီဖီနောများ"
    assert normalize("Caffeine 50 mg").voice == "ကာဖိန်း ငါးဆယ် မီလီဂရမ်"
    assert normalize("green tea").voice == "လက်ဖက်စိမ်း"
    assert normalize("tea shop menu").voice == "လက်ဖက်ရည်ဆိုင် မီနူး"
    assert normalize("extra spicy, no chilli").voice == \
        "အစပ်ပို၊ ငရုတ်သီးမပါ"
    assert normalize("50% less sugar").voice == \
        "ငါးဆယ် ရာခိုင်နှုန်း သကြားလျှော့"
    assert normalize("protein 10 g").voice == "ပရိုတင်း ဆယ် ဂရမ်"
    assert normalize("fat 12g").voice == "အဆီဓာတ် ဆယ့်နှစ် ဂရမ်"
    assert normalize("vitamin B1").voice == "ဗီတာမင် ဘီ တစ်"
    assert normalize("EGCG").voice == "အီးဂျီစီဂျီ"
    for written, spoken in [("လဖက်သုပ်", "လက်ဖက်သုပ်"),
                            ("လက်ဖက်သုတ်", "လက်ဖက်သုပ်"),
                            ("ရှုးရှဲ သုပ်", "ရှူးရှဲ သုပ်"),
                            ("စရင်အငြင်းပွားမှု", "စာရင်းအငြင်းပွားမှု"),
                            ("အပါးလွှာဆုံး", "အပါးလွှားဆုံး"),
                            ("အညာစတိုင်လ်", "အညာစတိုင်")]:
        n = normalize(written)
        assert n.screen == written and n.voice == spoken, written
    # Guards: bare ambiguous words and native-ear rules stay.
    assert normalize("tea").voice == "tea"
    assert normalize("fat cat").voice == "fat cat"
    assert normalize("ပထမဆုံး").voice == "ပထမဆုံး"
    assert normalize("ဆံတော်").voice == "ဆံတော်"
    assert normalize("Gate 12A").voice == "Gate ဆယ့်နှစ် A"
    assert normalize("12M").voice == "ဆယ့်နှစ် သန်း"


def test_round20_mogok_gem_labels_variants():
    n = normalize("Mogok ruby")
    assert n.screen == "Mogok ruby" and n.voice == "မိုးကုတ်ပတ္တမြား"
    assert normalize("pigeon's blood").voice == "ခိုသွေးရောင်"
    assert normalize("Burmese ruby").voice == "မြန်မာ့ပတ္တမြား"
    assert normalize("sapphire, spinel, peridot").voice == \
        "နီလာ၊ စပင်နယ်၊ ပြောင်ခေါင်းစိမ်း"
    assert normalize("gemstone").voice == "ကျောက်မျက်ရတနာ"
    assert normalize("gem market").voice == "ရတနာဈေး"
    assert normalize("heat treatment").voice == "အပူပေးပြုပြင်ခြင်း"
    assert normalize("unheated, no heat").voice == \
        "အပူမပေးထား၊ အပူမပေးထား"
    assert normalize("5.02 carat").voice == "ငါးဒသမသုညနှစ် ကရက်"
    assert normalize("2 ct").voice == "နှစ် ကရက်"
    assert normalize("$10,000 per carat").voice == \
        "ဒေါ်လာ တစ်သောင်း တစ်ကရက်လျှင်"
    assert normalize("Mandalay Region").voice == \
        "မန္တလေးတိုင်းဒေသကြီး"
    assert normalize("Pyin Oo Lwin District").voice == \
        "ပြင်ဦးလွင် ခရိုင်"
    assert normalize("Thabeikkyin, Momeik").voice == \
        "သပိတ်ကျင်း၊ မိုးမိတ်"
    assert normalize("Demographics").voice == "လူဦးရေဆိုင်ရာ"
    assert normalize("UTC+6.30").voice == \
        "ယူတီစီ အပေါင်း ခြောက်နာရီခွဲ"
    assert normalize("ruby ring").voice == "ပတ္တမြားလက်စွပ်"
    assert normalize("necklace, earrings").voice == "ဆွဲကြိုး၊ နားကပ်"
    assert normalize("GIA certificate").voice == "ဂျီအိုင်အေ လက်မှတ်"
    assert normalize("origin: Burma (Myanmar)").voice == \
        "မူရင်းဒေသ၊ မြန်မာ"
    for written, spoken in [("ပတ်တမြား", "ပတ္တမြား"),
                            ("ပတမြား ကျောက်", "ပတ္တမြား ကျောက်"),
                            ("မိုးခုတ် မြို့", "မိုးကုတ် မြို့"),
                            ("မျက်စေ့ လည်သည်", "မျက်စိ လည်သည်"),
                            ("ရှေးဟောင်း တပေါင်", "ရှေးဟောင်း တဘောင်")]:
        n = normalize(written)
        assert n.screen == written and n.voice == spoken, written
    # Guards: bare ambiguous words and native-ear rules stay.
    assert normalize("ring").voice == "ring"
    assert normalize("cut").voice == "cut"
    assert normalize("ပထမဆုံး").voice == "ပထမဆုံး"
    assert normalize("ဆံတော်").voice == "ဆံတော်"
    assert normalize("Gate 12A").voice == "Gate ဆယ့်နှစ် A"
    assert normalize("12M").voice == "ဆယ့်နှစ် သန်း"


def test_inle_labels_and_variants():
    # Round 21 (အင်းလေးကန် culture/festival/geology sections):
    # place/people/food/geology labels spoken in Burmese, voice only.
    n = normalize("Inle Lake")
    assert n.screen == "Inle Lake" and n.voice == "အင်းလေးကန်"
    assert normalize("Inlay Lake Ramsar Site").voice == \
        "အင်းလေးကန် ရမ်ဆာနယ်မြေ"
    assert normalize("Shan State").voice == "ရှမ်းပြည်နယ်"
    assert normalize("Nyaungshwe Township").voice == "ညောင်ရွှေ မြို့နယ်"
    assert normalize("Taunggyi, Heho airport").voice == \
        "တောင်ကြီး၊ ဟဲဟိုးလေဆိပ်"
    assert normalize("Phaung Daw U Pagoda festival").voice == \
        "ဖောင်တော်ဦး စေတီတော် ပွဲတော်"
    assert normalize("leg-rowing").voice == "ခြေထောက်လှော်ခြင်း"
    assert normalize("floating gardens, floating islands").voice == \
        "ရေပေါ်စိုက်ခင်း၊ ကျွန်းမျောများ"
    assert normalize("stilt houses, long-tail boat").voice == \
        "ရေပေါ်အိမ်များ၊ စက်လှေ"
    assert normalize("Intha, Pa-O, Danu, Taungyo").voice == \
        "အင်းသား၊ ပအိုဝ်း၊ ဓနု၊ တောင်ရိုး"
    assert normalize("htamin gyin, hnapyan gyaw, nga hpein").voice == \
        "ထမင်းချဉ်၊ နှစ်ပြန်ကြော်၊ ငါးဖိန်း"
    assert normalize("Man and the Biosphere Reserve").voice == \
        "လူသားနှင့် ဇီဝအဝန်းအဝိုင်း နယ်မြေ"
    assert normalize("polymictic, graben, karst, limestone").voice == \
        "ပိုလီမစ်တစ်၊ ဂရာဘန်၊ ကာ့စ်၊ ထုံးကျောက်"
    assert normalize("hot spring, jetty, boat tour").voice == \
        "ရေပူစမ်း၊ လှေဆိပ်၊ လှေခရီး"
    for written, spoken in [("အင်းလဲ့ကန်", "အင်းလေးကန်"),
                            ("ညောင်ရွေ့ မြို့", "ညောင်ရွှေ မြို့"),
                            ("ကျေးပေါခုန်ရွာ", "ကျေးပေါခုံရွာ")]:
        n = normalize(written)
        assert n.screen == written and n.voice == spoken, written
    # Guards: generic bare words and native-ear rules stay.
    assert normalize("lake").voice == "lake"
    assert normalize("ပထမဆုံး").voice == "ပထမဆုံး"
    assert normalize("ဆံတော်").voice == "ဆံတော်"


def test_lethwei_labels_and_variants():
    # Round 22 (Wikipedia "Lethwei"): labels spoken in Burmese,
    # voice only; "Mon State" is မွန်ပြည်နယ်, never Monday.
    for written, spoken in [
            ("Lethwei", "လက်ဝှေ့"),
            ("Burmese boxing", "မြန်မာ့ရိုးရာ လက်ဝှေ့"),
            ("Art of Nine Limbs", "အင်္ဂါကိုးပါး အနုပညာ"),
            ("bareknuckle", "လက်သီးဗလာ"),
            ("headbutt", "ခေါင်းတိုက်ချက်"),
            ("knockout", "အလဲထိုး"),
            ("lekkha moun", "လက်ခမောင်း"),
            ("Lethwei yay", "လက်ဝှေ့ရေး"),
            ("han yay", "ဟန်ရေး"),
            ("Htoe Kwin", "ထိုးကွင်း"),
            ("Kayin State", "ကရင်ပြည်နယ်"),
            ("Mon State", "မွန်ပြည်နယ်"),
            ("Kyar Ba Nyein", "ကျားဘငြိမ်း"),
            ("Tun Tun Min", "ထွန်းထွန်းမင်း"),
            ("Muay Thai", "မွေထိုင်း"),
            ("လက်ဝှေပွဲ", "လက်ဝှေ့ပွဲ"),
            ("အလှဲထိုး", "အလဲထိုး")]:
        n = normalize(written)
        assert n.screen == written and n.voice == spoken, written
    # Guards: bare Mon is still Monday; correct လက်ဝှေ့ is not
    # double-toned by the variant table.
    assert normalize("Mon").voice == "တနင်္လာနေ့"
    assert normalize("လက်ဝှေ့ပွဲ").voice == "လက်ဝှေ့ပွဲ"
    assert normalize("ပထမဆုံး").voice == "ပထမဆုံး"


def test_chinlone_labels_and_variants():
    # Round 23 (Wikipedia "Chinlone"): labels spoken in Burmese,
    # voice only; "1,500 years" keeps its count as continuous words.
    for written, spoken in [
            ("Chinlone", "ခြင်းလုံး"),
            ("caneball", "ခြင်းလုံး"),
            ("tapandaing", "တစ်ပင်တိုင်"),
            ("wein kat", "ဝိုင်းခတ်"),
            ("sepak takraw", "ပိုက်ကျော်ခြင်း"),
            ("SEA Games", "ဆီးဂိမ်း"),
            ("Burma Athletic Association",
             "မြန်မာအားကစား အဖွဲ့ချုပ်"),
            ("traditional national sport",
             "ရိုးရာ အမျိုးသား အားကစား"),
            ("hand-woven rattan", "လက်ရက် ကြိမ်"),
            ("non-competitive", "ယှဉ်ပြိုင်မှုမရှိ"),
            ("1,500 years", "တစ်ထောင့်ငါးရာ နှစ်"),
            ("ချင်းလုံး", "ခြင်းလုံး"),
            ("ဝိုင်ခတ်", "ဝိုင်းခတ်"),
            ("တပင်တိုင်", "တစ်ပင်တိုင်")]:
        n = normalize(written)
        assert n.screen == written and n.voice == spoken, written
    # Guards: generic bare words stay Latin; correct spellings and
    # native-ear rules are untouched.
    assert normalize("ball").voice == "ball"
    assert normalize("ခြင်းလုံး").voice == "ခြင်းလုံး"
    assert normalize("တစ်ပင်တိုင်").voice == "တစ်ပင်တိုင်"
    assert normalize("ပထမဆုံး").voice == "ပထမဆုံး"
    # Round 23 perf fix: patterns are compiled once and cached, so
    # repeated lines never recompile (re cache holds only 512).
    import sys
    import myanvoice  # noqa: F401  (loads the submodule)
    _n = sys.modules["myanvoice.normalize"]
    _before = len(_n._PATTERN_CACHE)
    normalize("ခြင်းလုံး Chinlone ၂၀၁၃ ခုနှစ်")
    normalize("ခြင်းလုံး Chinlone ၂၀၁၃ ခုနှစ်")
    assert len(_n._PATTERN_CACHE) == _before


def test_music_labels_and_variants():
    # Round 24 (Wikipedia "Music of Myanmar"): labels spoken in
    # Burmese, voice only; time signatures are စည်း patterns,
    # never fractions.
    for written, spoken in [
            ("hsaing waing", "ဆိုင်းဝိုင်း"),
            ("pat waing", "ပတ်ဝိုင်း"),
            ("kyi waing", "ကြေးဝိုင်း"),
            ("maung hsaing", "မောင်းဆိုင်း"),
            ("chauk lone bat", "ခြောက်လုံးပတ်"),
            ("saung gauk", "စောင်းကောက်"),
            ("pattala", "ပတ္တလား"),
            ("Mahagita", "မဟာဂီတ"),
            ("pyissin turiya", "ပဉ္စင်တူရိယာ"),
            ("nat pwe", "နတ်ပွဲ"),
            ("yodaya", "ယိုးဒယား"),
            ("Ayutthaya", "အယုဒ္ဓယ"),
            ("sidawgyi", "စည်တော်ကြီး"),
            ("hne", "နှဲ"),
            ("migyaung", "မိကျောင်း"),
            ("palwe", "ပလွေ"),
            ("tayaw", "တယော"),
            ("thachin gyi", "သချင်းကြီး"),
            ("nat chin", "နတ်ချင်း"),
            ("myin gin", "မြင်းခင်း"),
            ("stereo", "စတီရီယို"),
            ("4/4 time signature", "နာရီစည်း"),
            ("2/4 time signature", "ဝါးလက်စည်း"),
            ("8/16 time signature", "ဝါးလက်အမြန်"),
            ("twenty-one", "နှစ်ဆယ့်တစ်"),
            ("ဆိုင်ဝိုင်း", "ဆိုင်းဝိုင်း"),
            ("စောင့်ကောက်", "စောင်းကောက်"),
            ("ပတ်တလား", "ပတ္တလား")]:
        n = normalize(written)
        assert n.screen == written and n.voice == spoken, written
    # Guards: generic bare words stay Latin; correct spellings and
    # native-ear rules are untouched.
    assert normalize("music").voice == "music"
    assert normalize("band").voice == "band"
    assert normalize("ဆိုင်းဝိုင်း").voice == "ဆိုင်းဝိုင်း"
    assert normalize("စောင်းကောက်").voice == "စောင်းကောက်"
    assert normalize("ပတ္တလား").voice == "ပတ္တလား"
    assert normalize("ပထမဆုံး").voice == "ပထမဆုံး"


def test_longyi_labels_and_variants():
    # Round 25 (Wikipedia "Longyi"): garment labels and chat
    # spellings speak Burmese; screen text never changes.
    for written, spoken in [
            ("paso", "ပုဆိုး"),
            ("pahso", "ပုဆိုး"),
            ("putso", "ပုဆိုး"),
            ("htamein", "ထဘီ"),
            ("htamain", "ထဘီ"),
            ("acheik", "အချိတ်"),
            ("taungshay paso", "တောင်ရှည်ပုဆိုး"),
            ("Bangauk paso", "ဘန်ကောက်ပုဆိုး"),
            ("Kala paso", "ကုလားပုဆိုး"),
            ("Kaka zin", "ကာကာဇင်"),
            ("a htet sint", "အထက်ဆင့်"),
            ("paso hkadaung kyaik", "ပုဆိုးခါးတောင်းကျိုက်"),
            ("Mon longyi", "မွန်လုံချည်"),
            ("Rakhine longyi", "ရခိုင်လုံချည်"),
            ("Kachin longyi", "ကချင်လုံချည်"),
            ("Yaw longyi", "ယောလုံချည်"),
            ("Dawei longyi", "ထားဝယ်လုံချည်"),
            ("Zin Me longyi", "ဇင်းမယ်လုံချည်"),
            ("yei le", "ရေလဲ"),
            ("zat pwe", "ဇာတ်ပွဲ"),
            ("batik", "ပါတိတ်"),
            ("sarong", "ဆာရောင်"),
            ("dhoti", "ဒိုတီ"),
            ("လုံခြည်", "လုံချည်"),
            ("ထမီ", "ထဘီ"),
            ("ပဆိုး", "ပုဆိုး"),
            ("အချိပ်", "အချိတ်"),
            ("ခါးတောင်းကြိုက်", "ခါးတောင်းကျိုက်"),
            ("ပတိတ်", "ပါတိတ်")]:
        n = normalize(written)
        assert n.screen == written and n.voice == spoken, written
    # Guards: bare "Mon" is still Monday, generic fabric words
    # stay Latin, correct spellings untouched, ထမင်း never eaten
    # by the ထမီ variant.
    assert normalize("Mon").voice == "တနင်္လာနေ့"
    assert normalize("silk").voice == "silk"
    assert normalize("cotton").voice == "cotton"
    assert normalize("လုံချည်").voice == "လုံချည်"
    assert normalize("ထဘီ").voice == "ထဘီ"
    assert "ထမင်း" in normalize("ထမင်း စားတယ်။").voice
    assert normalize("ပထမဆုံး").voice == "ပထမဆုံး"


def test_mohinga_labels_and_variants():
    # Round 26 (Wikipedia "Mohinga"): regional labels, ingredients
    # and chat spellings convert in voice only. "Mon mohinga" is
    # the Mon dish, never Monday; capitalised "In mohinga" is
    # အင်း, the preposition in "in mohinga" is untouched.
    for written, spoken in [
            ("mohinga", "မုန့်ဟင်းခါး"),
            ("mont hin gar", "မုန့်ဟင်းခါး"),
            ("mont di", "မုန့်တီ"),
            ("mont hin", "မုန့်ဟင်း"),
            ("mohinga zun", "မုန့်ဟင်းခါးဇွန်း"),
            ("tawchet mohinga", "တောချက်မုန့်ဟင်းခါး"),
            ("Rakhine mohinga", "ရခိုင်မုန့်ဟင်းခါး"),
            ("Bogale mohinga", "ဘိုကလေးမုန့်ဟင်းခါး"),
            ("Myaungmya mohinga", "မြောင်းမြမုန့်ဟင်းခါး"),
            ("Yangon mohinga", "ရန်ကုန်မုန့်ဟင်းခါး"),
            ("Hinthada mohinga", "ဟင်္သာတမုန့်ဟင်းခါး"),
            ("Taungoo mohinga", "တောင်ငူမုန့်ဟင်းခါး"),
            ("Dawei mohinga", "ထားဝယ်မုန့်ဟင်းခါး"),
            ("Kayin mohinga", "ကရင်မုန့်ဟင်းခါး"),
            ("Mawlamyine mohinga", "မော်လမြိုင်မုန့်ဟင်းခါး"),
            ("Mon mohinga", "မွန်မုန့်ဟင်းခါး"),
            ("Thaton mohinga", "သထုံမုန့်ဟင်းခါး"),
            ("Anya mohinga", "အညာမုန့်ဟင်းခါး"),
            ("In mohinga", "အင်းမုန့်ဟင်းခါး"),
            ("Irrawaddy delta", "ဧရာဝတီ မြစ်ဝကျွန်းပေါ်"),
            ("Lower Myanmar", "မြန်မာနိုင်ငံ အောက်ပိုင်း"),
            ("Upper Myanmar", "မြန်မာနိုင်ငံ အထက်ပိုင်း"),
            ("national dish", "အမျိုးသား အစားအစာ"),
            ("rice vermicelli", "မုန့်ဖတ်"),
            ("chickpea flour", "ကုလားပဲမှုန့်"),
            ("banana stem", "ငှက်ပျောအူ"),
            ("fish paste", "ငါးပိ"),
            ("fish sauce", "ငံပြာရည်"),
            ("ngapi", "ငါးပိ"),
            ("lemongrass", "စပါးလင်"),
            ("catfish", "ငါးခူ"),
            ("hilsa", "ငါးသလောက်"),
            ("youtiao", "အီကြာကွေး"),
            ("jaggery", "ထန်းလျက်"),
            ("U Ponnya", "ဦးပုည"),
            ("Bagyidaw", "ဘကြီးတော်"),
            ("Konbaung", "ကုန်းဘောင်"),
            ("မုန်ဟင်းခါး", "မုန့်ဟင်းခါး"),
            ("မုန့်ဟင်းခါဆိုင်", "မုန့်ဟင်းခါးဆိုင်"),
            ("ငပိ", "ငါးပိ"),
            ("စပလင်", "စပါးလင်"),
            ("အီကျာကွေး", "အီကြာကွေး")]:
        n = normalize(written)
        assert n.screen == written and n.voice == spoken, written
    # Guards: bare "Mon" is still Monday, lowercase "in" is the
    # preposition, generic food words stay Latin, the standard
    # spelling never gains a second visarga, ပထမဆုံး intact.
    assert normalize("Mon").voice == "တနင်္လာနေ့"
    assert normalize("in mohinga").voice == "in မုန့်ဟင်းခါး"
    assert normalize("soup").voice == "soup"
    assert normalize("မုန့်ဟင်းခါး").voice == "မုန့်ဟင်းခါး"
    assert normalize("ငါးပိ").voice == "ငါးပိ"
    assert normalize("ပထမဆုံး").voice == "ပထမဆုံး"


def test_burmese_tofu_labels_and_variants():
    # Round 27 (Wikipedia "Burmese tofu"): labels spoken in
    # Burmese, voice only; screen keeps the written form.
    for written, spoken in [
            ("Burmese tofu", "တို့ဖူး"),
            ("Shan tofu", "ရှမ်းတို့ဖူး"),
            ("Burmese tofu salad", "တို့ဖူးသုပ်"),
            ("tofu fritters", "တို့ဖူးကြော်"),
            ("tofu crackers", "တို့ဖူးခြောက်"),
            ("Chinese tofu", "ပဲပြား"),
            ("stinky tofu", "ဆီတို့ဖူး"),
            ("rice tofu", "ဆန်တဖိုး"),
            ("warm tofu", "တို့ဖူးနွေး"),
            ("soft tofu", "တို့ဖူးပျော့"),
            ("to hpu gyaw thouk", "တို့ဖူးကြော်သုပ်"),
            ("to hpu gyauk kyaw", "တို့ဖူးခြောက်ကြော်"),
            ("to hpu gyauk", "တို့ဖူးခြောက်"),
            ("to hpu gyaw", "တို့ဖူးကြော်"),
            ("to hpu thouk", "တို့ဖူးသုပ်"),
            ("to hpu nway", "တို့ဖူးနွေး"),
            ("to hpu byaw", "တို့ဖူးပျော့"),
            ("to hpu gyet", "တို့ဖူးချက်"),
            ("si to hpu", "ဆီတို့ဖူး"),
            ("hsan ta hpo", "ဆန်တဖိုး"),
            ("pe bya", "ပဲပြား"),
            ("pe hmont", "ပဲမှုန့်"),
            ("hsan hmont", "ဆန်မှုန့်"),
            ("kala be", "ကုလားပဲ"),
            ("zadaw be", "စားတော်ပဲ"),
            ("besan flour", "ကုလားပဲမှုန့်"),
            ("yellow split peas", "စားတော်ပဲ"),
            ("soy milk", "ပဲနို့"),
            ("beancurd", "ပဲပြား"),
            ("glutinous rice", "ကောက်ညှင်း"),
            ("kauk hnyin baung", "ကောက်ညှင်းပေါင်း"),
            ("nan gyi thouk", "နန်းကြီးသုပ်"),
            ("Shan khauk swe", "ရှမ်းခေါက်ဆွဲ"),
            ("Shan noodles", "ရှမ်းခေါက်ဆွဲ"),
            ("pickled mustard greens", "မုန်ညင်းချဉ်"),
            ("monnyingyin", "မုန်ညင်းချဉ်"),
            ("peanut oil", "မြေပဲဆီ"),
            ("soy sauce", "ပဲငံပြာရည်"),
            ("Yunnan", "ယူနန်"),
            ("to hpu", "တို့ဖူး"),
            ("tohu", "တို့ဖူး"),
            ("တိုဖူး", "တို့ဖူး"),
            ("တိုဖူးခြောက်း", "တို့ဖူးခြောက်"),
            ("တိုဖူးသုတ်", "တို့ဖူးသုပ်"),
            ("တိုဖူးကျော်", "တို့ဖူးကြော်"),
            ("နှစ်ပြန်ကျော်", "နှစ်ပြန်ကြော်")]:
        n = normalize(written)
        assert n.screen == written and n.voice == spoken, written
    # Guards: bare tofu/rice/salad stay Latin (ambiguous or too
    # generic alone), standard တို့ဖူး unchanged, ပထမဆုံး intact.
    assert normalize("tofu").voice == "tofu"
    assert normalize("rice").voice == "rice"
    assert normalize("salad").voice == "salad"
    assert normalize("တို့ဖူး").voice == "တို့ဖူး"
    assert normalize("ပထမဆုံး").voice == "ပထမဆုံး"


def test_lahpet_forms_labels_and_variants():
    # Round 28 (Wikipedia "Lahpet"): forms, grades, preparation
    # styles and brands spoken in Burmese, voice only; screen
    # keeps the written form. "Mon lahpet" must never read as
    # Monday; "pickled tea salad" was half-converted before.
    for written, spoken in [
            ("Mon lahpet", "မွန်လက်ဖက်"),
            ("pickled tea salad", "လက်ဖက်သုပ်"),
            ("Burmese tea leaf salad", "လက်ဖက်သုပ်"),
            ("lahpet thohk", "လက်ဖက်သုပ်"),
            ("laphet thoke", "လက်ဖက်သုပ်"),
            ("Mandalay lahpet", "မန္တလေးလက်ဖက်"),
            ("Yangon lahpet", "ရန်ကုန်လက်ဖက်"),
            ("A-hlu lahpet", "အလှူလက်ဖက်"),
            ("taw laphet", "တောလက်ဖက်"),
            ("Nibbinda laphet", "နိဗ္ဗိန္ဒလက်ဖက်"),
            ("zayan lahpet", "ဇယန်းလက်ဖက်"),
            ("lahpet chauk", "လက်ဖက်ခြောက်"),
            ("a-gyan gyauk", "အကြမ်းခြောက်"),
            ("acho gyauk", "အချိုခြောက်"),
            ("yei-nway gyan", "ရေနွေးကြမ်း"),
            ("lahpet-yei gyan", "လက်ဖက်ရည်ကြမ်း"),
            ("lahpetyei gyo", "လက်ဖက်ရည်ချို"),
            ("sweet Burmese milk tea", "လက်ဖက်ရည်ချို"),
            ("lahpet so", "လက်ဖက်စို"),
            ("lahpet ohk", "လက်ဖက်အုပ်"),
            ("golden bracelet", "ရွှေလက်ကောက်"),
            ("shwephi", "ရွှေဖီ"), ("zayan", "ဇယန်း"),
            ("Laphet Myittaza", "လက်ဖက်မေတ္တာစာ"),
            ("hsun kyway", "ဆွမ်းကျွေး"),
            ("shinbyu", "ရှင်ပြုပွဲ"),
            ("gyin thoke", "ဂျင်းသုပ်"),
            ("ginger salad", "ဂျင်းသုပ်"),
            ("Hna-pyan gyaw", "နှစ်ပြန်ကြော်"),
            ("Ayee Taung", "အရီးတောင်"),
            ("Pinpyo Ywetnu", "ပင်ပျိုရွက်နု"),
            ("Kyetcheini", "ကြက်ခြေနီ"),
            ("Namhsan", "နမ့်ဆန်"), ("Tawngpeng", "တောင်ပိုင်"),
            ("Palaung", "ပလောင်"), ("Ta'ang", "တအာင်း"),
            ("Alaungsithu", "အလောင်းစည်သူ"),
            ("Pagan dynasty", "ပုဂံခေတ်"),
            ("miang kham", "မြင်ခမ်း"),
            ("sesame oil", "နှမ်းဆီ"),
            ("toasted sesame", "နှမ်းလှော်"),
            ("fried garlic", "ကြက်သွန်ဖြူကြော်"),
            ("dried shrimp", "ပုစွန်ခြောက်"),
            ("shredded cabbage", "ဂေါ်ဖီထုပ်မျှင်"),
            ("green chillies", "ငရုတ်သီးစိမ်း"),
            ("lime juice", "သံပရာရည်"),
            ("star fruit", "စောင်းလျားသီး"),
            ("palm wine", "ထန်းရည်"),
            ("tea shops", "လက်ဖက်ရည်ဆိုင်များ"),
            ("lacquerware", "ယွန်းထည်"),
            ("laphek", "လက်ဖက်"), ("leppek", "လက်ဖက်"),
            ("lek-pek", "လက်ဖက်"), ("l'phak", "လက်ဖက်"),
            ("ရေနွေးကျမ်း", "ရေနွေးကြမ်း"),
            ("လက်ဖက်ရည်ကျမ်း", "လက်ဖက်ရည်ကြမ်း"),
            ("လဖက်ရည်", "လက်ဖက်ရည်"),
            ("လက်ဖတ်သုပ်", "လက်ဖက်သုပ်"),
            ("အလှူလဖက်", "အလှူလက်ဖက်")]:
        n = normalize(written)
        assert n.screen == written and n.voice == spoken, written
    # Guards: bare tea/ginger/sesame stay Latin, Mon is Monday,
    # ကျမ still expands alone, standard spellings unchanged.
    assert normalize("tea").voice == "tea"
    assert normalize("ginger").voice == "ginger"
    assert normalize("sesame").voice == "sesame"
    assert normalize("Mon").voice == "တနင်္လာနေ့"
    assert normalize("ကျမ").voice == "ကျွန်မ"
    assert normalize("လက်ဖက်သုပ်").voice == "လက်ဖက်သုပ်"
    assert normalize("ရေနွေးကြမ်း").voice == "ရေနွေးကြမ်း"
    assert normalize("ပထမဆုံး").voice == "ပထမဆုံး"



def test_meeshay_labels_and_variants():
    # Round 29 (Wikipedia "Meeshay"): dish variants, sides and
    # ingredients spoken in Burmese, voice only. Bare khao soi is
    # the Thai coconut dish; Shan khao soi / kao soi are Shan.
    for written, spoken in [
            ("Meeshay", "မြီးရှည်"), ("mi shay", "မြီးရှည်"),
            ("mee shay", "မြီးရှည်"), ("mee shei", "မြီးရှည်"),
            ("Mogok meeshay", "မိုးကုတ်မြီးရှည်"),
            ("Mandalay meeshay", "မန္တလေးမြီးရှည်"),
            ("Myay-oh meeshay", "မြေအိုးမြီးရှည်"),
            ("claypot meeshay", "မြေအိုးမြီးရှည်"),
            ("mohnyin tjin", "မုန်ညင်းချဉ်"),
            ("Shan khauk swè", "ရှမ်းခေါက်ဆွဲ"),
            ("Shan khao soi", "ရှမ်းခေါက်ဆွဲ"),
            ("kao soi", "ရှမ်းခေါက်ဆွဲ"),
            ("khao soi", "အုန်းနို့ခေါက်ဆွဲ"),
            ("Ohn no khao swe", "အုန်းနို့ခေါက်ဆွဲ"),
            ("Nan gyi thohk", "နန်းကြီးသုပ်"),
            ("Crossing-the-bridge noodles", "တံတားကျော်ခေါက်ဆွဲ"),
            ("rice noodles", "ဆန်ခေါက်ဆွဲ"),
            ("rice flour gel", "ဆန်မှုန့်ကျို"),
            ("fried peanut oil", "မြေပဲဆီချက်"),
            ("chilli oil", "ငရုတ်သီးဆီ"),
            ("spring onions", "ကြက်သွန်မြိတ်"),
            ("crisp fried onions", "ကြက်သွန်နီကြော်"),
            ("pickled daikon", "မုန်လာဥချဉ်"),
            ("blanched bean sprouts", "ပဲပင်ပေါက်ပြုတ်"),
            ("crushed garlic", "ကြက်သွန်ဖြူထောင်း"),
            ("salted fermented soybeans", "ပဲပုပ်"),
            ("mustard greens", "မုန်ညင်းရွက်"),
            ("chicken broth", "ကြက်ပြုတ်ရည်"),
            ("fried Burmese tofu fritters", "တို့ဖူးကြော်"),
            ("Eastern Myanmar", "မြန်မာနိုင်ငံ အရှေ့ပိုင်း"),
            ("မြီးရှေး", "မြီးရှည်"), ("မီးရှေ", "မြီးရှည်"),
            ("ရှမ်းခါက်ဆွဲ", "ရှမ်းခေါက်ဆွဲ"),
            ("ရှမ်းခေါပ်ဆွဲ", "ရှမ်းခေါက်ဆွဲ"),
            ("မုန်ညင်းချင်", "မုန်ညင်းချဉ်"),
            ("နန်းကြီးသုတ်", "နန်းကြီးသုပ်")]:
        result = normalize(written)
        assert result.voice == spoken, (written, result.voice)
        assert result.screen == written
    # Guards: bare generics stay Latin, standards unchanged.
    assert normalize("noodles").voice == "noodles"
    assert normalize("Mandalay").voice == "Mandalay"
    assert normalize("မြီးရှည်").voice == "မြီးရှည်"
    assert normalize("ရှမ်းခေါက်ဆွဲ").voice == "ရှမ်းခေါက်ဆွဲ"


def test_htamane_labels_and_variants():
    # Round 31 (Wikipedia "Htamanè"): festival, ingredients and
    # traditional units spoken in Burmese, voice only. Bare
    # rice/oil/ginger/sesame/coconut stay Latin.
    for written, spoken in [
            ("Htamanè", "ထမနဲ"), ("htamane", "ထမနဲ"),
            ("Htamane Festival", "ထမနဲထိုးပွဲတော်"),
            ("Glutinous Rice Festival", "ထမနဲထိုးပွဲတော်"),
            ("Tabodwe", "တပို့တွဲ"),
            ("full moon day of Tabodwe", "တပို့တွဲလပြည့်နေ့"),
            ("nga cheik", "ငချိတ်"),
            ("groundnut oil", "မြေပဲဆီ"),
            ("sesame seeds", "နှမ်းစေ့"),
            ("fried coconut shavings", "အုန်းဆံကြော်"),
            ("roasted peanuts", "မြေပဲလှော်"),
            ("fried ginger", "ချင်းကြော်"),
            ("banana leaves", "ငှက်ပျောရွက်"),
            ("Shwedagon Pagoda", "ရွှေတိဂုံစေတီတော်"),
            ("htamane-making competition", "ထမနဲထိုးပြိုင်ပွဲ"),
            ("bonfire festival", "မီးပုံပွဲတော်"),
            ("cold season", "ဆောင်းရာသီ"),
            ("ထမနဲး", "ထမနဲ"), ("တပို့တွဲး", "တပို့တွဲ"),
            ("ကောက်ညင်း", "ကောက်ညှင်း"),
            ("ထမင်းနဲ", "ထမနဲ")]:
        assert normalize(written).voice == spoken, (
            written, normalize(written).voice)
        assert normalize(written).screen == written
    # Units after numbers are spoken, never Latin.
    assert normalize("4 pyi").voice == "လေး ပြည်"
    assert normalize("1 viss").voice == "တစ် ပိဿာ"
    assert normalize("80 ticals").voice == "ရှစ်ဆယ် ကျပ်သား"
    # Guards: bare generics stay Latin, standards unchanged.
    for bare in ["rice", "oil", "ginger", "sesame", "coconut"]:
        assert normalize(bare).voice == bare
    assert normalize("ထမနဲ").voice == "ထမနဲ"
    assert normalize("တပို့တွဲ").voice == "တပို့တွဲ"


def test_burmese_tofu_deep_recheck_labels_and_variants():
    # Round 32: labels round 27 missed + တိုဟူး spellings.
    for written, spoken in [
            ("tofu nway", "တို့ဖူးနွေး"), ("Tofu Nway", "တို့ဖူးနွေး"),
            ("tofu thoke", "တို့ဖူးသုပ်"), ("tofu kyor", "တို့ဖူးကြော်"),
            ("pè bya", "ပဲပြား"), ("pe bya", "ပဲပြား"),
            ("kala bè", "ကုလားပဲ"), ("kala chana", "ကုလားပဲ"),
            ("Bengal gram", "ကုလားပဲ"), ("pè hmont", "ပဲမှုန့်"),
            ("zadaw bè", "စားတော်ပဲ"), ("sour rice", "ထမင်းချဉ်"),
            ("twice fried", "နှစ်ပြန်ကြော်"),
            ("green chilli", "ငရုတ်သီးစိမ်း"),
            ("crushed roasted peanuts", "မြေပဲလှော်ထောင်း"),
            ("crisp-fried onions", "ကြက်သွန်နီကြော်"),
            ("deep-fried", "ဆီနှစ်ကြော်"),
            ("တိုဟူးသုတ်", "တို့ဖူးသုပ်"), ("တိုဟူးကျော်", "တို့ဖူးကြော်"),
            ("တိုဖူ", "တို့ဖူး"), ("ပဲပြာ", "ပဲပြား"),
            ("ဆန်တဖို", "ဆန်တဖိုး")]:
        assert normalize(written).voice == spoken, (
            written, normalize(written).voice)
        assert normalize(written).screen == written
    # Guards: standards unchanged, ပထမဆုံး continuous.
    assert normalize("တို့ဖူး").voice == "တို့ဖူး"
    assert normalize("ပထမဆုံး").voice == "ပထမဆုံး"



def test_thadingyut_labels_and_variants():
    # Round 33: Thadingyut festival labels + chat spellings.
    for written, spoken in [
            ("Thadingyut Festival", "သီတင်းကျွတ်ပွဲတော်"),
            ("Thadingyut", "သီတင်းကျွတ်"),
            ("full moon day of Thadingyut", "သီတင်းကျွတ်လပြည့်နေ့"),
            ("Lighting Festival", "မီးထွန်းပွဲတော်"),
            ("Buddhist Rains Retreat", "ဝါတွင်း"),
            ("Vassa", "ဝါတွင်း"), ("Abhidhamma", "အဘိဓမ္မာ"),
            ("Trayastrimsa Heaven", "တာဝတိံသာနတ်ပြည်"),
            ("Sakra", "သိကြားမင်း"), ("zat pwes", "ဇာတ်ပွဲများ"),
            ("gadaw", "ကန်တော့"),
            ("thabeik hmyaw pwe", "သပိတ်မျှောပွဲ"),
            ("mi hmyaw pwe", "မီးမျှောပွဲ"),
            ("Shin Upagutta", "ရှင်ဥပဂုတ္တ"),
            ("oil lamps", "ဆီမီးခွက်များ"),
            ("fire balloons", "မီးပုံးပျံများ"),
            ("firecrackers", "ဗျောက်အိုးများ"),
            ("pocket money", "မုန့်ဖိုး"),
            ("Triple Gems", "ရတနာသုံးပါး"),
            ("Kathina", "ကထိန်"), ("Uposatha", "ဥပုသ်"),
            ("Tazaungdaing", "တန်ဆောင်တိုင်"),
            ("Thingyan", "သင်္ကြန်"), ("Shwegyin", "ရွှေကျင်"),
            ("Konbaung dynasty", "ကုန်းဘောင်ခေတ်"),
            ("joss-sticks", "အမွှေးတိုင်များ"),
            ("alms bowls", "သပိတ်များ"),
            ("သီတင်းကျွတ်း", "သီတင်းကျွတ်"),
            ("သတင်းကျွတ်", "သီတင်းကျွတ်"),
            ("အဘိဓမာ", "အဘိဓမ္မာ"),
            ("တာဝတိန်သာ", "တာဝတိံသာ"),
            ("ရှင်ဥပဂုတ်", "ရှင်ဥပဂုတ္တ")]:
        assert normalize(written).voice == spoken, (
            written, normalize(written).voice)
        assert normalize(written).screen == written
    # Guards: standards unchanged, ပထမဆုံး continuous.
    assert normalize("သီတင်းကျွတ်").voice == "သီတင်းကျွတ်"
    assert normalize("သတင်း").voice == "သတင်း"
    assert normalize("ပထမဆုံး").voice == "ပထမဆုံး"


def test_thingyan_labels_and_variants():
    # Round 34 (Wikipedia "Thingyan"): festival labels speak
    # Burmese in voice text; screen keeps the written form.
    for written, spoken in [
            ("Myanmar New Year", "မြန်မာနှစ်သစ်ကူး"),
            ("Water Festival", "ရေသဘင်ပွဲတော်"),
            ("Atā Thingyan Festival", "အတာသင်္ကြန်ပွဲတော်"),
            ("Thingyan Festival", "သင်္ကြန်ပွဲတော်"),
            ("Thingyan Moe", "သင်္ကြန်မိုး"),
            ("mont lone yay baw", "မုန့်လုံးရေပေါ်"),
            ("mont let saung", "မုန့်လက်ဆောင်း"),
            ("Eight Precepts", "ရှစ်ပါးသီလ"),
            ("New Year's Day", "နှစ်ဆန်းတစ်ရက်နေ့"),
            ("a-kyo nei", "အကြိုနေ့"),
            ("a-kyat", "အကြတ်"),
            ("Thagyamin", "သိကြားမင်း"),
            ("satuditha", "စတုဒိသာ"),
            ("thangyat", "သံချပ်"),
            ("padauk", "ပိတောက်"),
            ("mandat", "မဏ္ဍပ်"),
            ("pandals", "မဏ္ဍပ်များ"),
            ("water guns", "ရေသေနတ်များ"),
            ("merit-making", "ကုသိုလ်ပြုခြင်း"),
            ("သင်္ကြန်းပွဲ", "သင်္ကြန်ပွဲ"),
            ("နှစ်ဆန်းတရက်နေ့", "နှစ်ဆန်းတစ်ရက်နေ့"),
            ("အကျတ်နေ့", "အကြတ်နေ့")]:
        assert normalize(written).voice == spoken, (
            written, normalize(written).voice)
        assert normalize(written).screen == written
    # Guards: standards unchanged, ပထမဆုံး continuous.
    assert normalize("သင်္ကြန်").voice == "သင်္ကြန်"
    assert normalize("ပထမဆုံး").voice == "ပထမဆုံး"


def test_kason_vesak_labels_and_months():
    # Round 35 (Kason/Vesak + Burmese month names): labels
    # speak Burmese in voice text; screen keeps written form.
    for written, spoken in [
            ("full moon day of Kason", "ကဆုန်လပြည့်နေ့"),
            ("Kason Full Moon Day", "ကဆုန်လပြည့်နေ့"),
            ("Buddha Day", "ဗုဒ္ဓနေ့"),
            ("Vesak Day", "ဗုဒ္ဓနေ့"),
            ("Bo tree watering festival", "ညောင်ရေသွန်းပွဲတော်"),
            ("Nyaung Ye Thun Pwe", "ညောင်ရေသွန်းပွဲ"),
            ("Nyaung Ye Oh", "ညောင်ရေအိုး"),
            ("Maha Bodhi tree", "မဟာဗောဓိညောင်ပင်"),
            ("Bodhi tree", "ဗောဓိညောင်ပင်"),
            ("Paribhoga Ceti", "ပရိဘောဂစေတီ"),
            ("Eugenia sprigs", "သပြေခက်များ"),
            ("scented water", "နံ့သာရေ"),
            ("Botahtaung Pagoda", "ဗိုလ်တထောင် စေတီတော်"),
            ("Maravijaya", "မာရဝိဇယ"),
            ("Parittas", "ပရိတ်တော်များ"),
            ("Thabye", "သပြေ"),
            ("Tagu", "တန်ခူး"),
            ("Kason", "ကဆုန်"),
            ("Waso", "ဝါဆို"),
            ("Tawthalin", "တော်သလင်း"),
            ("Tabaung", "တဘောင်း"),
            ("ကဆုန်းလပြည့်", "ကဆုန်လပြည့်"),
            ("ညောင်ရေသွန်းပွဲး", "ညောင်ရေသွန်းပွဲ"),
            ("ဗုဒနေ့", "ဗုဒ္ဓနေ့")]:
        assert normalize(written).voice == spoken, (
            written, normalize(written).voice)
        assert normalize(written).screen == written
    # Guards: standards unchanged, ပထမဆုံး continuous.
    assert normalize("ကဆုန်လပြည့်နေ့").voice == "ကဆုန်လပြည့်နေ့"
    assert normalize("ပထမဆုံး").voice == "ပထမဆုံး"


def test_tazaungdaing_labels_and_variants():
    # Round 36 (Tazaungdaing/Kathina): labels speak Burmese
    # in voice text; screen keeps written form.
    for written, spoken in [
            ("full moon day of Tazaungmon", "တန်ဆောင်မုန်းလပြည့်နေ့"),
            ("Tazaungdine Festival", "တန်ဆောင်တိုင်ပွဲတော်"),
            ("Festival of Lights", "မီးထွန်းပွဲတော်"),
            ("Kathina season", "ကထိန်ရာသီ"),
            ("Kahtein", "ကထိန်"),
            ("matho thingan", "မသိုးသင်္ကန်း"),
            ("robe-weaving competition",
             "မသိုးသင်္ကန်း ရက်လုပ်ပြိုင်ပွဲ"),
            ("hot air balloons", "မီးပုံးပျံများ"),
            ("Sulamani cetiya", "စုဠာမဏိစေတီ"),
            ("mezali phu thoke", "မယ်ဇလီဖူးသုပ်"),
            ("kyimano pwe", "ကျီးမနိုးပွဲ"),
            ("swam oo hmyaw pwe", "ဆွမ်းဦးမျှောပွဲ"),
            ("procession of the 28 Buddhas",
             "နှစ်ကျိပ်ရှစ်ဆူ ဘုရားများ လှည့်လည်ပူဇော်ပွဲ"),
            ("Seinnapan", "စိန်နားပန်"),
            ("Nyameegyi", "ညမီးကြီး"),
            ("မသိုသင်္ကန်း", "မသိုးသင်္ကန်း"),
            ("မယ်ဇလီဖူးသုတ်", "မယ်ဇလီဖူးသုပ်"),
            ("ကျီးမနိုးပွဲး", "ကျီးမနိုးပွဲ"),
            ("စွမ်းဦးမျှောပွဲ", "ဆွမ်းဦးမျှောပွဲ"),
            ("မီးပုံးပျံး", "မီးပုံးပျံ")]:
        assert normalize(written).voice == spoken, (
            written, normalize(written).voice)
        assert normalize(written).screen == written
    # Guards: standards unchanged, ပထမဆုံး continuous.
    assert normalize("တန်ဆောင်တိုင်ပွဲတော်").voice == "တန်ဆောင်တိုင်ပွဲတော်"
    assert normalize("ပထမဆုံး").voice == "ပထမဆုံး"


def test_waso_dhammacakka_labels_and_variants():
    # Round 37 (Waso/Dhammacakka): labels speak Burmese in
    # voice text; screen keeps written form.
    for written, spoken in [
            ("Full Moon Day of Waso", "ဝါဆိုလပြည့်နေ့"),
            ("full moon day of Waso", "ဝါဆိုလပြည့်နေ့"),
            ("Dhammacakka Day", "ဓမ္မစကြာနေ့"),
            ("Dhammacakya Day", "ဓမ္မစကြာနေ့"),
            ("Dhammasekya Day", "ဓမ္မစကြာနေ့"),
            ("Dhammasetkya Day", "ဓမ္မစကြာနေ့"),
            ("Dhammacakka Pavattana Sutta",
             "ဓမ္မစက္ကပဝတ္တနသုတ်"),
            ("Four Noble Truths", "သစ္စာလေးပါး"),
            ("Noble Eightfold Path", "မဂ္ဂင်ရှစ်ပါး"),
            ("Buddhist Lent", "ဝါတွင်း"),
            ("Vassa retreat", "ဝါတွင်း"),
            ("Robe Offering Festival",
             "ဝါဆိုသင်္ကန်းကပ်လှူပွဲ"),
            ("Waso robe offering", "ဝါဆိုသင်္ကန်းကပ်လှူပွဲ"),
            ("ordination festival", "ရဟန်းခံပွဲတော်"),
            ("shinbyu ceremonies", "ရှင်ပြုပွဲ"),
            ("Myat Lay flower", "မြတ်လေးပန်း"),
            ("Purima Wa", "ပုရိမဝါ"),
            ("Pyitsima Wa", "ပစ္ဆိမဝါ"),
            ("wa pan", "ဝါပန်"),
            ("wa kyo", "ဝါကျိုး"),
            ("Wa-htat year", "ဝါထပ်နှစ်"),
            ("first Waso", "ပထမဝါဆို"),
            ("second Waso", "ဒုတိယဝါဆို"),
            ("Kataka", "ကရကဋ်"),
            ("Kondanna", "ကောဏ္ဍည"),
            ("five ascetics", "ပဉ္စဝဂ္ဂီ ငါးဦး"),
            ("Deer Park", "မိဂဒါဝုန်"),
            ("Kapilavatsu", "ကပိလဝတ်"),
            ("Prince Siddhartha", "သိဒ္ဓတ္ထမင်းသား"),
            ("Queen Maha Maya", "မဟာမာယာမိဖုရား"),
            ("King Suddhodana", "သုဒ္ဓေါဒနမင်းကြီး"),
            ("Sawutti", "သာဝတ္ထိ"),
            ("Prince Rahula", "ရာဟုလာမင်းသား"),
            ("Sanghamitta", "သင်္ဃမိတ္တာ"),
            ("King Asoka", "အသောကမင်းကြီး"),
            ("Tipitaka", "တိပိဋက"),
            ("Pariyatti", "ပရိယတ္တိ"),
            ("Vinaya", "ဝိနည်း"),
            ("Upasampada", "ဥပသမ္ပဒါ"),
            ("Sangha", "သံဃာ"),
            ("Hluttaw", "လွှတ်တော်"),
            ("eight priestly utensils", "ပရိက္ခရာရှစ်ပါး"),
            ("Kamma Vaca", "ကမ္မဝါစာ"),
            ("Ehi Bhikkhu", "ဧဟိဘိက္ခု"),
            ("Bodhisatta", "ဘုရားအလောင်း"),
            ("Theravada Buddhism", "ထေရဝါဒဗုဒ္ဓဘာသာ"),
            ("ဝါဆိုလပြည့်နေ့", "ဝါဆိုလပြည့်နေ့"),
            ("ဓမ္မစကျာနေ့", "ဓမ္မစကြာနေ့"),
            ("ဝါဆိုသက်န်း", "ဝါဆိုသင်္ကန်း"),
            ("ပစ္စဝဂ္ဂီ", "ပဉ္စဝဂ္ဂီ"),
            ("ကောန္ဒည", "ကောဏ္ဍည"),
            ("မိဂဒါဝုံ", "မိဂဒါဝုန်"),
            ("ပစ္စိမဝါ", "ပစ္ဆိမဝါ"),
            ("မဂ္ဂင်္ရှစ်ပါး", "မဂ္ဂင်ရှစ်ပါး"),
            ("သစ္စာလေးပါ", "သစ္စာလေးပါး"),
            ("ရှင်ပြုပွဲး", "ရှင်ပြုပွဲ"),
            ("ဝါဆိုးသင်္ကန်း", "ဝါဆိုသင်္ကန်း")]:
        assert normalize(written).voice == spoken, (
            written, normalize(written).voice)
        assert normalize(written).screen == written
    # Guards: standards unchanged, ပထမဆုံး continuous,
    # bare Maya still မာယာ (round 36), bare Waso ဝါဆို.
    assert normalize("ဝါဆိုလပြည့်နေ့").voice == "ဝါဆိုလပြည့်နေ့"
    assert normalize("ပထမဆုံး").voice == "ပထမဆုံး"
    assert normalize("Maya").voice == "မာယာ"
    assert normalize("Waso").voice == "ဝါဆို"


def test_wagaung_metta_labels_and_variants():
    # Round 38: Wagaung / Metta Day / casting-lots labels
    # (Myanmar Digital News "Wakhaung" + Wikipedia festival
    # list) spoken in Burmese, voice only; chat spellings
    # normalised in voice, screen keeps the writing.
    for written, spoken in [
            ("Full Moon Day of Wagaung", "ဝါခေါင်လပြည့်နေ့"),
            ("Full moon of Wakhaung", "ဝါခေါင်လပြည့်နေ့"),
            ("Wagaung full moon day", "ဝါခေါင်လပြည့်နေ့"),
            ("Metta Day", "မေတ္တာနေ့"),
            ("Metta A Kha Daw Nay", "မေတ္တာအခါတော်နေ့"),
            ("Day of Loving-Kindness", "မေတ္တာနေ့"),
            ("Metta Sutta", "မေတ္တာသုတ်"),
            ("Drawing Lots Festival", "စာရေးတံမဲပွဲတော်"),
            ("Casting Lots Festival", "စာရေးတံမဲပွဲတော်"),
            ("Sayey Tan Pwe", "စာရေးတံမဲပွဲ"),
            ("Sayetanme Festival", "စာရေးတံမဲပွဲတော်"),
            ("Sar Ye Tan Mei", "စာရေးတံမဲပွဲ"),
            ("Salaka-bhat", "သလာကဘတ်"),
            ("Sangha-bhat", "သံဃာဘတ်"),
            ("Uddesa-bhat", "ဥဒ္ဒေသဘတ်"),
            ("Nimantana-bhat", "နိမန္တနဘတ်"),
            ("Pakkhika-bhat", "ပက္ခိကဘတ်"),
            ("Uposathika-bhat", "ဥပေါသထိကဘတ်"),
            ("Patipadika-bhat", "ပါဋိပဒိကဘတ်"),
            ("Bhattuddesaka", "ဘတ္တုဒ္ဒေသက"),
            ("Padeithabin", "ပဒေသာပင်"),
            ("tree of plenty", "ပဒေသာပင်"),
            ("hswan ok", "ဆွမ်းအုပ်"),
            ("wa kyi-tauk", "ဝါးကျည်တောက်"),
            ("Simha", "သိဟ်"),
            ("Nan Kala", "နံကာလ"),
            ("khat-tar flower", "ခတ္တာပန်း"),
            ("land lily", "ခတ္တာပန်း"),
            ("Hpou Sha", "ဖုဿ"),
            ("Tharawun", "သရဝဏ်"),
            ("King Thihathu", "သီဟသူမင်းကြီး"),
            ("Pinya dynasty", "ပင်းယခေတ်"),
            ("King Thalun", "သာလွန်မင်းကြီး"),
            ("Nyaung Yan dynasty", "ညောင်ရမ်းခေတ်"),
            ("Shwe Umin Sayadaw", "ရွှေဥမင်ဆရာတော်"),
            ("King Bagyidaw", "ဘကြီးတော်မင်းကြီး"),
            ("Ga ma wa thi", "ဂါမဝါသီ"),
            ("Arin nja wa thi", "အရညဝါသီ"),
            ("village monks", "ဂါမဝါသီ ရဟန်းများ"),
            ("forest monks", "အရညဝါသီ ရဟန်းများ"),
            ("Taungbyone Festival", "တောင်ပြုန်းပွဲတော်"),
            ("nat festival", "နတ်ပွဲတော်"),
            ("waxing moon", "လဆန်း"),
            ("waning moon", "လဆုတ်"),
            ("Wakhaung", "ဝါခေါင်"),
            ("ဝါခေါင်လပြည့်နေ့", "ဝါခေါင်လပြည့်နေ့"),
            ("မေတ္တာ အခါတော်နေ့", "မေတ္တာအခါတော်နေ့"),
            ("စာရေးတံမဲပွဲး", "စာရေးတံမဲပွဲ"),
            ("မေတ္တာသုတ္တ", "မေတ္တာသုတ်"),
            ("သံဃဘတ်", "သံဃာဘတ်"),
            ("ပဒေသပင်", "ပဒေသာပင်"),
            ("ဆွမ်းအုတ်ပ်", "ဆွမ်းအုပ်"),
            ("ခတ်တာပန်း", "ခတ္တာပန်း")]:
        assert normalize(written).voice == spoken, (
            written, normalize(written).voice)
        assert normalize(written).screen == written
    # Guards: standards unchanged, ပထမဆုံး continuous,
    # bare Wagaung / Waso month names still spoken.
    assert normalize("ဝါခေါင်လပြည့်နေ့").voice == "ဝါခေါင်လပြည့်နေ့"
    assert normalize("မေတ္တာအခါတော်နေ့").voice == "မေတ္တာအခါတော်နေ့"
    assert normalize("ပထမဆုံး").voice == "ပထမဆုံး"
    assert normalize("Wagaung").voice == "ဝါခေါင်"
    assert normalize("Waso").voice == "ဝါဆို"


def test_tawthalin_regatta_labels_and_variants():
    # Round 39 (Burmese Wikipedia လှေပြိုင်ပွဲ + festival list):
    # Tawthalin full moon / Garudhamma Day / regatta labels
    # were Latin or half-converted ("လပြည့်နေ့ of တော်သလင်း",
    # "Regatta ပွဲတော်", "ပြည် Gyi တနင်္လာနေ့ barge" — bare Mon
    # ate the barge name); chat spellings split/long-vowel.
    for written, spoken in [
            ("Full Moon Day of Tawthalin", "တော်သလင်းလပြည့်နေ့"),
            ("full moon of Tawthalin", "တော်သလင်းလပြည့်နေ့"),
            ("Garudhamma Day", "ဂရုဓမ္မအခါတော်နေ့"),
            ("Garudhamma A Kha Daw Nay", "ဂရုဓမ္မအခါတော်နေ့"),
            ("Tawthalin Regatta Festival", "တော်သလင်း လှေပြိုင်ပွဲတော်"),
            ("Tawthalin Boat Racing Festival", "တော်သလင်း လှေပြိုင်ပွဲတော်"),
            ("Regatta Festival", "လှေပြိုင်ပွဲတော်"),
            ("boat rowing competitions", "လှေလှော်ပြိုင်ပွဲများ"),
            ("royal regatta", "ဘုရင့်လှေပြိုင်ပွဲ"),
            ("royal barge", "ဖောင်တော်"),
            ("Pyi Gyi Mon barge", "ပြည်ကြီးမွန် ဖောင်တော်"),
            ("Yinmar flower", "ရင်းမာပန်း"),
            ("Five Precepts", "ငါးပါးသီလ"),
            ("Virgo", "ကန်ရာသီ"),
            ("Kanya", "ကန်ရာသီ"),
            ("Taungthaman Boe Boe Gyi Festival",
             "တောင်သမန် ဘိုးဘိုးကြီးပွဲတော်"),
            ("Boe Boe Gyi", "ဘိုးဘိုးကြီး"),
            ("PhaungdawU", "ဖောင်တော်ဦး"),
            ("King Thibaw", "သီပေါမင်းကြီး"),
            ("Tawthalin Nay Puzun Thay", "တော်သလင်းနေ ပုစွန်သေ"),
            ("တော်သလင်းလ ပြည့်နေ့", "တော်သလင်းလပြည့်နေ့"),
            ("ဂရုဓမ္မာ အခါတော်နေ့", "ဂရုဓမ္မအခါတော်နေ့"),
            ("ဂရုဓမ္မ အခါတော်နေ့", "ဂရုဓမ္မအခါတော်နေ့"),
            ("လှေပြိုင်ပွဲး", "လှေပြိုင်ပွဲ"),
            ("လှေပြိုင် ပွဲ", "လှေပြိုင်ပွဲ"),
            ("ယင်းမာပန်း", "ရင်းမာပန်း")]:
        assert normalize(written).voice == spoken, (
            written, normalize(written).voice)
        assert normalize(written).screen == written
    # Guards: standards unchanged, ပထမဆုံး continuous,
    # bare Tawthalin / Wagaung month names still spoken.
    assert normalize("တော်သလင်းလပြည့်နေ့").voice == "တော်သလင်းလပြည့်နေ့"
    assert normalize("ဂရုဓမ္မအခါတော်နေ့").voice == "ဂရုဓမ္မအခါတော်နေ့"
    assert normalize("ပထမဆုံး").voice == "ပထမဆုံး"
    assert normalize("Tawthalin").voice == "တော်သလင်း"
    assert normalize("Wagaung").voice == "ဝါခေါင်"


def test_thadingyut_lighting_labels_and_variants():
    # Round 40 (Burmese Wikipedia သီတင်းကျွတ်ပွဲတော်):
    # Thadingyut full moon was split/missing လ or Latin,
    # alt romanisation Thadinkyut half-converted
    # ("Thadinkyut ပွဲတော်"), Abhidhamma/Pavarana Day and
    # Nirvana market left "Day"/Latin; chat spellings
    # dropped visarga / split compounds / spare visarga.
    for written, spoken in [
            ("Full Moon Day of Thadingyut",
             "သီတင်းကျွတ်လပြည့်နေ့"),
            ("full moon of Thadingyut", "သီတင်းကျွတ်လပြည့်နေ့"),
            ("Thadingyut full moon day", "သီတင်းကျွတ်လပြည့်နေ့"),
            ("Thadingyut Lighting Festival",
             "သီတင်းကျွတ်မီးထွန်းပွဲတော်"),
            ("Thadinkyut Festival", "သီတင်းကျွတ်ပွဲတော်"),
            ("Thadinkyut", "သီတင်းကျွတ်"),
            ("Thadingyut eve", "သီတင်းကျွတ်အဖိတ်နေ့"),
            ("Abhidhamma Day", "အဘိဓမ္မာအခါတော်နေ့"),
            ("Abhidhamma A Kha Daw Nay", "အဘိဓမ္မာအခါတော်နေ့"),
            ("Pavarana Day", "ပဝါရဏာနေ့"),
            ("Nirvana market", "နိဗ္ဗာန်ဈေး"),
            ("Nirvana bazaars", "နိဗ္ဗာန်ဈေးများ"),
            ("lotus flower", "ကြာပန်း"),
            ("Libra", "တူရာသီ"),
            ("သီတင်ကျွတ်", "သီတင်းကျွတ်"),
            ("သီတင်းကျွတ်ပွဲး", "သီတင်းကျွတ်ပွဲ"),
            ("သီတင်းကျွတ် လပြည့်နေ့", "သီတင်းကျွတ်လပြည့်နေ့"),
            ("သီတင်းကျွတ်လ ပြည့်နေ့", "သီတင်းကျွတ်လပြည့်နေ့"),
            ("အဘိဓမ္မာ အခါတော်နေ့", "အဘိဓမ္မာအခါတော်နေ့"),
            ("သီတင်းကျွတ်လပြည့်နေ့း", "သီတင်းကျွတ်လပြည့်နေ့"),
            ("အဘိဓမ္မာအခါတော်နေ့း", "အဘိဓမ္မာအခါတော်နေ့")]:
        assert normalize(written).voice == spoken, (
            written, normalize(written).voice)
        assert normalize(written).screen == written
    # Guards: standards unchanged, ပထမဆုံး continuous,
    # bare Thadingyut / Tawthalin / Wagaung still spoken.
    assert normalize("သီတင်းကျွတ်လပြည့်နေ့").voice == "သီတင်းကျွတ်လပြည့်နေ့"
    assert normalize("အဘိဓမ္မာအခါတော်နေ့").voice == "အဘိဓမ္မာအခါတော်နေ့"
    assert normalize("ပထမဆုံး").voice == "ပထမဆုံး"
    assert normalize("Thadingyut").voice == "သီတင်းကျွတ်"
    assert normalize("Tawthalin").voice == "တော်သလင်း"
    assert normalize("Wagaung").voice == "ဝါခေါင်"



def test_tabaung_full_moon_labels_and_variants():
    # Round 41 (Burmese Wikipedia တပေါင်းလပြည့်နေ့):
    # Tabaung labels were split/Latin or unvoiced
    # (တပေါင်း from English vs တဘောင်း from Burmese),
    # Magha Puja / Sand Pagoda / Natdaw left Latin,
    # Shwedagon festival half-converted; chat spellings
    # split compounds / spare visarga.
    for written, spoken in [
            ("Full Moon Day of Tabaung",
             "တဘောင်းလပြည့်နေ့"),
            ("full moon of Tabaung", "တဘောင်းလပြည့်နေ့"),
            ("Tabaung full moon day", "တဘောင်းလပြည့်နေ့"),
            ("Tabaung Festival", "တဘောင်းပွဲတော်"),
            ("Tabaung Pagoda Festival",
             "တဘောင်းဘုရားပွဲတော်"),
            ("Tabaung", "တဘောင်း"),
            ("Shwedagon Pagoda Festival",
             "ရွှေတိဂုံဘုရားပွဲတော်"),
            ("Shwedagon festival", "ရွှေတိဂုံဘုရားပွဲတော်"),
            ("Sand Pagoda Festival", "သဲပုံစေတီပွဲတော်"),
            ("sand pagodas", "သဲပုံစေတီများ"),
            ("Magha Puja Day", "မာဃပူဇာနေ့"),
            ("Magha Puja", "မာဃပူဇာ"),
            ("Alaungdaw Kathapa Festival",
             "အလောင်းတော်ကဿပဘုရားပွဲတော်"),
            ("Shwesettaw Festival",
             "ရွှေစက်တော်ဘုရားပွဲတော်"),
            ("Full Moon Day of Natdaw", "နတ်တော်လပြည့်နေ့"),
            ("Natdaw", "နတ်တော်"),
            ("တပေါင်း လပြည့်နေ့", "တဘောင်းလပြည့်နေ့"),
            ("တပေါင်းလ ပြည့်နေ့", "တဘောင်းလပြည့်နေ့"),
            ("တပေါင်းလပြည့်နေ့း", "တဘောင်းလပြည့်နေ့"),
            ("တပေါင်းပွဲး", "တဘောင်းပွဲ"),
            ("သဲပုံ စေတီပွဲတော်", "သဲပုံစေတီပွဲတော်"),
            ("ရွှေတိဂုံ ဘုရားပွဲတော်",
             "ရွှေတိဂုံဘုရားပွဲတော်")]:
        assert normalize(written).voice == spoken, (
            written, normalize(written).voice)
        assert normalize(written).screen == written
    # Guards: Burmese standard speaks voiced, joined;
    # ပထမဆုံး continuous; bare months still spoken.
    assert normalize("တပေါင်းလပြည့်နေ့").voice == \
        "တဘောင်းလပြည့်နေ့"
    assert normalize("သဲပုံစေတီပွဲတော်").voice == \
        "သဲပုံစေတီပွဲတော်"
    assert normalize("ပထမဆုံး").voice == "ပထမဆုံး"
    assert normalize("Thadingyut").voice == "သီတင်းကျွတ်"
    assert normalize("Nadaw").voice == "နတ်တော်"


def test_natdaw_literature_day_labels_and_variants():
    # Round 42 (Burmese Wikipedia "စာဆိုတော်နေ့"): English
    # literature labels and chat spellings speak joined
    # Burmese, voice only; screen keeps the written form.
    for written, spoken in [
            ("National Literature Day", "စာဆိုတော်နေ့"),
            ("Literature Day", "စာဆိုတော်နေ့"),
            ("Myanmar Literature Day", "စာဆိုတော်နေ့"),
            ("National Literary Day", "စာဆိုတော်နေ့"),
            ("Sarso Daw Day", "စာဆိုတော်နေ့"),
            ("Sar So Daw Day", "စာဆိုတော်နေ့"),
            ("Sarsodaw Day", "စာဆိုတော်နေ့"),
            ("Sarso Daw", "စာဆိုတော်"),
            ("Myanmar National Literature Award",
             "အမျိုးသားစာပေဆု"),
            ("National Literature Awards",
             "အမျိုးသားစာပေဆုများ"),
            ("Sarpay Beikman Manuscript Awards",
             "စာပေဗိမာန်စာမူဆုများ"),
            ("Sarpay Beikman", "စာပေဗိမာန်"),
            ("elderly writers homage ceremony",
             "သက်ကြီးစာဆိုတော်ပူဇော်ပွဲ"),
            ("Natdaw festival", "နတ်တော်ပွဲတော်"),
            ("စာဆိုတော်နေ့း", "စာဆိုတော်နေ့"),
            ("စာဆိုတော် နေ့", "စာဆိုတော်နေ့"),
            ("စာဆို တော်နေ့", "စာဆိုတော်နေ့"),
            ("အမျိုးသား စာပေဆု", "အမျိုးသားစာပေဆု"),
            ("အမျိုသားစာပေဆု", "အမျိုးသားစာပေဆု"),
            ("စာပေ ဗိမာန်", "စာပေဗိမာန်"),
            ("သက်ကြီး စာဆိုတော် ပူဇော်ပွဲ",
             "သက်ကြီးစာဆိုတော်ပူဇော်ပွဲ"),
            ("စာပေဟောပြောပွဲး", "စာပေဟောပြောပွဲ")]:
        assert normalize(written).voice == spoken, (
            written, normalize(written).voice)
        assert normalize(written).screen == written
    # Guards: Burmese standard unchanged; ပထမဆုံး
    # continuous; bare Natdaw / Tabaung still spoken.
    assert normalize("စာဆိုတော်နေ့").voice == "စာဆိုတော်နေ့"
    assert normalize("အမျိုးသားစာပေဆု").voice == \
        "အမျိုးသားစာပေဆု"
    assert normalize("ပထမဆုံး").voice == "ပထမဆုံး"
    assert normalize("Natdaw").voice == "နတ်တော်"
    assert normalize("Tabaung").voice == "တဘောင်း"



def test_kason_buddha_day_labels_and_variants():
    # Round 43 (Burmese Wikipedia "ညောင်ရေသွန်းပွဲ"):
    # English labels left Latin or half-converted, split
    # Burmese compounds, spare visarga, Wikipedia's own
    # ညောင်ရေသွင်းပွဲ, and the month + လပြည့်နေ့
    # split-join completed for all twelve months.
    for written, spoken in [
            ("Bodhi Tree Watering Festival",
             "ညောင်ရေသွန်းပွဲတော်"),
            ("Watering the Bodhi Tree festival",
             "ညောင်ရေသွန်းပွဲတော်"),
            ("Bo Tree Festival", "ညောင်ရေသွန်းပွဲတော်"),
            ("Visakha Bucha Day", "ဗုဒ္ဓနေ့"),
            ("Buddha Purnima", "ဗုဒ္ဓနေ့"),
            ("Buddha's Birthday", "ဗုဒ္ဓနေ့"),
            ("Wesak Day", "ဗုဒ္ဓနေ့"),
            ("Wesak", "ဗုဒ္ဓနေ့"),
            ("Kason Day", "ကဆုန်လပြည့်နေ့"),
            ("ညောင်ရေသွင်းပွဲတော်", "ညောင်ရေသွန်းပွဲတော်"),
            ("ညောင်ရေသွင်းပွဲ", "ညောင်ရေသွန်းပွဲ"),
            ("ညောင် ရေသွန်းပွဲ", "ညောင်ရေသွန်းပွဲ"),
            ("ညောင်ရေ သွန်းပွဲ", "ညောင်ရေသွန်းပွဲ"),
            ("ကဆုန်လပြည့်နေ့း", "ကဆုန်လပြည့်နေ့"),
            ("ကဆုန် လပြည့်နေ့", "ကဆုန်လပြည့်နေ့"),
            ("ကဆုန်လ ပြည့်နေ့", "ကဆုန်လပြည့်နေ့"),
            ("ကဆုန်လပြည့် နေ့", "ကဆုန်လပြည့်နေ့"),
            ("ဗုဒ္ဓနေ့း", "ဗုဒ္ဓနေ့"),
            ("ဗုဒ္ဓ နေ့", "ဗုဒ္ဓနေ့"),
            ("ဗောဓိ ညောင်ပင်", "ဗောဓိညောင်ပင်"),
            ("ဗောဓိညောင် ပင်", "ဗောဓိညောင်ပင်"),
            ("တန်ဆောင်မုန်း လပြည့်နေ့",
             "တန်ဆောင်မုန်းလပြည့်နေ့"),
            ("ဝါဆို လပြည့်နေ့", "ဝါဆိုလပြည့်နေ့"),
            ("နတ်တော်လပြည့်နေ့း", "နတ်တော်လပြည့်နေ့"),
            ("တပို့တွဲ လပြည့်နေ့", "တပို့တွဲလပြည့်နေ့")]:
        assert normalize(written).voice == spoken, (
            written, normalize(written).voice)
        assert normalize(written).screen == written
    # Guards: Burmese standard unchanged; ပထမဆုံး
    # continuous; round-35 labels still spoken.
    assert normalize("ညောင်ရေသွန်းပွဲ").voice == \
        "ညောင်ရေသွန်းပွဲ"
    assert normalize("ကဆုန်လပြည့်နေ့").voice == \
        "ကဆုန်လပြည့်နေ့"
    assert normalize("ပထမဆုံး").voice == "ပထမဆုံး"
    assert normalize("Buddha Day").voice == "ဗုဒ္ဓနေ့"
    assert normalize("Kason").voice == "ကဆုန်"

def test_nayon_tipitaka_exam_labels_and_variants():
    # Round 44 (Burmese Wikipedia "စာပြန်တော်ပွဲ" +
    # English Wikipedia Tipitakadhara examinations):
    # English labels left Latin or half-converted
    # (Vinaya Pitaka -> ဝိနည်း Pitaka), split Burmese
    # compounds, spare visarga, Wikipedia's own
    # သာသာနာ, and ဘ႑ာ (U+1091 Shan digit one as
    # stacked ṇḍ) read as the number တစ်.
    for written, spoken in [
            ("Tipitakadhara Tipitakakovida Selection "
             "Examinations",
             "တိပိဋကဓရ တိပိဋကကောဝိဒ ရွေးချယ်ရေး "
             "စာမေးပွဲများ"),
            ("Tipitakadhara Dhammabhandagarika",
             "တိပိဋကဓရ ဓမ္မဘဏ္ဍာဂါရိက"),
            ("Nayon Tipitaka Festival",
             "နယုန်လ စာပြန်တော်ပွဲ"),
            ("Tipitaka Festival", "ပိဋကတ်စာပြန်ပွဲ"),
            ("full moon day of Nayon", "နယုန်လပြည့်နေ့"),
            ("Mahapasana Guha Cave", "မဟာပါသာဏဂူဟာ"),
            ("Vinaya Pitaka", "ဝိနယပိဋကတ်"),
            ("Sutta Pitaka", "သုတ္တန်ပိဋကတ်"),
            ("Abhidhamma Pitaka", "အဘိဓမ္မာပိဋကတ်"),
            ("the Three Baskets", "ပိဋကတ်သုံးပုံ"),
            ("Pali Canon", "ပိဋကတ်တော်"),
            ("Tipitakakovida", "တိပိဋကကောဝိဒ"),
            ("Tipitakadhara", "တိပိဋကဓရ"),
            ("Dhammacariya", "ဓမ္မာစရိယ"),
            ("Pathamagyi", "ပထမကြီး"),
            ("Tripitaka", "တိပိဋက"),
            ("Kaba Aye", "ကမ္ဘာအေး"),
            ("ဓမ္မဘ႑ာဂါရိက", "ဓမ္မဘဏ္ဍာဂါရိက"),
            ("စာပြန်တော်ပွဲး", "စာပြန်တော်ပွဲ"),
            ("စာပြန် တော်ပွဲ", "စာပြန်တော်ပွဲ"),
            ("စာပြန်တော် ပွဲ", "စာပြန်တော်ပွဲ"),
            ("စာပြန် ပွဲ", "စာပြန်ပွဲ"),
            ("ပထမပြန်စာမေးပွဲး", "ပထမပြန်စာမေးပွဲ"),
            ("ပထမပြန် စာမေးပွဲ", "ပထမပြန်စာမေးပွဲ"),
            ("တိပိဋက ဓရ", "တိပိဋကဓရ"),
            ("တိပိဋက ကောဝိဒ", "တိပိဋကကောဝိဒ"),
            ("ပိဋကတ် သုံးပုံ", "ပိဋကတ်သုံးပုံ"),
            ("မဟာပါသာဏ ဂူဟာ", "မဟာပါသာဏဂူဟာ"),
            ("ပရိယတ္တိ သာသာနာ", "ပရိယတ္တိသာသနာ"),
            ("သာသာနာ", "သာသနာ")]:
        assert normalize(written).voice == spoken, (
            written, normalize(written).voice)
        assert normalize(written).screen == written
    # Guards: Burmese standard unchanged; ပထမဆုံး
    # continuous; older bare labels still spoken.
    assert normalize("စာပြန်တော်ပွဲ").voice == \
        "စာပြန်တော်ပွဲ"
    assert normalize("တိပိဋကဓရ").voice == "တိပိဋကဓရ"
    assert normalize("ပထမဆုံး").voice == "ပထမဆုံး"
    assert normalize("Tipitaka").voice == "တိပိဋက"
    assert normalize("Nayon").voice == "နယုန်"


def test_pyatho_cavalry_ananda_manaw_labels_and_variants():
    # Round 45 (Burmese Wikipedia "မြင်းခင်းသဘင်" +
    # "အာနန္ဒာဘုရား", English festival lists): Pyatho
    # cavalry / Ananda / Kachin Manaw labels speak
    # Burmese, voice only; screen unchanged. Also the
    # last full-moon-of-month gaps (Tagu / Nadaw /
    # Pyatho left "of" Latin, Tabodwe split).
    for written, spoken in [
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
            ("full moon day of Pyatho", "ပြာသိုလပြည့်နေ့"),
            ("full moon day of Tagu", "တန်ခူးလပြည့်နေ့"),
            ("full moon day of Nadaw", "နတ်တော်လပြည့်နေ့"),
            ("full moon day of Tabodwe", "တပို့တွဲလပြည့်နေ့"),
            ("Ananda Temple", "အာနန္ဒာဘုရား"),
            ("Ananda", "အာနန္ဒာ"),
            ("Kachin", "ကချင်"),
            ("Manaw", "မနော"),
            # Split compounds, spare visarga, and
            # Wikipedia's own မြင်ခင်း / ခြီးမြှင့်.
            ("မြင်းခင်း သဘင်", "မြင်းခင်းသဘင်"),
            ("မြင်းခင်းသဘင်ပွဲး", "မြင်းခင်းသဘင်ပွဲ"),
            ("မြင်ခင်းသဘင်", "မြင်းခင်းသဘင်"),
            ("မြင်ခင်းစက်သွင်းသဘင်တော်ပွဲ",
             "မြင်းခင်းစက်သွင်းသဘင်တော်ပွဲ"),
            ("မြင်းခင်းစက်သွင်း ပွဲ",
             "မြင်းခင်းစက်သွင်းပွဲ"),
            ("မြင်းခင်း စက်သွင်းပွဲ",
             "မြင်းခင်းစက်သွင်းပွဲ"),
            ("အာနန္ဒာ ဘုရားပွဲတော်",
             "အာနန္ဒာဘုရားပွဲတော်"),
            ("အာနန္ဒာဘုရားပွဲတော်း",
             "အာနန္ဒာဘုရားပွဲတော်"),
            ("ကချင် မနောပွဲတော်", "ကချင်မနောပွဲတော်"),
            ("မနော ပွဲတော်", "မနောပွဲတော်"),
            ("မနောပွဲတော်း", "မနောပွဲတော်"),
            ("လှံလျင် ပစ်", "လှံလျင်ပစ်"),
            ("မြင်းစီးချင်း ထိုး", "မြင်းစီးချင်းထိုး"),
            ("ဗျူဟာ သဘင်", "ဗျူဟာသဘင်"),
            ("ခြီးမြှင့်", "ချီးမြှင့်")]:
        assert normalize(written).voice == spoken, (
            written, normalize(written).voice)
        assert normalize(written).screen == written
    # Guards: Burmese standard unchanged; ပထမဆုံး
    # continuous; older bare labels still spoken.
    assert normalize("မြင်းခင်းသဘင်").voice == \
        "မြင်းခင်းသဘင်"
    assert normalize("အာနန္ဒာဘုရားပွဲတော်").voice == \
        "အာနန္ဒာဘုရားပွဲတော်"
    assert normalize("ပထမဆုံး").voice == "ပထမဆုံး"
    assert normalize("Tipitaka").voice == "တိပိဋက"
    assert normalize("Pyatho").voice == "ပြာသို"



def test_karen_new_year_labels_and_variants():
    # Round 46 (Burmese Wikipedia "ကရင်နှစ်သစ်ကူးနေ့" +
    # English Wikipedia "Karen New Year"): Karen/Kayin
    # New Year, don/doe dance, bamboo dance labels speak
    # Burmese, voice only; screen unchanged. Karen New
    # Year falls on ပြာသိုလဆန်းတစ်ရက် (first day of
    # Pyatho), not Nadaw.
    for written, spoken in [
            ("Karen National New Year Day",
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
            ("Karen Don Dance", "ကရင်ဒုံးယိမ်းအက"),
            ("Doe Dance", "ဒုံးယိမ်းအက"),
            ("Don Dance", "ဒုံးယိမ်းအက"),
            ("Karen bamboo dance", "ကရင်ဝါးညှပ်အက"),
            ("bamboo dance", "ဝါးညှပ်အက"),
            ("Karen national flag",
             "ကရင်အမျိုးသားအလံတော်"),
            ("Karen national anthem",
             "ကရင်အမျိုးသားသီချင်း"),
            ("first day of Pyatho",
             "ပြာသိုလဆန်းတစ်ရက်နေ့"),
            ("Karen people", "ကရင်လူမျိုးများ"),
            ("Phi Bu Yaw", "ဖိဖုယော်"),
            ("Hpa-An", "ဘားအံ"),
            ("Karen", "ကရင်"),
            # Split compounds, spare visarga, ရ for ယ in
            # ဒုံးရိမ်းအက, Wikipedia's လပြာသိုဆန်း order.
            ("ကရင် နှစ်သစ်ကူး", "ကရင်နှစ်သစ်ကူး"),
            ("ကရင်နှစ်သစ်ကူး ပွဲတော်",
             "ကရင်နှစ်သစ်ကူးပွဲတော်"),
            ("ကရင်နှစ်သစ်ကူးနေ့း", "ကရင်နှစ်သစ်ကူးနေ့"),
            ("ကရင်အမျိုးသား နှစ်သစ်ကူးနေ့",
             "ကရင်အမျိုးသားနှစ်သစ်ကူးနေ့"),
            ("ဒုံးရိမ်းအက", "ဒုံးယိမ်းအက"),
            ("ဒုံးယိမ်း အက", "ဒုံးယိမ်းအက"),
            ("ဝါးညှပ် အက", "ဝါးညှပ်အက"),
            ("ကောက်သစ်စား ပွဲ", "ကောက်သစ်စားပွဲ"),
            ("လပြာသိုဆန်း", "ပြာသိုလဆန်း"),
            ("ပြာသိုလဆန်း တစ်ရက်",
             "ပြာသိုလဆန်းတစ်ရက်"),
            ("ကရင်တောင်သူ ရုပ်ကြီး",
             "ကရင်တောင်သူရုပ်ကြီး")]:
        assert normalize(written).voice == spoken, (
            written, normalize(written).voice)
        assert normalize(written).screen == written
    # Guards: Burmese standard unchanged; older Kayin
    # compounds stay joined; ပထမဆုံး continuous.
    assert normalize("ကရင်နှစ်သစ်ကူးနေ့").voice == \
        "ကရင်နှစ်သစ်ကူးနေ့"
    assert normalize("Kayin State").voice == "ကရင်ပြည်နယ်"
    assert normalize("Kayin mohinga").voice == \
        "ကရင်မုန့်ဟင်းခါး"
    assert normalize("ပထမဆုံး").voice == "ပထမဆုံး"
    assert normalize("Kachin New Year").voice == \
        "ကချင်နှစ်သစ်ကူး"



def test_kathina_tazaungmon_labels_and_variants():
    # Round 47: Burmese Wikipedia "တန်ဆောင်မုန်းလ" +
    # English Wikipedia "Kathina". Voice only; screen
    # keeps what was written.
    for written, spoken in [
            ("Kathina Festival", "ကထိန်ပွဲတော်"),
            ("Kahtein festival", "ကထိန်ပွဲတော်"),
            ("Kathein", "ကထိန်"),
            ("Kathina robe offering",
             "ကထိန်သင်္ကန်းကပ်လှူပွဲ"),
            ("communal Kathina", "စုပေါင်းမဟာဘုံကထိန်"),
            ("badaytha bin", "ပဒေသာပင်"),
            ("money tree offering", "ပဒေသာပင် အလှူ"),
            ("Tazaungmon full moon",
             "တန်ဆောင်မုန်းလပြည့်နေ့"),
            ("first waning day of Thadingyut",
             "သီတင်းကျွတ်လပြည့်ကျော်တစ်ရက်နေ့"),
            ("Nirvana market", "နိဗ္ဗာန်ဈေး"),
            ("night of the thieves", "သူခိုးကြီးည"),
            ("ကထိန် ပွဲတော်", "ကထိန်ပွဲတော်"),
            ("ကထိန်ပွဲတော်း", "ကထိန်ပွဲတော်"),
            ("မသိုး သင်္ကန်း", "မသိုးသင်္ကန်း"),
            ("ပဒေသာ ပင်", "ပဒေသာပင်"),
            ("မဟာဘုံ ကထိန်", "မဟာဘုံကထိန်"),
            ("ပံ့သကူ ပစ်ပွဲ", "ပံ့သကူပစ်ပွဲ"),
            ("တန်ဆောင်မှုန်းလ", "တန်ဆောင်မုန်းလ"),
            ("တန်ဆောင်းမုန်းလ", "တန်ဆောင်မုန်းလ")]:
        assert normalize(written).voice == spoken, (
            written, normalize(written).voice)
        assert normalize(written).screen == written
    # Guards: standard Burmese unchanged; older Kathina
    # labels and ပထမဆုံး still hold.
    assert normalize("ကထိန်ပွဲတော်").voice == "ကထိန်ပွဲတော်"
    assert normalize("Kathina season").voice == "ကထိန်ရာသီ"
    assert normalize("matho thingan").voice == "မသိုးသင်္ကန်း"
    assert normalize("ပထမဆုံး").voice == "ပထမဆုံး"



def test_htamane_tabodwe_labels_and_variants():
    # Round 48 (Burmese Wikipedia "ထမနဲပွဲ"): English
    # labels spoken, split compounds joined, Wikipedia's
    # own ထမင်းနှဲ / ထမနှဲ / နှမ်းမနဲ / မိးဖုန်းပွဲ /
    # တပိုဝ်တွဲ spellings standardized, voice only.
    cases = {
        "Tabodwe full moon day": "တပို့တွဲလပြည့်နေ့",
        "Tabodwe full moon": "တပို့တွဲလပြည့်နေ့",
        # မွန်, never the weekday တနင်္လာနေ့.
        "Mon National Day": "မွန်အမျိုးသားနေ့",
        "htamane competition": "ထမနဲထိုးပြိုင်ပွဲ",
        "sticky rice festival": "ထမနဲပွဲတော်",
        "yagu festival": "ယာဂုပွဲ",
        "Magha nakshatra": "မာဃနက္ခတ်",
        "pauk flower": "ပေါက်ပန်း",
        "Butea monosperma": "ပေါက်ပင်",
        "Aquarius": "ကုံရာသီ",
        "ထမနဲ ပွဲ": "ထမနဲပွဲ",
        "ထမနဲပွဲတော်း": "ထမနဲပွဲတော်",
        "ထမနဲထိုး ပြိုင်ပွဲ": "ထမနဲထိုးပြိုင်ပွဲ",
        "မီးပုံ ပွဲ": "မီးပုံပွဲ",
        "မီးဖုန်း သဘင်": "မီးဖုန်းသဘင်",
        "မိးဖုန်းပွဲ": "မီးဖုန်းပွဲ",
        "ယာဂု ပွဲ": "ယာဂုပွဲ",
        "မာဃ နက္ခတ်": "မာဃနက္ခတ်",
        "ပေါက် ပန်း": "ပေါက်ပန်း",
        "ဧကာဒသမ လ": "ဧကာဒသမလ",
        "ထမင်းနှဲ": "ထမနဲ",
        "နှမ်းမနဲ": "ထမနဲ",
        "ထမနှဲ": "ထမနဲ",
        "တပိုဝ်တွဲ": "တပို့တွဲ",
    }
    for written, spoken in cases.items():
        result = normalize(written)
        assert result.voice == spoken, (written, result.voice)
        assert result.screen == written
    # Guards: standard Burmese unchanged; ထမနဲ့ can be
    # ထမနဲ + နဲ့ ("with htamane") and stays; older
    # htamane/Kathina labels and ပထမဆုံး still hold.
    assert normalize("ထမနဲပွဲတော်").voice == "ထမနဲပွဲတော်"
    assert normalize("ထမနဲ့ လက်ဖက်").voice == "ထမနဲ့ လက်ဖက်"
    assert normalize("Htamane Festival").voice == "ထမနဲထိုးပွဲတော်"
    assert normalize("Kathina Festival").voice == "ကထိန်ပွဲတော်"
    assert normalize("ပထမဆုံး").voice == "ပထမဆုံး"



def test_mount_popa_labels_and_variants():
    # Round 49 (Burmese Wikipedia "ပုပ္ပါးတောင်"):
    # English labels spoken, split compounds joined,
    # Wikipedia body's own ပုပ္ပား standardized to
    # ပုပ္ပါး, voice only.
    cases = {
        "Mount Popa": "ပုပ္ပါးတောင်",
        "Mt Popa": "ပုပ္ပါးတောင်",
        "Popa Mountain": "ပုပ္ပါးတောင်",
        "Taung Kalat": "တောင်ကလပ်",
        "Taung Ma-gyi": "တောင်မကြီး",
        "Min Mahagiri": "မင်းမဟာဂီရိ",
        "MinMahagiri": "မင်းမဟာဂီရိ",
        "Mahagiri nats": "မဟာဂီရိနတ်မောင်နှမ",
        "Popa Medaw": "ပုပ္ပါးမယ်တော်",
        "Me Wunna": "မယ်ဝဏ္ဏ",
        "Byatta": "ဗျတ္တ",
        "Popa langur": "ပုပ္ပါးမျောက်လွှဲကျော်",
        "dormant volcano": "မီးတောင်ဟောင်း",
        "stratovolcano": "အလွှာလိုက်မီးတောင်",
        "nat worship center": "နတ်ကိုးကွယ်မှုဗဟိုဌာန",
        "Burma's Mount Olympus": "မြန်မာ့အိုလံပတ်စ်တောင်",
        "southeast of Bagan": "ပုဂံမြို့၏ အရှေ့တောင်ဘက်",
        "777 steps": "ခုနစ်ရာခုနစ်ဆယ့်ခုနစ် လှေကားထစ်",
        "ပုပ္ပားတောင်": "ပုပ္ပါးတောင်",
        "ပုပ္ပါး တောင်": "ပုပ္ပါးတောင်",
        "ပုပ္ပါးတောင်း": "ပုပ္ပါးတောင်",
        "တောင် ကလပ်": "တောင်ကလပ်",
        "တောင် မကြီး": "တောင်မကြီး",
        "မဟာဂီရိ နတ်မောင်နှမ": "မဟာဂီရိနတ်မောင်နှမ",
        "စံကား ပန်း": "စံကားပန်း",
        "နတ် တောင်": "နတ်တောင်",
        "မီးတောင် ဟောင်း": "မီးတောင်ဟောင်း",
        "တောင်တက် ပွဲ": "တောင်တက်ပွဲ",
    }
    for written, spoken in cases.items():
        result = normalize(written)
        assert result.voice == spoken, (written, result.voice)
        assert result.screen == written
    # Guards: standard Burmese unchanged; older labels
    # and ပထမဆုံး still hold.
    assert normalize("ပုပ္ပါးတောင်").voice == "ပုပ္ပါးတောင်"
    assert normalize("Htamane Festival").voice == "ထမနဲထိုးပွဲတော်"
    assert normalize("Mon National Day").voice == "မွန်အမျိုးသားနေ့"
    assert normalize("ပထမဆုံး").voice == "ပထမဆုံး"



def test_mrauk_u_labels_and_variants():
    # Round 50 (Rakhine Wikipedia "မြောက်ဦးမြို့" +
    # English Wikipedia "Mrauk U"): English labels
    # spoken, split compounds joined, Rakhine
    # သျှစ်သောင်း / ထုက္ကံသိမ် standardized, voice only.
    # "Min Saw Mon" must never become တနင်္လာနေ့.
    cases = {
        "Mrauk U": "မြောက်ဦး",
        "Mrauk-U": "မြောက်ဦး",
        "Kingdom of Mrauk U": "မြောက်ဦးဘုရင့်နိုင်ငံတော်",
        "Kingdom of Arakan": "ရခိုင်ဘုရင့်နိုင်ငံတော်",
        "Arakanese": "ရခိုင်",
        "Shite-thaung Temple": "ရှစ်သောင်းဘုရား",
        "Shitthaung Temple": "ရှစ်သောင်းဘုရား",
        "Temple of 80,000 Images": "ရှစ်သောင်းပုထိုးတော်ကြီး",
        "Temple of Victory": "ရှစ်သောင်းပုထိုးတော်ကြီး",
        "Htukkanthein Temple": "ထုက္ကန်သိမ်ပုထိုးတော်ကြီး",
        "Htukkan Ordination Hall": "ထုက္ကန်သိမ်ပုထိုးတော်ကြီး",
        "Koe-thaung Temple": "ကိုးသောင်းပုထိုးတော်ကြီး",
        "Temple of 90,000 Images": "ကိုးသောင်းပုထိုးတော်ကြီး",
        "Andaw-thein Temple": "အံတော်သိမ်ဘုရား",
        "Le-myet-hna Temple": "လေးမျက်နှာဘုရား",
        "Ratanabon Pagoda": "ရတနာပုံစေတီ",
        "Five Man Pagodas": "မာန်ငါးဆူစေတီများ",
        "Mingala Man Aung Pagoda": "မင်္ဂလာမာန်အောင်စေတီ",
        "Sanda Muni Temple": "စန္ဒမုနိပုထိုး",
        "Min Saw Mon": "မင်းစောမွန်",
        "King Min Bin": "မင်းဗာကြီး",
        "Min Phalaung": "မင်းဖလောင်း",
        "Kaladan River": "ကုလားတန်မြစ်",
        "Rakhine Yoma": "ရခိုင်ရိုးမ",
        "Bay of Bengal": "ဘင်္ဂလားပင်လယ်အော်",
        "Sittwe": "စစ်တွေ",
        "second only to Bagan": "ပုဂံပြီးလျှင် ဒုတိယအများဆုံး",
        "80,000 Buddha images": "ရှစ်သောင်း ဗုဒ္ဓဆင်းတုတော်များ",
        "မြောက် ဦး": "မြောက်ဦး",
        "မြောက်ဦး မြို့": "မြောက်ဦးမြို့",
        "မြောက်ဦးမြို့း": "မြောက်ဦးမြို့",
        "ရှစ်သောင်း ဘုရား": "ရှစ်သောင်းဘုရား",
        "သျှစ်သောင်းပုထိုး": "ရှစ်သောင်းပုထိုး",
        "ထုက္ကံသိမ်": "ထုက္ကန်သိမ်",
        "ကိုးသောင်း ဘုရား": "ကိုးသောင်းဘုရား",
        "အံတော် သိမ်": "အံတော်သိမ်",
    }
    for written, spoken in cases.items():
        result = normalize(written)
        assert result.voice == spoken, (written, result.voice)
        assert result.screen == written
    # Guards: standard Burmese unchanged; older labels
    # and ပထမဆုံး still hold.
    assert normalize("မြောက်ဦး").voice == "မြောက်ဦး"
    assert normalize("Mount Popa").voice == "ပုပ္ပါးတောင်"
    assert normalize("Mon National Day").voice == "မွန်အမျိုးသားနေ့"
    assert normalize("ပထမဆုံး").voice == "ပထမဆုံး"


def test_pyu_ancient_cities_labels_and_variants():
    cases = {
        "Pyu Ancient Cities": "ပျူမြို့ဟောင်းများ",
        "Sri Ksetra": "သရေခေတ္တရာ",
        "Thayekhittaya": "သရေခေတ္တရာ",
        "Beikthano": "ဗိဿနိုး",
        "Halin": "ဟန်လင်း",
        "Halingyi": "ဟန်လင်း",
        "Bawbawgyi Stupa": "ဘောဘောကြီးစေတီ",
        "Hmawza": "မှော်ဇာ",
        "Pyay": "ပြည်",
        "Prome": "ပြည်",
        "Taungdwingyi": "တောင်တွင်းကြီး",
        "World Heritage Site": "ကမ္ဘာ့အမွေအနှစ်နေရာ",
        "Myanmar's first World Heritage site":
            "မြန်မာနိုင်ငံ၏ ပထမဆုံး ကမ္ဘာ့အမွေအနှစ်နေရာ",
        "city of Vishnu": "ဗိဿနိုးမြို့",
        "Pyu kingdoms": "ပျူဘုရင့်နိုင်ငံများ",
        "Irrawaddy basin": "ဧရာဝတီမြစ်ဝှမ်း",
        "dry zone": "အပူပိုင်းခြောက်သွေ့ဇုန်",
        "သရေခေတ္တရာ မြို့ဟောင်း": "သရေခေတ္တရာမြို့ဟောင်း",
        "ဗိဿနိုး မြို့ဟောင်း": "ဗိဿနိုးမြို့ဟောင်း",
        "ဟန်လင်း မြို့ဟောင်း": "ဟန်လင်းမြို့ဟောင်း",
        "ပျူ မြို့ဟောင်း": "ပျူမြို့ဟောင်း",
        "ဘောဘောကြီး စေတီ": "ဘောဘောကြီးစေတီ",
        "ဟလင်း": "ဟန်လင်း",
        "သရေခေတ္တရားမြို့": "သရေခေတ္တရာမြို့",
    }
    for written, spoken in cases.items():
        result = normalize(written)
        assert result.voice == spoken, (written, result.voice)
        assert result.screen == written
    assert normalize("သရေခေတ္တရာ").voice == "သရေခေတ္တရာ"
    assert normalize("Mrauk U").voice == "မြောက်ဦး"
    assert normalize("Mount Popa").voice == "ပုပ္ပါးတောင်"
    assert normalize("ပထမဆုံး").voice == "ပထမဆုံး"



def test_hkakabo_razi_labels_and_variants():
    cases = {
        "Hkakabo Razi": "ခါကာဘိုရာဇီ",
        "Khakaborazi National Park": "ခါကာဘိုရာဇီအမျိုးသားဥယျာဉ်",
        "Gamlang Razi": "ဂမ်လန်ရာဇီ",
        "Dindaw Razi": "ဒင်းဒေါရာဇီ",
        "Takashi Ozaki": "တကာရှိအိုဇာကီ",
        "Nyima Gyaltsen": "ညီမာဂျယ်လ်ဆင်",
        "Frank Kingdon-Ward": "ဖရန့်ကင်းဒန်ဝါဒ်",
        "Kachin State": "ကချင်ပြည်နယ်",
        "Putao District": "ပူတာအိုခရိုင်",
        "Nogmung Township": "နောင်မွန်းမြို့နယ်",
        "Himalayas": "ဟိမဝန္တာတောင်တန်း",
        "Southeast Asia": "အရှေ့တောင်အာရှ",
        "Myanmar's highest mountain":
            "မြန်မာနိုင်ငံ၏ အမြင့်ဆုံးတောင်",
        "highest mountain in Southeast Asia":
            "အရှေ့တောင်အာရှတွင် အမြင့်ဆုံးတောင်",
        "first ascent": "ပထမဆုံးတက်ရောက်မှု",
        "Mount Victoria": "နတ်မတောင်",
        "Saramati": "စာရာမေတိ",
        "ခါကာဘိုရာဇီ တောင်": "ခါကာဘိုရာဇီတောင်",
        "ခါခါဘိုရာဇီ": "ခါကာဘိုရာဇီ",
        "ခါကာဘိုရာဇီး": "ခါကာဘိုရာဇီ",
        "ကချင် ပြည်နယ်": "ကချင်ပြည်နယ်",
        "ပူတာအို မြို့": "ပူတာအိုမြို့",
        "အရှေ့တောင် အာရှ": "အရှေ့တောင်အာရှ",
    }
    for written, spoken in cases.items():
        result = normalize(written)
        assert result.voice == spoken, (written, result.voice)
        assert result.screen == written
    assert normalize("ခါကာဘိုရာဇီ").voice == "ခါကာဘိုရာဇီ"
    assert normalize("Kachin Manaw Festival").voice == \
        "ကချင်မနောပွဲတော်"
    assert normalize("Pyu Ancient Cities").voice == \
        "ပျူမြို့ဟောင်းများ"
    assert normalize("ပထမဆုံး").voice == "ပထမဆုံး"



def test_mingun_labels_and_variants():
    cases = {
        "Mingun Pahtodawgyi": "မင်းကွန်းပုထိုးတော်ကြီး",
        "Mingun Bell": "မင်းကွန်းခေါင်းလောင်းတော်ကြီး",
        "Hsinbyume Pagoda": "မြသိန်းတန်စေတီ",
        "Myatheindan Pagoda": "မြသိန်းတန်စေတီ",
        "King Bodawpaya": "ဘိုးတော်ဘုရား",
        "Princess Hsinbyume": "ဆင်ဖြူမယ်မင်းသမီး",
        "Sagaing Region": "စစ်ကိုင်းတိုင်းဒေသကြီး",
        "Sagaing Township": "စစ်ကိုင်းမြို့နယ်",
        "Ayeyarwady River": "ဧရာဝတီမြစ်",
        "Irrawaddy River": "ဧရာဝတီမြစ်",
        "Mount Meru": "မြင့်မိုရ်တောင်",
        "Myanmar's largest ringing bell":
            "မြန်မာနိုင်ငံ၏ အကြီးဆုံး တီးခတ်နိုင်သော ခေါင်းလောင်း",
        "largest ringing bell in the world":
            "ကမ္ဘာ့အကြီးဆုံး တီးခတ်နိုင်သော ခေါင်းလောင်း",
        "unfinished stupa": "အပြီးမသတ်သော စေတီ",
        "Min Hpyu Hman Hman Pyaw": "မင်းဖြူမှန်မှန်ပြော",
        "Settawya Pagoda": "စက်တော်ရာဘုရား",
        "Pondaw Pagoda": "ပုံတော်ရာဘုရား",
        "Mingun Sayadaw": "မင်းကွန်းဆရာတော်",
        "west bank of the Ayeyarwady River":
            "ဧရာဝတီမြစ် အနောက်ဘက်ကမ်း",
        "Mingun": "မင်းကွန်း",
        "မင်းကွန်း ပုထိုးတော်ကြီး": "မင်းကွန်းပုထိုးတော်ကြီး",
        "မင်းကွန် မြို့": "မင်းကွန်းမြို့",
        "မြသိန်းတန်း စေတီ": "မြသိန်းတန်စေတီ",
        "စစ်ကိုင်း တိုင်းဒေသကြီး": "စစ်ကိုင်းတိုင်းဒေသကြီး",
        "ဘိုးတော် ဘုရား": "ဘိုးတော်ဘုရား",
        "မင်းဖြူ မှန်မှန် ပြော": "မင်းဖြူမှန်မှန်ပြော",
    }
    for written, spoken in cases.items():
        result = normalize(written)
        assert result.voice == spoken, (written, result.voice)
        assert result.screen == written
    assert normalize("မင်းကွန်းပုထိုးတော်ကြီး").voice == \
        "မင်းကွန်းပုထိုးတော်ကြီး"
    assert normalize("Hkakabo Razi").voice == "ခါကာဘိုရာဇီ"
    assert normalize("Pyu Ancient Cities").voice == \
        "ပျူမြို့ဟောင်းများ"
    assert normalize("ပထမဆုံး").voice == "ပထမဆုံး"



def test_pyin_oo_lwin_labels_and_variants():
    cases = {
        "National Kandawgyi Botanical Gardens":
            "အမျိုးသားကန်တော်ကြီးဥယျာဉ်",
        "Kandawgyi Gardens": "ကန်တော်ကြီးဥယျာဉ်",
        "Maha Ant Htoo Kan Thar Pagoda":
            "မဟာအံ့ထူးကံသာဘုရား",
        "longest railway trestle in the world":
            "ကမ္ဘာ့အရှည်ဆုံး ရထားတံတား",
        "highest railway bridge in Myanmar":
            "မြန်မာနိုင်ငံ၏ အမြင့်ဆုံး ရထားတံတား",
        "Myanmar's summer capital":
            "မြန်မာနိုင်ငံ၏ နွေရာသီမြို့တော်",
        "Mandalay-Lashio Railway": "မန္တလေးလားရှိုး ရထားလမ်း",
        "Defence Services Academy": "စစ်တက္ကသိုလ်",
        "Peik Chin Myaung Cave": "ပိတ်ချင်းမြောင်ဂူ",
        "Pwe Kauk Falls": "ပွဲကောက်ရေတံခွန်",
        "Gokteik Viaduct": "ဂုတ်ထိပ်တံတား",
        "Goteik Viaduct": "ဂုတ်ထိပ်တံတား",
        "City of Flowers": "ပန်းမြို့တော်",
        "horse-drawn carriage": "မြင်းလှည်း",
        "botanical garden": "ပန်းဥယျာဉ်",
        "hill station": "တောင်စခန်းမြို့",
        "summer capital": "နွေရာသီမြို့တော်",
        "Pyin U Lwin": "ပြင်ဦးလွင်",
        "Pan Myodaw": "ပန်းမြို့တော်",
        "Colonel May": "ဗိုလ်မှူးကြီး မေ",
        "strawberry": "စတော်ဘယ်ရီသီး",
        "Maymyo": "မေမြို့",
        "ပြင်ဦး လွင်": "ပြင်ဦးလွင်",
        "ပြင်ဦးလွင် မြို့": "ပြင်ဦးလွင်မြို့",
        "မေ မြို့": "မေမြို့",
        "ပန်း မြို့တော်": "ပန်းမြို့တော်",
        "အမျိုးသား ကန်တော်ကြီး ဥယျာဉ်":
            "အမျိုးသားကန်တော်ကြီးဥယျာဉ်",
        "ဂုတ် ထိပ် တံတား": "ဂုတ်ထိပ်တံတား",
        "ပွဲ ကောက် ရေတံခွန်": "ပွဲကောက်ရေတံခွန်",
        "ပိတ်ချင်း မြောင် ဂူ": "ပိတ်ချင်းမြောင်ဂူ",
        "မန္တလေး တိုင်းဒေသကြီး": "မန္တလေးတိုင်းဒေသကြီး",
        "ရှမ်း ကုန်းပြင်မြင့်": "ရှမ်းကုန်းပြင်မြင့်",
        "မြင်း လှည်း": "မြင်းလှည်း",
    }
    for written, spoken in cases.items():
        result = normalize(written)
        assert result.voice == spoken, (written, result.voice)
        assert result.screen == written
    assert normalize("ပြင်ဦးလွင်မြို့").voice == "ပြင်ဦးလွင်မြို့"
    assert normalize("Mingun Bell").voice == \
        "မင်းကွန်းခေါင်းလောင်းတော်ကြီး"
    assert normalize("ပထမဆုံး").voice == "ပထမဆုံး"


def test_kalaw_labels_and_variants():
    cases = {
        "Kalaw District": "ကလောခရိုင်",
        "Kalaw Township": "ကလောမြို့နယ်",
        "Christ the King Church":
            "ခရစ်တော်ဘုရင် ဘုရားရှိခိုးကျောင်း",
        "Shwe Oo Min Cave": "ရွှေဥမင်ဂူဘုရား",
        "Shwe U Min Pagoda": "ရွှေဥမင်ဂူဘုရား",
        "Aung Chang Tha Stupa": "အောင်ချမ်းသာစေတီ",
        "Thein Taung Pagoda": "သိမ်တောင်စေတီ",
        "Su Taung Pyae Pagoda": "ဆုတောင်းပြည့်စေတီ",
        "Kalaw Myoma Market": "ကလောမြို့မဈေး",
        "Kalaw Tower": "ကလောနာရီစင်",
        "Thazi-Shwenyaung railway":
            "သာစည်ရွှေညောင် မီးရထားလမ်း",
        "Command & General Staff College":
            "စစ်ဦးစီးတက္ကသိုလ်",
        "Ministry of Home Affairs":
            "ပြည်ထဲရေးဝန်ကြီးဌာန",
        "high-altitude holiday resort":
            "တောင်ပေါ်အပန်းဖြေစခန်း",
        "colonial hill station":
            "ကိုလိုနီခေတ် တောင်စခန်းမြို့",
        "Myanmar's hill town":
            "မြန်မာနိုင်ငံ၏ တောင်ပေါ်မြို့",
        "district capital": "ခရိုင်ရုံးစိုက်ရာမြို့",
        "hiking and trekking": "တောင်တက်ခရီး",
        "trekking trails": "တောင်တက်လမ်းများ",
        "28-day tourist visa":
            "နှစ်ဆယ့်ရှစ်ရက် ခရီးသွားဗီဇာ",
        "Hnee Paya": "နှီးဘုရား",
        "Smith Dun": "စမစ်ဒွန်း",
        "Pindaya": "ပင်းတယ",
        "Danaw": "ဓနော",
        "Taung Yo": "တောင်ရိုး",
        "Pa-O": "ပအိုဝ်း",
        "Kalaw": "ကလော",
        "ကလော မြို့": "ကလောမြို့",
        "ကလော ခရိုင်": "ကလောခရိုင်",
        "ရှမ်း ပြည်နယ်": "ရှမ်းပြည်နယ်",
        "တောင်ပေါ် အပန်းဖြေ စခန်းမြို့":
            "တောင်ပေါ်အပန်းဖြေစခန်းမြို့",
        "အင်းလေး ကန်": "အင်းလေးကန်",
        "ရွှေ ဥမင် ဂူဘုရား": "ရွှေဥမင်ဂူဘုရား",
        "ကလော နှီးဘုရား": "ကလောနှီးဘုရား",
        "မြင်း မထိ ဂူ": "မြင်းမထိဂူ",
        "သိမ် တောင် ဘုန်းကြီးကျောင်း":
            "သိမ်တောင်ဘုန်းကြီးကျောင်း",
        "သာစည် ရွှေညောင် မီးရထားလမ်း":
            "သာစည်ရွှေညောင် မီးရထားလမ်း",
        "ပအိုဝ်း ရိုးရာ မီးလုံး လွှတ်ပွဲ":
            "ပအိုဝ်းရိုးရာ မီးလုံးလွှတ်ပွဲ",
        "မီး ရှော်တိုင် ပွဲ": "မီးရှော်တိုင်ပွဲ",
        "ထင်း ရှူးပင်": "ထင်းရှူးပင်",
        "လှည်း ဈေး": "လှည်းဈေး",
    }
    for written, spoken in cases.items():
        result = normalize(written)
        assert result.voice == spoken, (written, result.voice)
        assert result.screen == written
    # မီးရှော် must never be eaten by the မီးရှေ chat
    # spelling of မြီးရှည် (round 55).
    assert normalize("မီးရှော်တိုင်ပွဲ").voice == "မီးရှော်တိုင်ပွဲ"
    assert normalize("မီးရှေ").voice == "မြီးရှည်"
    assert normalize("ကလောမြို့").voice == "ကလောမြို့"
    assert normalize("Pyin U Lwin").voice == "ပြင်ဦးလွင်"
    assert normalize("ပထမဆုံး").voice == "ပထမဆုံး"



def test_hpa_an_labels_and_variants():
    # Round 56, Hpa-An / ဘားအံ (Burmese Wikipedia
    # "ဆဒ္ဒန်ဂူ" / "ကော့ဂွန်းဂူ" + English Wikipedia
    # "Hpa-an", CC BY-SA): voice only, screen kept.
    cases = {
        "Pa-an": "ဘားအံ",
        "Hpa-an District": "ဘားအံခရိုင်",
        "Hpa-an Township": "ဘားအံမြို့နယ်",
        "Mount Zwegabin": "ဇွဲကပင်တောင်",
        "Mount Taung Wine": "တောင်ဝိုင်းတောင်",
        "Mount Hpan Pu": "ဖားပုတောင်",
        "Saddan Cave": "ဆဒ္ဒန်ဂူ",
        "Sadan Cave": "ဆဒ္ဒန်ဂူ",
        "Kawgun Cave": "ကော့ဂွန်းဂူ",
        "Kawgon Cave": "ကော့ဂွန်းဂူ",
        "Kawgoon Cave": "ကော့ဂွန်းဂူ",
        "Kyauk Ka Lat Pagoda": "ကျောက်ကလပ်စေတီ",
        "Kyauk Kalap": "ကျောက်ကလပ်",
        "Shwe Yin Myaw Pagoda": "ရွှေရင်မျှော်စေတီ",
        "Bayin Nyi Naung Cave": "ဘုရင့်ညီနောင်ဂူ",
        "Yathae Byan Cave": "ရသေ့ပျံဂူ",
        "Kaw-ka-thaung Cave": "ကော့ကသောင်ဂူ",
        "Linno Cave": "လင်းနို့ဂူ",
        "Kyone Htaw Waterfall": "ကျုံထော်ရေတံခွန်",
        "Kan Thar Yar Lake": "ကန်သာယာကန်",
        "Thanlwin River": "သံလွင်မြစ်",
        "Salween River": "သံလွင်မြစ်",
        "Kayin State Cultural Museum":
            "ကရင်ပြည်နယ်ယဉ်ကျေးမှုပြတိုက်",
        "Zwegabin United FC": "ဇွဲကပင်ယူနိုက်တက်အက်ဖ်စီ",
        "Myanmar National League": "မြန်မာအမျိုးသားလိဂ်",
        "Hpapun": "ဖာပွန်",
        "Myawaddy": "မြဝတီ",
        "Hlaingbwe": "လှိုင်းဘွဲ့",
        "Thandaunggyi": "သံတောင်ကြီး",
        "Kawkareik": "ကော့ကရိတ်",
        "Sgaw Karen": "စကောကရင်",
        "Pwo Karen": "ပိုးကရင်",
        "Lumbini Garden": "လုမ္ဗိနီဥယျာဉ်",
        "King Mandu": "မဏ္ဍုဖားမင်းကြီး",
        "limestone caves": "ထုံးကျောက်ဂူများ",
        "tropical monsoon climate":
            "အပူပိုင်းမုတ်သုံရာသီဥတု",
        "dragon king": "နဂါးမင်း",
        "frog king": "ဖားမင်း",
        "vomit frog": "ဖားအန်",
        "capital city": "မြို့တော်",
        "largest city": "အကြီးဆုံးမြို့",
        "fifth largest city": "ပဉ္စမအကြီးဆုံးမြို့",
        "Hpa-An University": "ဘားအံတက္ကသိုလ်",
        "Hpa-An General Hospital": "ဘားအံပြည်သူ့ဆေးရုံကြီး",
        "1,100 millimetres": "တစ်ထောင့်တစ်ရာ မီလီမီတာ",
        "30 centimetres": "သုံးဆယ် စင်တီမီတာ",
        "2014 census": "နှစ်ထောင့်ဆယ့်လေး သန်းခေါင်စာရင်း",
        "ဘားအံ မြို့": "ဘားအံမြို့",
        "ဘားအံ ခရိုင်": "ဘားအံခရိုင်",
        "ကရင် ပြည်နယ်": "ကရင်ပြည်နယ်",
        "ဆဒ္ဒန် ဂူ": "ဆဒ္ဒန်ဂူ",
        "စဒ္ဒန်ဂူ": "ဆဒ္ဒန်ဂူ",
        "ကော့ဂွန် ဂူ": "ကော့ဂွန်းဂူ",
        "ကျောက် ကလပ် စေတီ": "ကျောက်ကလပ်စေတီ",
        "သံလွင် မြစ်": "သံလွင်မြစ်",
        "ဘားအံမြိုး": "ဘားအံမြို့",
        "ထုံးကျောက် ဂူ": "ထုံးကျောက်ဂူ",
        "လုဗ္ဗနိ ဥယျာဉ်": "လုမ္ဗိနီဥယျာဉ်",
        "ဘုရင့်ညီနောင် ဂူ": "ဘုရင့်ညီနောင်ဂူ",
        "လင်းနို့ ဂူ": "လင်းနို့ဂူ",
    }
    for given, spoken in cases.items():
        result = normalize(given)
        assert result.voice == spoken, (given, result.voice)
        assert result.screen == given, (given, result.screen)
    # Guards: correct forms and earlier rounds intact.
    assert normalize("ဘားအံမြို့").voice == "ဘားအံမြို့"
    assert normalize("ဆဒ္ဒန်ဂူ").voice == "ဆဒ္ဒန်ဂူ"
    assert normalize("ကလောမြို့").voice == "ကလောမြို့"
    assert normalize("မီးရှော်တိုင်ပွဲ").voice == "မီးရှော်တိုင်ပွဲ"
    assert normalize("Pyin U Lwin").voice == "ပြင်ဦးလွင်"
    assert normalize("ပထမဆုံး").voice == "ပထမဆုံး"


def test_mawlamyine_labels_and_variants():
    # Round 57: Mawlamyine / မော်လမြိုင် labels and
    # split compounds (Burmese + English Wikipedia,
    # CC BY-SA). Voice only; screen unchanged.
    cases = {
        "Mawlamyaing": "မော်လမြိုင်",
        "Moulmein": "မော်လမြိုင်",
        "old Moulmein pagoda": "မော်လမြိုင်ဘုရားဟောင်း",
        "Mawlamyine District": "မော်လမြိုင်ခရိုင်",
        "Mawlamyine Township": "မော်လမြိုင်မြို့နယ်",
        "Mawlamyine University": "မော်လမြိုင်တက္ကသိုလ်",
        "fourth-largest city": "စတုတ္ထအကြီးဆုံးမြို့",
        "fourth largest city": "စတုတ္ထအကြီးဆုံးမြို့",
        "Myanmar's fourth-largest city":
            "မြန်မာနိုင်ငံရဲ့ စတုတ္ထအကြီးဆုံးမြို့",
        "first capital of British Burma":
            "ဗြိတိသျှမြန်မာနိုင်ငံရဲ့ ပထမဆုံးမြို့တော်",
        "British Burma": "ဗြိတိသျှမြန်မာနိုင်ငံ",
        "Thanlwin Bridge": "သံလွင်တံတား",
        "Bogyoke Aung San Bridge":
            "ဗိုလ်ချုပ်အောင်ဆန်းတံတား",
        "Bilu Kyun": "ဘီလူးကျွန်း",
        "Bilu Island": "ဘီလူးကျွန်း",
        "Shampoo Island": "ခေါင်းဆေးကျွန်း",
        "Gaungse Kyun": "ခေါင်းဆေးကျွန်း",
        "Kyaikthanlan Pagoda": "ကျိုက်သလ္လံစေတီ",
        "Kyaik Than Lan": "ကျိုက်သလ္လံ",
        "Uzina Pagoda": "ဦးဇိနဘုရား",
        "U-zina Pagoda": "ဦးဇိနဘုရား",
        "Mahar Myat Muni Pagoda": "မဟာမြတ်မုနိဘုရား",
        "Pa-Auk Forest Monastery": "ဖားအောက်တောရ",
        "Win Sein Tawya": "ဝင်းစိန်တောရ",
        "Mottama": "မုတ္တမ",
        "Gulf of Martaban": "မုတ္တမပင်လယ်ကွေ့",
        "Hanthawaddy kingdom": "ဟံသာဝတီနိုင်ငံ",
        "Wareru": "ဝါရီရူ",
        "Rudyard Kipling": "ရပ်ဒယတ် ကစ်ပလင်",
        "George Orwell": "ဂျော့ချ် အော်ဝဲလ်",
        "Cathedral of the Holy Family":
            "မိသားစုသန့်ရှင်းရာ ကက်သီဒရယ် ဘုရားရှိခိုးကျောင်း",
        "Mon State Cultural Museum":
            "မွန်ပြည်နယ်ယဉ်ကျေးမှုပြတိုက်",
        "road and rail bridge":
            "ကားလမ်းနဲ့ မီးရထားလမ်း တံတား",
        "longest road and rail bridge in Myanmar":
            "မြန်မာနိုင်ငံရဲ့ အရှည်ဆုံး ကားလမ်းနဲ့ မီးရထားလမ်း တံတား",
        "hair relic": "ဆံတော်",
        "tooth relic": "စွယ်တော်",
        "southeast of Yangon": "ရန်ကုန်ရဲ့ အရှေ့တောင်ဘက်",
        "မော်လမြိုင် မြို့": "မော်လမြိုင်မြို့",
        "မော်လမြိုင် ခရိုင်": "မော်လမြိုင်ခရိုင်",
        "မွန် ပြည်နယ်": "မွန်ပြည်နယ်",
        "ကျိုက်သလ္လံ စေတီ": "ကျိုက်သလ္လံစေတီ",
        "သံလွင် တံတား": "သံလွင်တံတား",
        "ဘီလူး ကျွန်း": "ဘီလူးကျွန်း",
        "ခေါင်းဆေး ကျွန်း": "ခေါင်းဆေးကျွန်း",
        "ဦးဇိန ဘုရား": "ဦးဇိနဘုရား",
        "ဖားအောက် တောရ": "ဖားအောက်တောရ",
        "မုတ္တမ မြို့": "မုတ္တမမြို့",
        "မော်လမြိုင်မြိုး": "မော်လမြိုင်မြို့",
    }
    for given, spoken in cases.items():
        result = normalize(given)
        assert result.voice == spoken, (given, result.voice)
        assert result.screen == given, (given, result.screen)
    # Guards: correct forms and earlier rounds intact.
    assert normalize("မော်လမြိုင်မြို့").voice == "မော်လမြိုင်မြို့"
    assert normalize("ကျိုက်သလ္လံစေတီတော်").voice == \
        "ကျိုက်သလ္လံစေတီတော်"
    assert normalize("ဘားအံမြို့").voice == "ဘားအံမြို့"
    assert normalize("ဆဒ္ဒန်ဂူ").voice == "ဆဒ္ဒန်ဂူ"
    assert normalize("မီးရှော်တိုင်ပွဲ").voice == "မီးရှော်တိုင်ပွဲ"
    assert normalize("Pyin U Lwin").voice == "ပြင်ဦးလွင်"
    assert normalize("ပထမဆုံး").voice == "ပထမဆုံး"


def test_myeik_labels_and_variants():
    # Round 58: Myeik / မြိတ်မြို့ + မြိတ်ကျွန်းစု
    # labels and split compounds (Burmese +
    # English Wikipedia, CC BY-SA). Voice only;
    # screen unchanged.
    cases = {
        "Myeik": "မြိတ်",
        "Mergui": "မြိတ်",
        "Mergui Archipelago": "မြိတ်ကျွန်းစု",
        "Myeik Archipelago": "မြိတ်ကျွန်းစု",
        "Myeik Kyunzu": "မြိတ်ကျွန်းစု",
        "Pashu Islands": "ပသျှူးကျွန်းစု",
        "Myeik District": "မြိတ်ခရိုင်",
        "Myeik Township": "မြိတ်မြို့နယ်",
        "Tanintharyi Region": "တနင်္သာရီတိုင်းဒေသကြီး",
        "largest city in Tanintharyi Region":
            "တနင်္သာရီတိုင်းဒေသကြီးရဲ့ အကြီးဆုံးမြို့",
        "southernmost part of the Pagan Kingdom":
            "ပုဂံခေတ်ရဲ့ တောင်ဘက်အစွန်ဆုံးအပိုင်း",
        "Pagan Kingdom": "ပုဂံခေတ်",
        "Myanmar Navy": "မြန်မာရေတပ်",
        "Tanintharyi Regional Command":
            "တနင်္သာရီတိုင်းစစ်ဌာနချုပ်",
        "Lampi Marine National Park":
            "လန်ပိအဏ္ဏဝါအမျိုးသားဥယျာဉ်",
        "Andaman Sea": "ကပ္ပလီပင်လယ်",
        "Malay Peninsula": "မလေးကျွန်းဆွယ်",
        "King Island": "ကတန်ကျွန်း",
        "Kadan Kyun": "ကတန်ကျွန်း",
        "Mali Kyun": "မလိကျွန်း",
        "Christie Island": "ခရစ္စတီးကျွန်း",
        "Lampi Island": "လန်ပိကျွန်း",
        "Princsep Island": "ပြင်စဘုကျွန်း",
        "Tenasserim Island": "တနင်္သာရီကျွန်း",
        "Thahtay Kyun": "သူဌေးကျွန်း",
        "Saint Matthew's Island": "ဇဒတ်ကြီးကျွန်း",
        "Zadetkyi": "ဇဒတ်ကြီးကျွန်း",
        "Kanmaw Kyun": "ကံမော်ကျွန်း",
        "Smart Island": "ပါလောပါတက်ကျွန်း",
        "Sea Gypsies": "ဆလုံလူမျိုး",
        "Moken": "မော်ကင်း",
        "Singkhon Pass": "ဆင်ခွန်းတောင်ကြား",
        "Maw-daung Pass": "မောတောင်တောင်ကြား",
        "Kawthaung": "ကော့သောင်း",
        "Bokpyin": "ဘုတ်ပြင်း",
        "whale sharks": "ဝေလငါးမန်းများ",
        "800 islands": "ရှစ်ရာ ကျွန်းများ",
        "မြိတ် မြို့": "မြိတ်မြို့",
        "မြိတ် ကျွန်းစု": "မြိတ်ကျွန်းစု",
        "တနင်္သာရီ တိုင်း": "တနင်္သာရီတိုင်း",
        "ကတန် ကျွန်း": "ကတန်ကျွန်း",
        "လန်ပိ ကျွန်း": "လန်ပိကျွန်း",
        "ပသျှူး ကျွန်းစု": "ပသျှူးကျွန်းစု",
        "ကပ္ပလီ ပင်လယ်": "ကပ္ပလီပင်လယ်",
        "ဆလုံ လူမျိုး": "ဆလုံလူမျိုး",
        "မြိတ်မြိုး": "မြိတ်မြို့",
        "ဘိတ် မြို့": "ဘိတ်မြို့",
    }
    for given, spoken in cases.items():
        result = normalize(given)
        assert result.voice == spoken, (given, result.voice)
        assert result.screen == given, (given, result.screen)
    # Guards: correct forms and earlier rounds intact.
    assert normalize("မြိတ်ကျွန်းစု").voice == "မြိတ်ကျွန်းစု"
    assert normalize("မော်လမြိုင်မြို့").voice == "မော်လမြိုင်မြို့"
    assert normalize("Bilu Island").voice == "ဘီလူးကျွန်း"
    assert normalize("Shampoo Island").voice == "ခေါင်းဆေးကျွန်း"
    assert normalize("ဘားအံမြို့").voice == "ဘားအံမြို့"
    assert normalize("Pyin U Lwin").voice == "ပြင်ဦးလွင်"
    assert normalize("floating islands").voice == "ကျွန်းမျောများ"
    assert normalize("ပထမဆုံး").voice == "ပထမဆုံး"


def test_kawthaung_labels_and_variants():
    # Round 59: Kawthaung / ကော့သောင်းမြို့ labels
    # and split compounds (Burmese + English
    # Wikipedia, CC BY-SA). Voice only; screen
    # unchanged.
    cases = {
        "Kawthaung": "ကော့သောင်း",
        "Kawthoung": "ကော့သောင်း",
        "Kawthaung District": "ကော့သောင်းခရိုင်",
        "Kawthaung Township": "ကော့သောင်းမြို့နယ်",
        "Kawthoung Golf Club": "ကော့သောင်းဂေါက်ကလပ်",
        "Kawthaunggese": "ကော့သောင်းသူ ကော့သောင်းသား",
        "Victoria Point": "ဝိတိုရိယပွိုင့်",
        "Queen Victoria": "ဝိတိုရိယဘုရင်မ",
        "Cape Bayin Naung": "ဘုရင့်နောင်အငူ",
        "Bayintnaung Point": "ဘုရင့်နောင်အငူ",
        "King Bayinnaung": "ဘုရင့်နောင်",
        "King Byint Naung": "ဘုရင့်နောင်",
        "Ranong": "ရနောင်း",
        "Pakchan River": "ပါချန်မြစ်",
        "Kraburi River": "ပါချန်မြစ်",
        "Maliwan": "မလိဝမ်း",
        "Maliwan Waterfall": "မလိဝမ်းရေတံခွန်",
        "Maliwan Hot Springs": "မလိဝမ်းရေပူစမ်း",
        "Bokepyin": "ဘုတ်ပြင်း",
        "Bokepyin Township": "ဘုတ်ပြင်းမြို့နယ်",
        "southernmost part of Myanmar":
            "မြန်မာနိုင်ငံရဲ့ တောင်ဘက်အစွန်ဆုံးအပိုင်း",
        "southernmost town": "တောင်ဘက်အစွန်ဆုံးမြို့",
        "border town": "နယ်စပ်မြို့",
        "seven official border trade posts":
            "တရားဝင် နယ်စပ်ကုန်သွယ်ရေးစခန်း ခုနစ်ခု",
        "temporary border pass":
            "ယာယီ နယ်စပ်ဖြတ်သန်းခွင့်ကတ်",
        "First Anglo-Burmese War":
            "ပထမ အင်္ဂလိပ်မြန်မာ စစ်ပွဲ",
        "British rule in Burma":
            "မြန်မာနိုင်ငံကို ဗြိတိသျှအုပ်ချုပ်စဉ်ကာလ",
        "Ko Song": "ကော့စွန်း",
        "Andaman Club Resort": "အန်ဒမန်ကလပ်ရီဇော့",
        "Pyi Daw Aye Pagoda": "ပြည်တော်အေးစေတီ",
        "Pa Lone Tone Tone Beach": "ပလုံးတုံးတုံးကမ်းခြေ",
        "555 Hill": "ငါးသုံးလုံးတောင်",
        "1199 Mountain": "တစ်ထောင့်တစ်ရာကိုးဆယ့်ကိုးတောင်",
        "Clock Tower": "နာရီစင်",
        "visa renewal": "ဗီဇာသက်တမ်းတိုးခြင်း",
        "oil palm": "ဆီအုန်း",
        "betel nut": "ကွမ်းသီး",
        "cashew nut": "သီဟိုဠ်စေ့",
        "tin mining": "ခဲမဖြူတူးဖော်ရေး",
        "coal-fired power plant":
            "ကျောက်မီးသွေးသုံး လျှပ်စစ်ဓာတ်အားပေးစက်ရုံ",
        "28 hp": "နှစ်ဆယ့်ရှစ် မြင်းကောင်ရေ",
        "8 megawatt": "ရှစ် မီဂါဝပ်",
        "rubber": "ရော်ဘာ",
        "coconut palm": "အုန်းပင်",
        "ကော့သောင်း မြို့": "ကော့သောင်းမြို့",
        "ကော့သောင်း ခရိုင်": "ကော့သောင်းခရိုင်",
        "ဝိတိုရိယ ပွိုင့်": "ဝိတိုရိယပွိုင့်",
        "ဘုရင့်နောင် အငူ": "ဘုရင့်နောင်အငူ",
        "ဘုရင်နောင် အငူ": "ဘုရင့်နောင်အငူ",
        "ပါချန် မြစ်": "ပါချန်မြစ်",
        "ရနောင်း မြို့": "ရနောင်းမြို့",
        "ပြည်တော်အေး စေတီ": "ပြည်တော်အေးစေတီ",
        "မွေတော် ကျွန်း": "မွေတော်ကျွန်း",
        "ဗောင်းနင်း ကျွန်း": "ဗောင်းနင်းကျွန်း",
        "ပလုံးတုံးတုံး ကျေးရွာ": "ပလုံးတုံးတုံးကျေးရွာ",
        "ကော့သောင်းမြိုး": "ကော့သောင်းမြို့",
    }
    for given, spoken in cases.items():
        result = normalize(given)
        assert result.voice == spoken, (given, result.voice)
        assert result.screen == given, (given, result.screen)
    # Guards: correct forms and earlier rounds intact.
    assert normalize("ကော့သောင်းမြို့").voice == "ကော့သောင်းမြို့"
    assert normalize("Mount Victoria").voice == "နတ်မတောင်"
    assert normalize("Mergui Archipelago").voice == "မြိတ်ကျွန်းစု"
    assert normalize("မြိတ်မြို့").voice == "မြိတ်မြို့"
    assert normalize("floating islands").voice == "ကျွန်းမျောများ"
    assert normalize("fried coconut shavings").voice == "အုန်းဆံကြော်"
    assert normalize("coconut").voice == "coconut"
    assert normalize("ပထမဆုံး").voice == "ပထမဆုံး"


def test_dawei_labels_and_variants():
    # Round 60: Dawei / ထားဝယ်မြို့ labels and split
    # compounds (Burmese + English Wikipedia, CC BY-SA).
    # Voice only; screen unchanged. Tavoy is the old
    # English name of the same ထားဝယ်.
    cases = {
        "Dawei": "ထားဝယ်",
        "Tavoy": "ထားဝယ်",
        "Dawei District": "ထားဝယ်ခရိုင်",
        "Dawei Township": "ထားဝယ်မြို့နယ်",
        "Dawei River": "ထားဝယ်မြစ်",
        "Dawei River estuary": "ထားဝယ်မြစ်ဝ",
        "Dawei Airport": "ထားဝယ်လေဆိပ်",
        "Dawei Railway Station": "ထားဝယ်ဘူတာ",
        "southernmost station": "တောင်ဘက်အစွန်ဆုံး ဘူတာ",
        "Tenasserim Division": "တနင်္သာရီတိုင်း",
        "Tenasserim coast": "တနင်္သာရီကမ်းရိုးတန်း",
        "capital of the Tanintharyi Region":
            "တနင်္သာရီတိုင်းဒေသကြီးရဲ့ မြို့တော်",
        "Dawei Special Economic Zone":
            "ထားဝယ်အထူးစီးပွားရေးဇုန်",
        "deep-sea port": "ရေနက်ဆိပ်ကမ်း",
        "deep water port": "ရေနက်ဆိပ်ကမ်း",
        "industrial estate": "စက်မှုဇုန်",
        "gas pipeline": "ဓာတ်ငွေ့ပိုက်လိုင်း",
        "Kanchanaburi Province": "ကန်ချနဘူရီပြည်နယ်",
        "Maungmagan Beach": "မောင်းမကန်ကမ်းခြေ",
        "Maungmagan Hot Springs": "မောင်းမကန်ရေပူစမ်း",
        "Pe Hot Springs": "ပဲရေပူစမ်း",
        "Shwe Taung Sar Pagoda": "ရွှေတောင်စားစေတီတော်",
        "Paradise Beach": "ပရဒိသုကမ်းခြေ",
        "Sin Htauk Beach": "ဆင်ထောင့်ကမ်းခြေ",
        "Thayet Chaung Waterfall": "သရက်ချောင်းရေတံခွန်",
        "Sagara City": "သာဂရမြို့ဟောင်း",
        "Sargara Ancient City": "သာဂရမြို့ဟောင်း",
        "Dawei people": "ထားဝယ်လူမျိုး",
        "Tavoyan dialect": "ထားဝယ်ဒေသိယစကား",
        "Dawegian": "ထားဝယ်သူ ထားဝယ်သား",
        "Dawei longyis": "ထားဝယ်လုံချည်များ",
        "Dawei University": "ထားဝယ်တက္ကသိုလ်",
        "Dawei Education College": "ထားဝယ်ပညာရေးကောလိပ်",
        "Sukhothai Kingdom": "ဆူခိုထိုင်းနိုင်ငံ",
        "Ayutthaya Kingdom": "အယုဒ္ဓယနိုင်ငံ",
        "Toungoo Kingdom": "တောင်ငူနိုင်ငံ",
        "monsoon season": "မုတ်သုံရာသီ",
        "dry season": "ခြောက်သွေ့ရာသီ",
        "wet season": "မိုးရာသီ",
        "dried fish": "ငါးခြောက်",
        "betel nuts": "ကွမ်းသီးများ",
        "cashew nuts": "သီဟိုဠ်စေ့များ",
        "mangosteen": "မင်းဂွတ်သီး",
        "durian": "ဒူးရင်းသီး",
        "teakwood": "ကျွန်းသစ်",
        "SEZ": "အထူးစီးပွားရေးဇုန်",
        "135 officially recognized ethnic groups":
            "တစ်ရာသုံးဆယ့်ငါး တရားဝင် အသိအမှတ်ပြုထားတဲ့ တိုင်းရင်းသားလူမျိုးများ",
        "ထားဝယ် မြို့": "ထားဝယ်မြို့",
        "ထားဝယ် ခရိုင်": "ထားဝယ်ခရိုင်",
        "ထားဝယ် မြစ်": "ထားဝယ်မြစ်",
        "ထားဝယ် လူမျိုး": "ထားဝယ်လူမျိုး",
        "ထားဝယ် ပိုးလုံချည်": "ထားဝယ်ပိုးလုံချည်",
        "သာဂရ မြို့ဟောင်း": "သာဂရမြို့ဟောင်း",
        "ရှင် ကိုးရှင်": "ရှင်ကိုးရှင်",
        "မောင်းမကန် ကမ်းခြေ": "မောင်းမကန်ကမ်းခြေ",
        "ရွှေတောင်စား စေတီတော်": "ရွှေတောင်စားစေတီတော်",
        "ထားဝယ်မြိုး": "ထားဝယ်မြို့",
        "ဥဩ အော်သည်": "ဥဩအော်သည်",
    }
    for given, spoken in cases.items():
        result = normalize(given)
        assert result.voice == spoken, (given, result.voice)
        assert result.screen == given, (given, result.screen)
    # Guards: correct forms and earlier rounds intact.
    assert normalize("ထားဝယ်မြို့").voice == "ထားဝယ်မြို့"
    assert normalize("Dawei longyi").voice == "ထားဝယ်လုံချည်"
    assert normalize("Dawei mohinga").voice == "ထားဝယ်မုန့်ဟင်းခါး"
    assert normalize("Kawthaung").voice == "ကော့သောင်း"
    assert normalize("Victoria Point").voice == "ဝိတိုရိယပွိုင့်"
    assert normalize("floating islands").voice == "ကျွန်းမျောများ"
    assert normalize("coconut").voice == "coconut"
    assert normalize("ပထမဆုံး").voice == "ပထမဆုံး"

def test_pathein_labels_and_variants():
    # Round 61: Pathein / ပုသိမ်မြို့ labels and split
    # compounds (Burmese + English Wikipedia, CC BY-SA).
    # Voice only; screen unchanged. Bassein is the old
    # English name of the same ပုသိမ်; "Mon kingdoms"
    # is မွန်, never Monday.
    cases = {
        "Pathein": "ပုသိမ်",
        "Bassein": "ပုသိမ်",
        "Pathein District": "ပုသိမ်ခရိုင်",
        "Pathein Township": "ပုသိမ်မြို့နယ်",
        "Pathein River": "ပုသိမ်မြစ်",
        "Ngawan River": "ငဝန်မြစ်",
        "Pathein Airport": "ပုသိမ်လေဆိပ်",
        "Pathein University": "ပုသိမ်တက္ကသိုလ်",
        "Pathein Education College": "ပုသိမ်ပညာရေးကောလိပ်",
        "Computer University (Pathein)":
            "ပုသိမ်ကွန်ပျူတာတက္ကသိုလ်",
        "Technological University (Pathein)":
            "ပုသိမ်နည်းပညာတက္ကသိုလ်",
        "Pathein Cultural Museum": "ပုသိမ်ယဉ်ကျေးမှုပြတိုက်",
        "Pathein General Hospital": "ပုသိမ်ပြည်သူ့ဆေးရုံကြီး",
        "Pathein Bridge No.2": "ပုသိမ်တံတား အမှတ် နှစ်",
        "Pathein Industrial Zone": "ပုသိမ်စက်မှုဇုန်",
        "Pathein hti": "ပုသိမ်ထီး",
        "Pathein halawa": "ပုသိမ်ဟာလဝါ",
        "capital of the Ayeyarwady Region":
            "ဧရာဝတီတိုင်းဒေသကြီးရဲ့ မြို့တော်",
        "Ayeyarwady Region": "ဧရာဝတီတိုင်းဒေသကြီး",
        "Irrawaddy Division": "ဧရာဝတီတိုင်း",
        "Ayeyarwady River delta": "ဧရာဝတီမြစ်ဝကျွန်းပေါ်",
        "Shwemokhtaw Pagoda": "ရွှေမုဋ္ဌောဘုရား",
        "Tagaung Mingala Pagoda": "တကောင်းမင်္ဂလာစေတီ",
        "Phaung Daw U Pagoda": "ဖောင်တော်ဦး စေတီတော်",
        "St Peter's Cathedral": "စိန့်ပီတာကက်သီဒရယ်",
        "Ngwesaung Beach": "ငွေဆောင်ကမ်းခြေ",
        "Chaungtha Beach": "ချောင်းသာကမ်းခြေ",
        "Diamond Island": "စိန်ကျွန်း",
        "Ayar Stadium": "ဧရာအားကစားကွင်း",
        "6,000-seat": "ခြောက်ထောင် ဆံ့",
        "Ayeyawady United": "ဧရာဝတီယူနိုက်တက်",
        "Mon kingdoms": "မွန်နိုင်ငံများ",
        "Hanthawaddy kingdom": "ဟံသာဝတီနိုင်ငံ",
        "Bagan Empire": "ပုဂံ အင်ပါယာ",
        "British colonial period": "ဗြိတိသျှကိုလိုနီခေတ်",
        "Kalyani inscriptions": "ကလျာဏီကျောက်စာ",
        "Kusimanagara": "ကုသိမနဂရ",
        "Thinsawanargara": "သဉ္စဝနာဂရ",
        "Sri Dhammasoka": "သီရိဓမ္မာသောက",
        "Parakramabahu I": "ပထမ ပရက္ကမဗာဟု",
        "Kingdom of Polonnaruwa": "ပိုလောန္နရူဝနိုင်ငံ",
        "Sithu II": "ဒုတိယ စည်သူ",
        "Anawrahta": "အနော်ရထာ",
        "Lower Burma": "မြန်မာပြည်အောက်ပိုင်း",
        "Arakan Mountains": "ရခိုင်ရိုးမ",
        "delta port": "မြစ်ဝကျွန်းပေါ်ဆိပ်ကမ်း",
        "deepwater port": "ရေနက်ဆိပ်ကမ်း",
        "Buddhist temples": "ဗုဒ္ဓဘာသာဘုရားကျောင်းများ",
        "urban wards": "မြို့ပြရပ်ကွက်များ",
        "rice mills": "ဆန်စက်များ",
        "umbrella workshops": "ထီးအလုပ်ရုံများ",
        "handmade parasols": "လက်လုပ်ပန်းထီးများ",
        "sawmills": "သစ်စက်များ",
        "pottery": "အိုးလုပ်ငန်း",
        "salt production": "ဆားထုတ်လုပ်မှု",
        "offshore reef": "ကမ်းလွန်သန္တာကျောက်တန်း",
        "turtle breeding ground": "လိပ်ဥချသားပေါက်ရာနေရာ",
        "sesames": "နှမ်း",
        "groundnuts": "မြေပဲများ",
        "jute": "ဂုန်လျှော်",
        "maize": "ပြောင်း",
        "pulses": "ပဲမျိုးစုံ",
        "tobacco": "ဆေးရွက်ကြီး",
        "chilies": "ငရုတ်သီးများ",
        "banana": "ငှက်ပျောသီး",
        "tamarind": "မန်ကျည်းသီး",
        "Letpadan": "လက်ပံတန်း",
        "Hainggyikyun": "ဟိုင်းကြီးကျွန်း",
        "Danubyu": "ဓနုဖြူ",
        "Pyithu Hluttaw": "ပြည်သူ့လွှတ်တော်",
        "by-election": "ကြားဖြတ်ရွေးကောက်ပွဲ",
        "Chief Justice": "တရားသူကြီးချုပ်",
        "Supreme Court": "တရားလွှတ်တော်ချုပ်",
        "Ba U": "ဘဦး",
        "Thein Sein": "သိန်းစိန်",
        "Win Myint": "ဝင်းမြင့်",
        "ပုသိမ် မြို့": "ပုသိမ်မြို့",
        "ပုသိမ် ခရိုင်": "ပုသိမ်ခရိုင်",
        "ပုသိမ် မြစ်": "ပုသိမ်မြစ်",
        "ပုသိမ် ထီး": "ပုသိမ်ထီး",
        "ပုသိမ် ဟာလဝါ": "ပုသိမ်ဟာလဝါ",
        "ဧရာဝတီ တိုင်းဒေသကြီး": "ဧရာဝတီတိုင်းဒေသကြီး",
        "ငဝန် မြစ်": "ငဝန်မြစ်",
        "ရွှေမုဋ္ဌော ဘုရား": "ရွှေမုဋ္ဌောဘုရား",
        "ချောင်းသာ ကမ်းခြေ": "ချောင်းသာကမ်းခြေ",
        "ငွေဆောင် ကမ်းခြေ": "ငွေဆောင်ကမ်းခြေ",
        "ကလျာဏီ ကျောက်စာ": "ကလျာဏီကျောက်စာ",
        "ဟံသာဝတီ နိုင်ငံ": "ဟံသာဝတီနိုင်ငံ",
        "ပုသိမ်မြိုး": "ပုသိမ်မြို့",
    }
    for given, spoken in cases.items():
        result = normalize(given)
        assert result.voice == spoken, (given, result.voice)
        assert result.screen == given, (given, result.screen)
    # Guards: bare Mon is Monday, bare sesame stays
    # Latin, earlier rounds intact.
    assert normalize("Mon").voice == "တနင်္လာနေ့"
    assert normalize("Mon State").voice == "မွန်ပြည်နယ်"
    assert normalize("sesame").voice == "sesame"
    assert normalize("banana stem").voice == "ငှက်ပျောအူ"
    assert normalize("banana leaves").voice == "ငှက်ပျောရွက်"
    assert normalize("Irrawaddy delta").voice == \
        "ဧရာဝတီ မြစ်ဝကျွန်းပေါ်"
    assert normalize("Dawei").voice == "ထားဝယ်"
    assert normalize("Tavoy").voice == "ထားဝယ်"
    assert normalize("Kawthaung").voice == "ကော့သောင်း"
    assert normalize("coconut").voice == "coconut"
    assert normalize("ပထမဆုံး").voice == "ပထမဆုံး"


def test_sittwe_labels_and_variants():
    # Round 62: Sittwe / စစ်တွေမြို့ labels and split
    # compounds (Burmese + English Wikipedia, CC BY-SA).
    # Voice only; screen unchanged. Akyab is the old
    # English name of the same စစ်တွေ; Arakan State/
    # Division the old names of ရခိုင်ပြည်နယ်. Density
    # commas (21,000/sq mi) speak as one number.
    cases = {
        "Sittwe": "စစ်တွေ",
        "Akyab": "စစ်တွေ",
        "capital of Rakhine State":
            "ရခိုင်ပြည်နယ်ရဲ့ မြို့တော်",
        "Rakhine State": "ရခိုင်ပြည်နယ်",
        "Arakan State": "ရခိုင်ပြည်နယ်",
        "Arakan Division": "ရခိုင်ပြည်နယ်",
        "Sittwe District": "စစ်တွေခရိုင်",
        "Sittwe Township": "စစ်တွေမြို့နယ်",
        "Sittwe University": "စစ်တွေတက္ကသိုလ်",
        "Computer University, Sittwe":
            "စစ်တွေကွန်ပျူတာတက္ကသိုလ်",
        "Technological University, Sittwe":
            "စစ်တွေနည်းပညာတက္ကသိုလ်",
        "Sittwe Airport": "စစ်တွေလေဆိပ်",
        "Sittwe Port": "စစ်တွေဆိပ်ကမ်း",
        "Port of Sittwe": "စစ်တွေဆိပ်ကမ်း",
        "Sittwe Beach": "စစ်တွေကမ်းခြေ",
        "Sittwe Island": "စစ်တွေကျွန်း",
        "Kaladan River": "ကုလားတန်မြစ်",
        "Kaladan project": "ကုလားတန်စီမံကိန်း",
        "Kaladan Multi-Modal Transit Transport Project":
            "ကုလားတန်ဘက်စုံသယ်ယူပို့ဆောင်ရေးစီမံကိန်း",
        "Mayu River": "မေယုမြစ်",
        "Lay Mro River": "လေးမြို့မြစ်",
        "Bay of Bengal": "ဘင်္ဂလားပင်လယ်အော်",
        "estuarial island": "မြစ်ဝကျွန်း",
        "administrative seat": "ရုံးစိုက်ရာမြို့",
        "Rakhine people": "ရခိုင်လူမျိုး",
        "Rakhine language": "ရခိုင်ဘာသာ",
        "Treaty of Yandabo": "ရန္တပိုစာချုပ်",
        "fishing village": "တံငါရွာ",
        "shrimp farming": "ပုစွန်မွေးမြူရေး",
        "ice plants": "ရေခဲစက်ရုံများ",
        "seafood exports": "ငါးပုစွန်ပို့ကုန်များ",
        "Shwe Min Gan Port": "ရွှေမင်းဂံဆိပ်ကမ်း",
        "Rakhine State Cultural Museum":
            "ရခိုင်ပြည်နယ်ယဉ်ကျေးမှုပြတိုက်",
        "Lawkananda Pagoda": "လောကနန္ဒာစေတီ",
        "Shwezedi Monastery": "ရွှေစေတီဘုန်းကြီးကျောင်း",
        "Ahkyaib-daw": "အံတော်ဓာတ်စေတီ",
        "lighthouse": "မီးပြတိုက်",
        "Saffron Revolution": "ရွှေဝါရောင်တော်လှန်ရေး",
        "Dhanyawadi Naval Base": "ဓညဝတီရေတပ်စခန်း",
        "Wai Thar Li Stadium": "ဝေသာလီအားကစားကွင်း",
        "Dhanyawaddy Stadium": "ဓညဝတီအားကစားကွင်း",
        "Rakhine United": "ရခိုင်ယူနိုက်တက်",
        "U Ottama": "ဦးဥတ္တမ",
        "annual rainfall": "နှစ်စဉ်မိုးရေချိန်",
        "humidity": "စိုထိုင်းဆ",
        "Kolkata": "ကိုလ်ကတ္တား",
        "Paletwa": "ပလက်ဝ",
        "Mizoram": "မီဇိုရမ်",
        "Kyaukphyu": "ကျောက်ဖြူ",
        "Manaung": "မာန်အောင်",
        "Kanbawza Bank": "ကမ္ဘောဇဘဏ်",
        "Yoma Bank": "ရိုးမဘဏ်",
        "Innwa Bank": "အင်းဝဘဏ်",
        "Myanmar Economic Bank": "မြန်မာ့စီးပွားရေးဘဏ်",
        "area codes": "ဧရိယာကုဒ်များ",
        "wards": "ရပ်ကွက်များ",
        "21,000/sq mi":
            "နှစ်သောင်းတစ်ထောင် တစ်စတုရန်းမိုင်လျှင်",
        "8,000/km2": "ရှစ်ထောင် တစ်စတုရန်းကီလိုမီတာလျှင်",
        "1 metre": "တစ် မီတာ",
        "1 meter": "တစ် မီတာ",
        "စစ်တွေ မြို့": "စစ်တွေမြို့",
        "စစ်တွေ ခရိုင်": "စစ်တွေခရိုင်",
        "စစ်တွေ မြို့နယ်": "စစ်တွေမြို့နယ်",
        "စစ်တွေ တက္ကသိုလ်": "စစ်တွေတက္ကသိုလ်",
        "ရခိုင် ပြည်နယ်": "ရခိုင်ပြည်နယ်",
        "ကုလားတန် မြစ်": "ကုလားတန်မြစ်",
        "ကစ္ဆပနဒီ မြစ်": "ကစ္ဆပနဒီမြစ်",
        "ဘင်္ဂလား ပင်လယ်အော်": "ဘင်္ဂလားပင်လယ်အော်",
        "ရွှေမင်းဂံ ဆိပ်ကမ်း": "ရွှေမင်းဂံဆိပ်ကမ်း",
        "လောကနန္ဒာ စေတီ": "လောကနန္ဒာစေတီ",
        "အံတော်ဓာတ် စေတီ": "အံတော်ဓာတ်စေတီ",
        "ပုဏ္ဏားကျွန်း မြို့နယ်": "ပုဏ္ဏားကျွန်းမြို့နယ်",
        "စစ်တွေမြိုး": "စစ်တွေမြို့",
    }
    for given, spoken in cases.items():
        result = normalize(given)
        assert result.voice == spoken, (given, result.voice)
        assert result.screen == given, (given, result.screen)
    # Guards: bare Point stays Latin, earlier rounds
    # intact, ပထမဆုံး continuous.
    assert normalize("Point").voice == "Point"
    assert normalize("Pathein").voice == "ပုသိမ်"
    assert normalize("Bassein").voice == "ပုသိမ်"
    assert normalize("Dawei").voice == "ထားဝယ်"
    assert normalize("Mon").voice == "တနင်္လာနေ့"
    assert normalize("100 km/day").voice == \
        "တစ်ရာ ကီလိုမီတာ တစ်နေ့လျှင်"
    assert normalize("ပထမဆုံး").voice == "ပထမဆုံး"


def test_monywa_labels_and_variants():
    # Round 63 (Burmese Wikipedia သမ္ဗုဒ္ဓေစေတီ /
    # မဟာဗောဓိတထောင် / ဖိုလ်ဝင်တောင် + English
    # Wikipedia Monywa / Thanboddhay Pagoda, CC BY-SA).
    cases = {
        "largest city in Sagaing Region":
            "စစ်ကိုင်းတိုင်းဒေသကြီးရဲ့ အကြီးဆုံးမြို့",
        "Sagaing Region": "စစ်ကိုင်းတိုင်းဒေသကြီး",
        "Monywa": "မုံရွာ",
        "Monywa District": "မုံရွာခရိုင်",
        "Monywa Township": "မုံရွာမြို့နယ်",
        "Monywa University": "မုံရွာတက္ကသိုလ်",
        "Monywa Airport": "မုံရွာလေဆိပ်",
        "Chindwin River": "ချင်းတွင်းမြစ်",
        "River Chindwin": "ချင်းတွင်းမြစ်",
        "eastern bank of the Chindwin River":
            "ချင်းတွင်းမြစ်ရဲ့ အရှေ့ဘက်ကမ်း",
        "Thanboddhay Pagoda": "သမ္ဗုဒ္ဓေစေတီ",
        "Sambuddhe Pagoda": "သမ္ဗုဒ္ဓေစေတီ",
        "Mohnyin Thanbuddhe": "မိုးညှင်းသမ္ဗုဒ္ဓေ",
        "Mohnyin Sayadaw": "မိုးညှင်းဆရာတော်",
        "Maha Bodhi Tahtaung": "မဟာဗောဓိတထောင်",
        "Bodhi Tataung": "ဗောဓိတထောင်",
        "Laykyun Sekkya": "လေးကျွန်းစကြာ",
        "standing Buddha": "ရပ်တော်မူဘုရား",
        "reclining Buddha": "လျောင်းတော်မူဘုရား",
        "Buddha images": "ဗုဒ္ဓဆင်းတုတော်များ",
        "Po Win Taung": "ဖိုလ်ဝင်တောင်",
        "Hpo Win Daung": "ဖိုလ်ဝင်တောင်",
        "sandstone caves": "သဲကျောက်လိုဏ်ဂူများ",
        "frescoes": "နံရံဆေးရေးပန်းချီများ",
        "Shwezigon Pagoda": "ရွှေစည်းခုံစေတီ",
        "hot semi-arid climate":
            "ပူပြင်းခြောက်သွေ့ရာသီဥတု",
        "palm sugar": "ထန်းလျက်",
        "Mon people": "မွန်လူမျိုး",
        "Mon language": "မွန်ဘာသာ",
        "Budalin": "ဘုတလင်",
        "Dabayin": "ဒီပဲယင်း",
        "Ye-U": "ရေဦး",
        "Kin-U": "ခင်ဦး",
        "Hkamti": "ခန္တီး",
        "Homalin": "ဟုမ္မလင်း",
        "မုံရွာ မြို့": "မုံရွာမြို့",
        "မုံရွာ ခရိုင်": "မုံရွာခရိုင်",
        "ချင်းတွင်း မြစ်": "ချင်းတွင်းမြစ်",
        "သမ္ဗုဒ္ဓေ စေတီ": "သမ္ဗုဒ္ဓေစေတီ",
        "မိုးညှင်း ဆရာတော်": "မိုးညှင်းဆရာတော်",
        "မဟာဗောဓိ တထောင်": "မဟာဗောဓိတထောင်",
        "ဖိုလ်ဝင် တောင်": "ဖိုလ်ဝင်တောင်",
        "မုံရွာမြိုး": "မုံရွာမြို့",
    }
    for given, spoken in cases.items():
        result = normalize(given)
        assert result.voice == spoken, (given, result.voice)
        assert result.screen == given, (given, result.screen)
    # Guards: bare Mon stays Monday, generic orange /
    # images stay Latin, earlier rounds intact.
    assert normalize("Mon").voice == "တနင်္လာနေ့"
    assert normalize("orange").voice == "orange"
    assert normalize("images").voice == "images"
    assert normalize("Sittwe").voice == "စစ်တွေ"
    assert normalize("Mawlamyine").voice == "မော်လမြိုင်"
    assert normalize("ပထမဆုံး").voice == "ပထမဆုံး"



def test_myitkyina_labels_and_variants():
    # Round 64 (Burmese Wikipedia မြစ်ကြီးနားမြို့ /
    # မြစ်ဆုံဒေသ + English Wikipedia Myitkyina /
    # Myitsone Dam, CC BY-SA). Mali Hka is မလိခ and
    # N'mai Hka is မေခ; they must not be swapped.
    cases = {
        "Myitkyina": "မြစ်ကြီးနား",
        "capital city of Kachin State":
            "ကချင်ပြည်နယ်ရဲ့ မြို့တော်",
        "capital of Kachin State":
            "ကချင်ပြည်နယ်ရဲ့ မြို့တော်",
        "Kachin State": "ကချင်ပြည်နယ်",
        "Myitkyina District": "မြစ်ကြီးနားခရိုင်",
        "Myitkyina Township": "မြစ်ကြီးနားမြို့နယ်",
        "Myitkyina Airport": "မြစ်ကြီးနားလေဆိပ်",
        "Myitkyina University": "မြစ်ကြီးနားတက္ကသိုလ်",
        "Computer University, Myitkyina":
            "မြစ်ကြီးနားကွန်ပျူတာတက္ကသိုလ်",
        "Myitsone": "မြစ်ဆုံ",
        "Myit-son": "မြစ်ဆုံ",
        "Myitsone Dam": "မြစ်ဆုံတာတမံ",
        "Mali River": "မလိခမြစ်",
        "N'mai River": "မေခမြစ်",
        "Mali Hka": "မလိခမြစ်",
        "N'mai Hka": "မေခမြစ်",
        "Ledo Road": "လီဒိုလမ်းမကြီး",
        "northernmost river port":
            "မြောက်ဘက်အကျဆုံး မြစ်ဆိပ်ကမ်း",
        "railway terminus": "မီးရထားလမ်းဆုံး",
        "near the big river": "မြစ်ကြီးအနီး",
        "Kachin people": "ကချင်လူမျိုး",
        "Kachin language": "ကချင်ဘာသာ",
        "Jinghpaw": "ဂျိန်းဖော",
        "Waingmaw": "ဝိုင်းမော်",
        "Bhamo": "ဗန်းမော်",
        "Hpakant": "ဖားကန့်",
        "Mogaung": "မိုးကောင်း",
        "Sumprabum": "ဆွမ်ပရာဘွမ်",
        "Tanai": "တနိုင်း",
        "Chipwi": "ချီဖွေ",
        "Laiza": "လိုင်ဇာ",
        "Lashio": "လားရှိုး",
        "amber": "ပယင်း",
        "Battle of Myitkyina": "မြစ်ကြီးနားတိုက်ပွဲ",
        "World War II": "ဒုတိယကမ္ဘာစစ်",
        "World War I": "ပထမကမ္ဘာစစ်",
        "မြစ်ကြီးနား မြို့": "မြစ်ကြီးနားမြို့",
        "မြစ်ကြီးနား ခရိုင်": "မြစ်ကြီးနားခရိုင်",
        "ကချင် လူမျိုး": "ကချင်လူမျိုး",
        "မေခ မြစ်": "မေခမြစ်",
        "မလိခ မြစ်": "မလိခမြစ်",
        "မြစ်ဆုံ ဒေသ": "မြစ်ဆုံဒေသ",
        "လီဒို လမ်းမကြီး": "လီဒိုလမ်းမကြီး",
        "မြစ်ကြီးနားမြိုး": "မြစ်ကြီးနားမြို့",
    }
    for given, spoken in cases.items():
        result = normalize(given)
        assert result.voice == spoken, (given, result.voice)
        assert result.screen == given, (given, result.screen)
    # Guards: roman numerals after other labels and
    # earlier rounds stay intact.
    assert normalize("Chapter IV").voice == "အခန်း လေး"
    assert normalize("Monywa").voice == "မုံရွာ"
    assert normalize("Mohnyin Sayadaw").voice == \
        "မိုးညှင်းဆရာတော်"
    assert normalize("Mon").voice == "တနင်္လာနေ့"
    assert normalize("ပထမဆုံး").voice == "ပထမဆုံး"



def test_hakha_labels_and_variants():
    # Round 65 (Burmese Wikipedia ဟားခါးမြို့ /
    # ချင်းပြည်နယ် + English Wikipedia Hakha,
    # CC BY-SA). Rung Tlang is ရွန်းတောင် in the
    # Burmese source; bare Chin stays Latin.
    cases = {
        "Hakha": "ဟားခါး",
        "Haka": "ဟားခါး",
        "Halkha": "ဟားခါး",
        "capital of Chin State":
            "ချင်းပြည်နယ်ရဲ့ မြို့တော်",
        "largest city in Chin State":
            "ချင်းပြည်နယ်ရဲ့ အကြီးဆုံးမြို့",
        "Chin State": "ချင်းပြည်နယ်",
        "Hakha District": "ဟားခါးခရိုင်",
        "Hakha Township": "ဟားခါးမြို့နယ်",
        "Hakha University": "ဟားခါးတက္ကသိုလ်",
        "Hakha Educational College":
            "ဟားခါးပညာရေးကောလိပ်",
        "Chin Christian University":
            "ချင်းခရစ်ယာန်တက္ကသိုလ်",
        "Government Technical Institute, Hakha":
            "ဟားခါးအစိုးရစက်မှုလက်မှုသိပ္ပံ",
        "Rung Tlang": "ရွန်းတောင်",
        "Mt. Rung": "ရွန်းတောင်",
        "Chin Hills": "ချင်းတောင်တန်း",
        "Chin Special Division": "ချင်းဝိသေသတိုင်း",
        "Chin people": "ချင်းလူမျိုး",
        "Chin language": "ချင်းဘာသာ",
        "Hakha Chin": "ဟားခါးချင်းဘာသာ",
        "Lai ethnic group": "လိုင်မီးလူမျိုး",
        "Falam": "ဖလမ်း",
        "Matupi": "မတူပီ",
        "Thantlang": "ထန်တလန်",
        "Tedim": "တီးတိန်",
        "Mindat": "မင်းတပ်",
        "Kanpetlet": "ကန်ပက်လက်",
        "Rih Lake": "ရိဒ်ရေကန်",
        "Kennedy Peak": "ကနေဒီတောင်",
        "terraced fields": "လှေကားထစ်စိုက်ခင်းများ",
        "Chin United": "ချင်းယူနိုက်တက်",
        "Gangaw": "ဂန့်ဂေါ",
        "Manipur": "မဏိပူရ",
        "Arakan Hills": "ရခိုင်တောင်တန်း",
        "ဟားခါး မြို့": "ဟားခါးမြို့",
        "ဟားခါး ခရိုင်": "ဟားခါးခရိုင်",
        "ချင်း ပြည်နယ်": "ချင်းပြည်နယ်",
        "ချင်း လူမျိုး": "ချင်းလူမျိုး",
        "ရွန်း တောင်": "ရွန်းတောင်",
        "ဖလမ်း မြို့": "ဖလမ်းမြို့",
        "ရိဒ် ရေကန်": "ရိဒ်ရေကန်",
        "ဟားခါးမြိုး": "ဟားခါးမြို့",
    }
    for given, spoken in cases.items():
        result = normalize(given)
        assert result.voice == spoken, (given, result.voice)
        assert result.screen == given, (given, result.screen)
    # Guards: bare Chin and earlier rounds intact.
    assert normalize("Chin").voice == "Chin"
    assert normalize("Myitkyina").voice == "မြစ်ကြီးနား"
    assert normalize("Monywa").voice == "မုံရွာ"
    assert normalize("Mon").voice == "တနင်္လာနေ့"
    assert normalize("ပထမဆုံး").voice == "ပထမဆုံး"



def test_loikaw_labels_and_variants():
    # Round 66 (Burmese Wikipedia လွိုင်ကော်မြို့နယ်
    # + English Wikipedia Loikaw / Kayah State,
    # CC BY-SA). Karenni State is the former name
    # of ကယားပြည်နယ်; Balu Chaung is ဘီလူးချောင်း.
    cases = {
        "Loikaw": "လွိုင်ကော်",
        "Loi-kaw": "လွိုင်ကော်",
        "Thiridaw": "သီရိဒေါ",
        "capital of Kayah State":
            "ကယားပြည်နယ်ရဲ့ မြို့တော်",
        "capital of Karenni State":
            "ကယားပြည်နယ်ရဲ့ မြို့တော်",
        "Kayah State": "ကယားပြည်နယ်",
        "Karenni State": "ကယားပြည်နယ်",
        "Loikaw District": "လွိုင်ကော်ခရိုင်",
        "Loikaw Township": "လွိုင်ကော်မြို့နယ်",
        "Shadaw Township": "ရှားတောမြို့နယ်",
        "Demoso": "ဒီမိုဆို",
        "Hpruso": "ဖရူဆို",
        "Bawlakhe": "ဘော်လခဲ",
        "Hpasawng": "ဖားဆောင်း",
        "Lawpita Dam": "လောပိတဆည်",
        "Lawpita Falls": "လောပိတရေတံခွန်",
        "Loilinlay": "လွိုင်လင်လေး",
        "Balu Chaung": "ဘီလူးချောင်း",
        "Baluchaung River": "ဘီလူးချောင်း",
        "Than Lwin River": "သံလွင်မြစ်",
        "Kayah people": "ကယားလူမျိုး",
        "Karenni language": "ကယားဘာသာ",
        "Kayan people": "ကယန်းလူမျိုး",
        "Pa-O people": "ပအိုဝ်းလူမျိုး",
        "Kandarawadi Palace": "ကန္ဒရဝတီဟော်နန်း",
        "Sawphya": "စော်ဘွား",
        "Kayah State Cultural Museum":
            "ကယားပြည်နယ်ယဉ်ကျေးမှုပြတိုက်",
        "Loikaw General Hospital":
            "လွိုင်ကော်ပြည်သူ့ဆေးရုံကြီး",
        "လွိုင်ကော် မြို့": "လွိုင်ကော်မြို့",
        "လွိုင်ကော် ခရိုင်": "လွိုင်ကော်ခရိုင်",
        "ကယား ပြည်နယ်": "ကယားပြည်နယ်",
        "ကယား လူမျိုး": "ကယားလူမျိုး",
        "လောပိတ ဆည်": "လောပိတဆည်",
        "ဘီလူး ချောင်း": "ဘီလူးချောင်း",
        "လွယ်ကော်": "လွိုင်ကော်",
        "လွိုင်ကော်မြိုး": "လွိုင်ကော်မြို့",
    }
    for given, spoken in cases.items():
        result = normalize(given)
        assert result.voice == spoken, (given, result.voice)
        assert result.screen == given, (given, result.screen)
    # Guards: earlier rounds intact.
    assert normalize("Hakha").voice == "ဟားခါး"
    assert normalize("Chin").voice == "Chin"
    assert normalize("Myitkyina").voice == "မြစ်ကြီးနား"
    assert normalize("Salween River").voice == "သံလွင်မြစ်"
    assert normalize("ပထမဆုံး").voice == "ပထမဆုံး"

def test_taunggyi_labels_and_variants():
    # Round 67 (Burmese Wikipedia တောင်ကြီးမြို့ /
    # တောင်ကြီးခရိုင် + English Wikipedia Taunggyi /
    # Shan State, CC BY-SA). Bare Shan stays Latin;
    # Tonti left unmapped (reading unverified).
    cases = {
        "Taunggyi": "တောင်ကြီး",
        "capital of Shan State":
            "ရှမ်းပြည်နယ်ရဲ့ မြို့တော်",
        "largest city of Shan State":
            "ရှမ်းပြည်နယ်ရဲ့ အကြီးဆုံးမြို့",
        "Shan State": "ရှမ်းပြည်နယ်",
        "Southern Shan State": "ရှမ်းပြည်နယ်တောင်ပိုင်း",
        "Northern Shan State": "ရှမ်းပြည်နယ်မြောက်ပိုင်း",
        "Eastern Shan State": "ရှမ်းပြည်နယ်အရှေ့ပိုင်း",
        "Taunggyi District": "တောင်ကြီးခရိုင်",
        "Taunggyi Township": "တောင်ကြီးမြို့နယ်",
        "Lawksawk Township": "ရပ်စောက်မြို့နယ်",
        "Yatsawk": "ရပ်စောက်",
        "Hopong": "ဟိုပုံး",
        "Hsi Hseng": "ဆီဆိုင်",
        "Ayetharyar": "အေးသာယာ",
        "Kyauktalonegyi": "ကျောက်တလုံးကြီး",
        "Heho Airport": "ဟဲဟိုးလေဆိပ်",
        "Shan Plateau": "ရှမ်းကုန်းပြင်မြင့်",
        "Shan people": "ရှမ်းလူမျိုး",
        "Shan language": "ရှမ်းဘာသာ",
        "Intha people": "အင်းသားလူမျိုး",
        "Danu Self-Administered Zone":
            "ဓနုကိုယ်ပိုင်အုပ်ချုပ်ခွင့်ရဒေသ",
        "Kengtung": "ကျိုင်းတုံ",
        "တောင်ကြီး မြို့": "တောင်ကြီးမြို့",
        "တောင်ကြီး ခရိုင်": "တောင်ကြီးခရိုင်",
        "ရှမ်း လူမျိုး": "ရှမ်းလူမျိုး",
        "ရပ်စောက် မြို့နယ်": "ရပ်စောက်မြို့နယ်",
        "ဟဲဟိုး လေဆိပ်": "ဟဲဟိုးလေဆိပ်",
        "တောင်ကြီးမြိုး": "တောင်ကြီးမြို့",
    }
    for given, spoken in cases.items():
        result = normalize(given)
        assert result.voice == spoken, (given, result.voice)
        assert result.screen == given, (given, result.screen)
    # Guards: earlier rounds intact.
    assert normalize("Loikaw").voice == "လွိုင်ကော်"
    assert normalize("Hakha").voice == "ဟားခါး"
    assert normalize("Shan").voice == "Shan"
    assert normalize("Inle Lake").voice == "အင်းလေးကန်"
    assert normalize("ပထမဆုံး").voice == "ပထမဆုံး"


def test_magway_labels_and_variants():
    # Round 68: Magway / Magwe Region labels spoken in
    # Burmese, voice only; screen unchanged. Also locks
    # the round-67 audit fixes: Shan Plateau (generic
    # plateau ran first) and joined Heho Airport.
    cases = {
        "Magway": "မကွေး",
        "Magwe": "မကွေး",
        "Magway Region": "မကွေးတိုင်းဒေသကြီး",
        "Magwe Region": "မကွေးတိုင်းဒေသကြီး",
        "Magway Division": "မကွေးတိုင်း",
        "capital city of Magway Region":
            "မကွေးတိုင်းဒေသကြီးရဲ့ မြို့တော်",
        "capital of Magway Region":
            "မကွေးတိုင်းဒေသကြီးရဲ့ မြို့တော်",
        "second largest city of Magway Region":
            "မကွေးတိုင်းဒေသကြီးရဲ့ ဒုတိယအကြီးဆုံးမြို့",
        "largest city of Magway Region":
            "မကွေးတိုင်းဒေသကြီးရဲ့ အကြီးဆုံးမြို့",
        "Magway District": "မကွေးခရိုင်",
        "Magway Township": "မကွေးမြို့နယ်",
        "Magway Airport": "မကွေးလေဆိပ်",
        "Magway University": "မကွေးတက္ကသိုလ်",
        "Myathalun Pagoda": "မြသလွန်စေတီ",
        "Pakokku": "ပခုက္ကူ",
        "Pakokku District": "ပခုက္ကူခရိုင်",
        "Pakokku Bridge": "ပခုက္ကူတံတား",
        "Aunglan": "အောင်လံ",
        "Yenangyaung": "ရေနံချောင်း",
        "Chauk": "ချောက်",
        "Minbu": "မင်းဘူး",
        "Thayet": "သရက်",
        "Natmauk": "နတ်မောက်",
        "Yesagyo": "ရေစကြို",
        "Salin": "စလင်း",
        "Minhla": "မင်းလှ",
        "Seikphyu": "ဆိပ်ဖြူ",
        "Myaing": "မြိုင်",
        "Pauk": "ပေါက်",
        "Pwintbyu": "ပွင့်ဖြူ",
        "Saw Township": "ဆောမြို့နယ်",
        "Sidoktaya": "စေတုတ္တရာ",
        "Mindon": "မင်းတုန်း",
        "Sinbaungwe": "ဆင်ပေါင်ဝဲ",
        "Htilin": "ထီးလင်း",
        "Ngape": "ငဖဲ",
        "Gangaw District": "ဂန့်ဂေါခရိုင်",
        "Peikthano-myo": "ဗိဿနိုးမြို့ဟောင်း",
        "oil pot of Myanmar": "မြန်မာနိုင်ငံရဲ့ ဆီအိုးကြီး",
        "Phangar fruit": "ဖန်ခါးသီး",
        "မကွေး မြို့": "မကွေးမြို့",
        "မကွေး တိုင်းဒေသကြီး": "မကွေးတိုင်းဒေသကြီး",
        "ပခုက္ကူ မြို့": "ပခုက္ကူမြို့",
        "မြသလွန် စေတီ": "မြသလွန်စေတီ",
        "ရေနံချောင်း မြို့": "ရေနံချောင်းမြို့",
        "မကွေးမြိုး": "မကွေးမြို့",
        "ဖန်ခါး မြေ": "ဖန်ခါးမြေ",
    }
    for given, spoken in cases.items():
        result = normalize(given)
        assert result.voice == spoken, (given, result.voice)
        assert result.screen == given, (given, result.screen)
    # Guards: bare Saw (English verb) and bare Shan stay
    # Latin; earlier rounds intact.
    assert normalize("Saw").voice == "Saw"
    assert normalize("sesame").voice == "sesame"
    assert normalize("Shan").voice == "Shan"
    assert normalize("Shan Plateau").voice == "ရှမ်းကုန်းပြင်မြင့်"
    assert normalize("Taunggyi, Heho airport").voice == \
        "တောင်ကြီး၊ ဟဲဟိုးလေဆိပ်"
    assert normalize("Taunggyi").voice == "တောင်ကြီး"
    assert normalize("Loikaw").voice == "လွိုင်ကော်"
    assert normalize("ပထမဆုံး").voice == "ပထမဆုံး"

def test_naypyidaw_labels_and_variants():
    cases = {
        "Naypyidaw": "နေပြည်တော်",
        "Nay Pyi Taw": "နေပြည်တော်",
        "Naypyitaw": "နေပြည်တော်",
        "Nay Pyi Daw": "နေပြည်တော်",
        "capital of Myanmar": "မြန်မာနိုင်ငံရဲ့ မြို့တော်",
        "capital and third-largest city of Myanmar":
            "မြန်မာနိုင်ငံရဲ့ မြို့တော်နဲ့ တတိယအကြီးဆုံးမြို့",
        "administrative capital of Myanmar":
            "မြန်မာနိုင်ငံရဲ့ အုပ်ချုပ်ရေးမြို့တော်",
        "Naypyidaw Union Territory":
            "နေပြည်တော်ပြည်ထောင်စုနယ်မြေ",
        "Union Territory": "ပြည်ထောင်စုနယ်မြေ",
        "Pyinmana": "ပျဉ်းမနား",
        "Pyinmana Township": "ပျဉ်းမနားမြို့နယ်",
        "Lewe": "လယ်ဝေး",
        "Tatkone": "တပ်ကုန်း",
        "Tatkon": "တပ်ကုန်း",
        "Ottarathiri Township": "ဥတ္တရသီရိမြို့နယ်",
        "Dekkhinathiri Township": "ဒက္ခိဏသီရိမြို့နယ်",
        "Pobbathiri Township": "ပုဗ္ဗသီရိမြို့နယ်",
        "Zabuthiri Township": "ဇမ္ဗူသီရိမြို့နယ်",
        "Zeyathiri Township": "ဇေယျာသီရိမြို့နယ်",
        "Ottara District": "ဥတ္တရခရိုင်",
        "Dekkhina District": "ဒက္ခိဏခရိုင်",
        "Uppatasanti Pagoda": "ဥပ္ပါတသန္တိစေတီတော်",
        "Peace Pagoda": "ဥပ္ပါတသန္တိစေတီတော်",
        "Pyidaungsu Hluttaw": "ပြည်ထောင်စုလွှတ်တော်",
        "နေပြည်တော် မြို့": "နေပြည်တော်မြို့",
        "နေပြည်တော် ပြည်ထောင်စုနယ်မြေ":
            "နေပြည်တော်ပြည်ထောင်စုနယ်မြေ",
        "ပြည်ထောင်စု နယ်မြေ": "ပြည်ထောင်စုနယ်မြေ",
        "ပြည်တောင်စုနယ်မြေ": "ပြည်ထောင်စုနယ်မြေ",
        "ပျဉ်းမနား မြို့နယ်": "ပျဉ်းမနားမြို့နယ်",
        "ဥပ္ပါတသန္တိ စေတီ": "ဥပ္ပါတသန္တိစေတီ",
        "နေပြည်တော်မြိုး": "နေပြည်တော်မြို့",
    }
    for given, spoken in cases.items():
        result = normalize(given)
        assert result.voice == spoken, (given, result.voice)
        assert result.screen == given, (given, result.screen)
    # Guards: earlier rounds intact.
    assert normalize("Magway").voice == "မကွေး"
    assert normalize("Taunggyi").voice == "တောင်ကြီး"
    assert normalize("Saw").voice == "Saw"
    assert normalize("ပထမဆုံး").voice == "ပထမဆုံး"


def test_bago_labels_and_variants():
    cases = {
        "Bago Region": "ပဲခူးတိုင်းဒေသကြီး",
        "Pegu": "ပဲခူး",
        "Pegu Division": "ပဲခူးတိုင်း",
        "Bago Division": "ပဲခူးတိုင်း",
        "capital of the Bago Region":
            "ပဲခူးတိုင်းဒေသကြီးရဲ့ မြို့တော်",
        "capital city of Bago Region":
            "ပဲခူးတိုင်းဒေသကြီးရဲ့ မြို့တော်",
        "largest city in Bago Region":
            "ပဲခူးတိုင်းဒေသကြီးရဲ့ အကြီးဆုံးမြို့",
        "tallest pagoda in Myanmar":
            "မြန်မာနိုင်ငံရဲ့ ဉာဏ်တော်အမြင့်ဆုံး စေတီ",
        "Shwemawdaw Pagoda": "ရွှေမော်ဓောစေတီတော်",
        "Shwethalyaung Buddha": "ရွှေသာလျောင်းရုပ်ပွားတော်",
        "Kyaikpun Pagoda": "ကျိုက်ပွန်စေတီ",
        "Kanbawzathadi Palace": "ကမ္ဘောဇသာဒီနန်းတော်",
        "Taungoo Dynasty": "တောင်ငူမင်းဆက်",
        "Toungoo Dynasty": "တောင်ငူမင်းဆက်",
        "Tabinshwehti": "တပင်ရွှေထီး",
        "Bago District": "ပဲခူးခရိုင်",
        "Bago Township": "ပဲခူးမြို့နယ်",
        "Bago River": "ပဲခူးမြစ်",
        "Bago Yoma": "ပဲခူးရိုးမ",
        "Pyay District": "ပြည်ခရိုင်",
        "Taungoo District": "တောင်ငူခရိုင်",
        "Thayarwady": "သာယာဝတီ",
        "Tharrawaddy District": "သာယာဝတီခရိုင်",
        "Nattalin": "နတ်တလင်း",
        "Nattalin District": "နတ်တလင်းခရိုင်",
        "Nyaunglebin District": "ညောင်လေးပင်ခရိုင်",
        "Kyauktaga": "ကျောက်တံခါး",
        "Thanatpin Township": "သနပ်ပင်မြို့နယ်",
        "Kawa Township": "ကဝမြို့နယ်",
        "Daik-U Township": "ဒိုက်ဦးမြို့နယ်",
        "Waw Township": "ဝေါမြို့နယ်",
        "Pyu Township": "ဖြူးမြို့နယ်",
        "Oktwin": "အုတ်တွင်း",
        "Yedashe": "ရေတာရှည်",
        "Htantabin": "ထန်းတပင်",
        "Okpho": "အုတ်ဖို",
        "Zigon": "ဇီးကုန်း",
        "ပဲခူး မြို့": "ပဲခူးမြို့",
        "ပဲခူး တိုင်းဒေသကြီး": "ပဲခူးတိုင်းဒေသကြီး",
        "ရွှေမောဓော စေတီ": "ရွှေမော်ဓောစေတီ",
        "ရွှေမော်ဓော စေတီတော်": "ရွှေမော်ဓောစေတီတော်",
        "တောင်ငူ မင်းဆက်": "တောင်ငူမင်းဆက်",
        "နတ်တလင်း မြို့": "နတ်တလင်းမြို့",
        "ပဲခူးမြိုး": "ပဲခူးမြို့",
    }
    for given, spoken in cases.items():
        result = normalize(given)
        assert result.voice == spoken, (given, result.voice)
        assert result.screen == given, (given, result.screen)
    # Guards: bare Waw (interjection) and bare Pyu
    # (the people) stay; earlier rounds intact.
    assert normalize("Waw").voice == "Waw"
    assert normalize("Pyu").voice == "ပျူ"
    assert normalize("Naypyidaw").voice == "နေပြည်တော်"
    assert normalize("Magway").voice == "မကွေး"
    assert normalize("Saw").voice == "Saw"
    assert normalize("ပထမဆုံး").voice == "ပထမဆုံး"

def test_kengtung_tachileik_labels_and_variants():
    cases = {
        "Kengtung": "ကျိုင်းတုံ",
        "Kyaingtong": "ကျိုင်းတုံ",
        "Kyaing Tong": "ကျိုင်းတုံ",
        "Kengtong": "ကျိုင်းတုံ",
        "Chiang Tung": "ကျိုင်းတုံ",
        "Tungapuri": "တုင်္ဂပူရ",
        "Kengtung District": "ကျိုင်းတုံခရိုင်",
        "Kengtung Township": "ကျိုင်းတုံမြို့နယ်",
        "Kengtung Airport": "ကျိုင်းတုံလေဆိပ်",
        "Kengtung State": "ကျိုင်းတုံနယ်",
        "capital of eastern Shan State":
            "ရှမ်းပြည်နယ်အရှေ့ပိုင်းရဲ့ မြို့တော်",
        "largest city in eastern Shan State":
            "ရှမ်းပြည်နယ်အရှေ့ပိုင်းရဲ့ အကြီးဆုံးမြို့",
        "most populated city in eastern Shan State":
            "ရှမ်းပြည်နယ်အရှေ့ပိုင်းရဲ့ လူဦးရေအများဆုံးမြို့",
        "Tachileik": "တာချီလိတ်",
        "Tachilek": "တာချီလိတ်",
        "Tachileik District": "တာချီလိတ်ခရိုင်",
        "Tachileik Township": "တာချီလိတ်မြို့နယ်",
        "Tachileik Airport": "တာချီလိတ်လေဆိပ်",
        "Mae Sai": "မယ်ဆိုင်",
        "Golden Triangle": "ရွှေတြိဂံ",
        "Khun Sa": "ခွန်ဆာ",
        "Saopha": "စော်ဘွား",
        "Sawbwa": "စော်ဘွား",
        "Mong Hsat": "မိုင်းဆတ်",
        "Monghsat District": "မိုင်းဆတ်ခရိုင်",
        "Mong Yawng": "မိုင်းယောင်း",
        "Mong La": "မိုင်းလား",
        "Mong Ton": "မိုင်းတုံ",
        "Mong Hpyak": "မိုင်းဖြတ်",
        "Tai Khun": "ဂုံရှမ်း",
        "Akha": "အာခါ",
        "Lahu": "လာဟူ",
        "ကျိုင်းတုံ မြို့": "ကျိုင်းတုံမြို့",
        "တာချီလိတ် မြို့": "တာချီလိတ်မြို့",
        "တာချီလိတ် ခရိုင်": "တာချီလိတ်ခရိုင်",
        "ရွှေတြိဂံ ဒေသ": "ရွှေတြိဂံဒေသ",
        "ရှမ်းပြည်နယ် အရှေ့ပိုင်း": "ရှမ်းပြည်နယ်အရှေ့ပိုင်း",
        "ကျိုင်းတုံမြိုး": "ကျိုင်းတုံမြို့",
    }
    for given, spoken in cases.items():
        result = normalize(given)
        assert result.voice == spoken, (given, result.voice)
        assert result.screen == given, (given, result.screen)
    # Guards: bare Wa stays Latin; earlier rounds intact.
    assert normalize("Wa").voice == "Wa"
    assert normalize("Bago").voice == "ပဲခူး"
    assert normalize("Waw").voice == "Waw"
    assert normalize("ပထမဆုံး").voice == "ပထမဆုံး"


def test_ngapali_thandwe_labels_and_variants():
    # Round 72: Ngapali/Thandwe labels spoken in Burmese,
    # voice only; screen keeps the original writing.
    cases = {
        "Ngapali Beach": "ငပလီကမ်းခြေ",
        "Thandwe": "သံတွဲ",
        "Sandoway": "သံတွဲ",
        "Thandwe District": "သံတွဲခရိုင်",
        "Thandwe Airport": "သံတွဲလေဆိပ်",
        "Gyeik Taw": "ဂျိတ္တော",
        "Jettaw": "ဂျိတ္တော",
        "Linthar": "လင်းသာ",
        "Zee Phyu Kone": "ဇီးဖြူကုန်း",
        "Ziphyu Kone": "ဇီးဖြူကုန်း",
        "Taungup": "တောင်ကုတ်",
        "Toungup": "တောင်ကုတ်",
        "Gwa Township": "ဂွမြို့နယ်",
        "Kyeintali": "ကျိန္တလီ",
        "Napoli": "နာပိုလီ",
        "Myanmar's premier beach destination":
            "မြန်မာနိုင်ငံရဲ့ အကောင်းဆုံးကမ်းခြေခရီးစဉ်",
        "southern Rakhine State": "ရခိုင်ပြည်နယ်တောင်ပိုင်း",
        "western Myanmar": "မြန်မာနိုင်ငံအနောက်ပိုင်း",
        "ငပလီ ကမ်းခြေ": "ငပလီကမ်းခြေ",
        "သံတွဲ မြို့": "သံတွဲမြို့",
        "ဂျိတ္တော ရွာ": "ဂျိတ္တောရွာ",
        "ငပလီမြိုး": "ငပလီမြို့",
        "သံတွဲမြိုး": "သံတွဲမြို့",
    }
    for given, spoken in cases.items():
        result = normalize(given)
        assert result.voice == spoken, (given, result.voice)
        assert result.screen == given, (given, result.screen)
    assert normalize("ပထမဆုံး").voice == "ပထမဆုံး"

def test_meiktila_kyaukse_labels_and_variants():
    # Round 73: Meiktila/Kyaukse labels spoken in Burmese,
    # voice only; screen keeps the original writing.
    cases = {
        "Meiktila": "မိတ္ထီလာ",
        "Meiktila Lake": "မိတ္ထီလာကန်",
        "Lake Meiktila": "မိတ္ထီလာကန်",
        "Meiktila District": "မိတ္ထီလာခရိုင်",
        "Meiktila Township": "မိတ္ထီလာမြို့နယ်",
        "Wundwin": "ဝမ်းတွင်း",
        "Wundwin Township": "ဝမ်းတွင်းမြို့နယ်",
        "Mahlaing": "မလှိုင်",
        "Yamethin": "ရမည်းသင်း",
        "Kyaukse": "ကျောက်ဆည်",
        "Kyauksē": "ကျောက်ဆည်",
        "Kyaukse District": "ကျောက်ဆည်ခရိုင်",
        "Zawgyi River": "ဇော်ဂျီမြစ်",
        "Panlaung River": "ပန်းလောင်မြစ်",
        "Shwethalyaung Pagoda": "ရွှေသာလျောင်းစေတီတော်",
        "Shwe Thar Lyaung Pagoda": "ရွှေသာလျောင်းစေတီတော်",
        "Shwethalyaung Hill": "ရွှေသာလျောင်းတောင်",
        "Kyaukse elephant dance festival":
            "ကျောက်ဆည်ဆင်အကပွဲတော်",
        "Eleven Agricultural Districts":
            "စိုက်ပျိုးရေးခရိုင်ဆယ့်တစ်ခု",
        "Senior General Than Shwe":
            "ဗိုလ်ချုပ်မှူးကြီး သန်းရွှေ",
        "Battle of Meiktila and Mandalay":
            "မိတ္ထီလာနှင့် မန္တလေး တိုက်ပွဲ",
        "Myanmar Air Force": "မြန်မာလေတပ်",
        "Meiktila Air Force Base": "မိတ္ထီလာလေတပ်စခန်း",
        "King Anawrahta": "အနော်ရထာ၊ မင်း",
        "central Burma": "မြန်မာနိုင်ငံအလယ်ပိုင်း",
        "central dry zone":
            "မြန်မာနိုင်ငံအလယ်ပိုင်း အပူပိုင်းခြောက်သွေ့ဇုန်",
        "south of Mandalay": "မန္တလေးမြို့ရဲ့ တောင်ဘက်",
        "banks of Meiktila Lake": "မိတ္ထီလာကန်ကမ်းဘေး",
        "မိတ္ထီလာ မြို့": "မိတ္ထီလာမြို့",
        "မိတ္ထီလာ ကန်": "မိတ္ထီလာကန်",
        "ဝမ်းတွင်း မြို့နယ်": "ဝမ်းတွင်းမြို့နယ်",
        "ကျောက်ဆည် မြို့": "ကျောက်ဆည်မြို့",
        "ကျောက်ဆည် ဆင်အကပွဲတော်":
            "ကျောက်ဆည်ဆင်အကပွဲတော်",
        "ရွှေသာလျောင်း တောင်": "ရွှေသာလျောင်းတောင်",
        "ဇော်ဂျီ မြစ်": "ဇော်ဂျီမြစ်",
        "မိတ္ထီလာမြိုး": "မိတ္ထီလာမြို့",
        "ကျောက်ဆည်မြိုး": "ကျောက်ဆည်မြို့",
    }
    for given, spoken in cases.items():
        result = normalize(given)
        assert result.voice == spoken, (given, result.voice)
        assert result.screen == given, (given, result.screen)
    # Guards: Bago reclining Buddha and earlier rounds intact.
    assert normalize("Shwethalyaung Buddha").voice == \
        "ရွှေသာလျောင်းရုပ်ပွားတော်"
    assert normalize("Ngapali Beach").voice == "ငပလီကမ်းခြေ"
    assert normalize("ပထမဆုံး").voice == "ပထမဆုံး"

def test_hsipaw_kyaukme_labels_and_variants():
    # Round 74 (Burmese Wikipedia သီပေါမြို့ /
    # ကျောက်မဲမြို့ / နောင်ချိုမြို့ / လားရှိုးမြို့ and
    # English Wikipedia Goteik viaduct / Hsipaw,
    # CC BY-SA): northern Shan labels spoken, voice
    # only, screen unchanged.
    cases = {
        "Hsipaw": "သီပေါ",
        "Thibaw": "သီပေါ",
        "King Thibaw": "သီပေါမင်းကြီး",
        "Hsipaw Township": "သီပေါမြို့နယ်",
        "Hsipaw State": "သီပေါစော်ဘွားနယ်",
        "principal town of Hsipaw Township":
            "သီပေါမြို့နယ်ရဲ့ အဓိကမြို့",
        "banks of the Duthawadi River":
            "ဒုဋ္ဌဝတီမြစ်ကမ်းဘေး",
        "Kyaukme District": "ကျောက်မဲခရိုင်",
        "Kyauk Me": "ကျောက်မဲ",
        "Nawnghkio Township": "နောင်ချိုမြို့နယ်",
        "Naungcho": "နောင်ချို",
        "Nawnghiko": "နောင်ချို",
        "Gohteik viaduct": "ဂုတ်ထိပ်တံတား",
        "Gok Hteik viaduct": "ဂုတ်ထိပ်တံတား",
        "Goteik Gorge": "ဂုတ်ထိပ်ချောက်",
        "Myitnge River": "မြစ်ငယ်မြစ်",
        "western Shan State": "ရှမ်းပြည်နယ်အနောက်ပိုင်း",
        "eastern Myanmar": "မြန်မာနိုင်ငံ အရှေ့ပိုင်း",
        "Muse District": "မူဆယ်ခရိုင်",
        "Asian Highway route 14":
            "အာရှအဝေးပြေးလမ်း အမှတ် ဆယ့်လေး",
        "Myanma Railways": "မြန်မာ့မီးရထား",
        "Northern Shan State Railway":
            "ရှမ်းမြောက်မီးရထားလမ်း",
        "Ta'ang National Liberation Army":
            "တအာင်းအမျိုးသားလွတ်မြောက်ရေးတပ်မတော်",
        "Namtu": "နမ္မတူ",
        "Hsenwi": "သိန္နီ",
        "Kutkai": "ကွတ်ခိုင်",
        "Namhkam": "နမ့်ခမ်း",
        "On Baung": "အုန်းပေါင်",
        "သီပေါ မြို့": "သီပေါမြို့",
        "ကျောက်မဲ ခရိုင်": "ကျောက်မဲခရိုင်",
        "နောင်ချို မြို့နယ်": "နောင်ချိုမြို့နယ်",
        "ဂုတ်ထိပ် တံတား": "ဂုတ်ထိပ်တံတား",
        "ဒုဋ္ဌဝတီ မြစ်": "ဒုဋ္ဌဝတီမြစ်",
        "ရှမ်းပြည်နယ် မြောက်ပိုင်း":
            "ရှမ်းပြည်နယ်မြောက်ပိုင်း",
        "သီပေါမြိုး": "သီပေါမြို့",
        "ကျောက်မဲမြိုး": "ကျောက်မဲမြို့",
    }
    for given, spoken in cases.items():
        result = normalize(given)
        assert result.voice == spoken, (given, result.voice)
        assert result.screen == given, (given, result.screen)
    # Guards: earlier rounds and bare Muse (verb) intact.
    assert normalize("Meiktila").voice == "မိတ္ထီလာ"
    assert normalize("Ngapali Beach").voice == "ငပလီကမ်းခြေ"
    assert "muse" in normalize("a muse").voice
    assert normalize("ပထမဆုံး").voice == "ပထမဆုံး"


def test_kalay_tamu_falam_tedim_labels_and_variants():
    # Round 75 (Burmese Wikipedia ကလေးမြို့ /
    # တမူးမြို့ / တမူးမြို့နယ် / ဖလမ်းမြို့ /
    # တီးတိန်မြို့ and English Wikipedia Kalay /
    # Tedim District, CC BY-SA): north-west labels
    # spoken, voice only, screen unchanged.
    cases = {
        "Kalay District": "ကလေးခရိုင်",
        "Kale District": "ကလေးခရိုင်",
        "Kalay Township": "ကလေးမြို့နယ်",
        "Kalemyo": "ကလေးမြို့",
        "Kalaymyo": "ကလေးမြို့",
        "Karlaymyo": "ကလေးမြို့",
        "Kalay University": "ကလေးတက္ကသိုလ်",
        "Technological University, Kalay":
            "ကလေးနည်းပညာတက္ကသိုလ်",
        "Tamu": "တမူး",
        "Tamu District": "တမူးခရိုင်",
        "Tamu Township": "တမူးမြို့နယ်",
        "Tamu-Kalay section": "တမူးကလေး လမ်းပိုင်း",
        "India-Myanmar-Thailand Trilateral Highway":
            "အိန္ဒိယမြန်မာထိုင်း သုံးနိုင်ငံအဝေးပြေးလမ်းမကြီး",
        "Falam District": "ဖလမ်းခရိုင်",
        "Falam Township": "ဖလမ်းမြို့နယ်",
        "Surbung Airport": "ဆူရ်ဘုန်လေဆိပ်",
        "Tedim District": "တီးတိန်ခရိုင်",
        "Tedim Township": "တီးတိန်မြို့နယ်",
        "Tonzang Township": "တွန်းဇံမြို့နယ်",
        "Myittha River": "မြစ်သာမြစ်",
        "Manipura River": "မဏိပူရမြစ်",
        "Manipur River": "မဏိပူရမြစ်",
        "tributary of the Chindwin River":
            "ချင်းတွင်းမြစ်ရဲ့ မြစ်လက်တက်",
        "Tropic of Cancer": "မြောက်ယဉ်စွန်းတန်း",
        "upper Chindwin": "အထက်ချင်းတွင်း",
        "Kabaw Valley": "ကဘော်ချိုင့်ဝှမ်း",
        "Khampat": "ခမ်းပါတ်",
        "Kalewa": "ကလေးဝ",
        "Imphal": "အင်ဖာ",
        "northwestern Myanmar":
            "မြန်မာနိုင်ငံအနောက်မြောက်ပိုင်း",
        "ကလေး မြို့": "ကလေးမြို့",
        "ကလေးမြိုး": "ကလေးမြို့",
        "တမူး မြို့နယ်": "တမူးမြို့နယ်",
        "ဖလမ်း ခရိုင်": "ဖလမ်းခရိုင်",
        "တီးတိန် မြို့နယ်": "တီးတိန်မြို့နယ်",
        "မြစ်သာ မြစ်": "မြစ်သာမြစ်",
        "မဏိပူရ မြစ်": "မဏိပူရမြစ်",
        "ဆူရ်ဘုန် လေဆိပ်": "ဆူရ်ဘုန်လေဆိပ်",
    }
    for given, spoken in cases.items():
        result = normalize(given)
        assert result.voice == spoken, (given, result.voice)
        assert result.screen == given, (given, result.screen)
    # Guards: bare kale (vegetable), earlier rounds.
    assert "kale" in normalize("kale salad").voice
    assert normalize("Hsipaw").voice == "သီပေါ"
    assert normalize("Hakha").voice == "ဟားခါး"
    assert normalize("ပထမဆုံး").voice == "ပထမဆုံး"


def test_bhamo_katha_shwebo_labels_and_variants():
    # Round 76 (Burmese Wikipedia ဗန်းမော်မြို့ /
    # ကသာခရိုင် / ရွှေဘိုမြို့ / ရွှေဘိုမြို့နယ် /
    # ဧရာဝတီတံတား (စင်းခန်း) and English
    # Wikipedia Katha, Myanmar / Shwebo / Bhamo
    # District, CC BY-SA): upper-river labels
    # spoken, voice only, screen unchanged.
    cases = {
        "Bhamo District": "ဗန်းမော်ခရိုင်",
        "Bhamo Township": "ဗန်းမော်မြို့နယ်",
        "Bhamo Airport": "ဗန်းမော်လေဆိပ်",
        "Banmaw": "ဗန်းမော်",
        "Bamo": "ဗန်းမော်",
        "Bhanmo": "ဗန်းမော်",
        "Katha": "ကသာ",
        "Kathar": "ကသာ",
        "Katha District": "ကသာခရိုင်",
        "Katha Township": "ကသာမြို့နယ်",
        "Shwebo District": "ရွှေဘိုခရိုင်",
        "Shwebo Township": "ရွှေဘိုမြို့နယ်",
        "Shwebo University": "ရွှေဘိုတက္ကသိုလ်",
        "Shwebo Palace": "ရွှေဘိုနန်းတော်",
        "Ayeyarwady Bridge (Sinkhan)":
            "ဧရာဝတီတံတား စင်းခန်း",
        "Katha-Bhamo line":
            "ကသာဗန်းမော် မီးရထားလမ်း",
        "principal town of Bhamo Township":
            "ဗန်းမော်မြို့နယ်ရဲ့ ရုံးစိုက်ရာမြို့",
        "administrative seat of Katha District":
            "ကသာခရိုင်ရဲ့ ရုံးစိုက်ရာမြို့",
        "west side of the Irrawaddy River":
            "ဧရာဝတီမြစ်ရဲ့ အနောက်ဘက်ကမ်း",
        "banks of the Irrawaddy River":
            "ဧရာဝတီမြစ်ကမ်း",
        "banks of the Irrawaddy": "ဧရာဝတီမြစ်ကမ်း",
        "second city of Kachin State":
            "ကချင်ပြည်နယ်ရဲ့ ဒုတိယမြို့တော်",
        "northern Myanmar": "မြန်မာနိုင်ငံမြောက်ပိုင်း",
        "Upper Burma": "အထက်မြန်မာပြည်",
        "Taping River": "တာပိန်မြစ်",
        "Mu River": "မူးမြစ်",
        "British Club": "ဗြိတိသျှကလပ်",
        "Ratanasingha": "ရတနာသိင်္ဃ",
        "Sampenago": "စမ္ပါနဂိုရ်",
        "Moksobo": "မုဆိုးဘို",
        "Alaungpaya": "အလောင်းဘုရား",
        "Hanlin": "ဟန်လင်း",
        "Kyaukmyaung": "ကျောက်မြောင်း",
        "Khin-U": "ခင်ဦး",
        "Tabayin": "ဒီပဲယင်း",
        "Banmauk": "ဗန်းမောက်",
        "Indaw": "အင်းတော်",
        "Tigyaing": "ထီးချိုင့်",
        "Shwegu": "ရွှေကူ",
        "ဗန်းမော်မြိုး": "ဗန်းမော်မြို့",
        "ကသာ ခရိုင်": "ကသာခရိုင်",
        "ရွှေဘို မြို့နယ်": "ရွှေဘိုမြို့နယ်",
        "မူး မြစ်": "မူးမြစ်",
        "ကုန်းဘောင် မင်းဆက်": "ကုန်းဘောင်မင်းဆက်",
    }
    for given, spoken in cases.items():
        result = normalize(given)
        assert result.voice == spoken, (given, result.voice)
        assert result.screen == given, (given, result.screen)
    # Guards: unverified names stay Latin, earlier
    # rounds intact.
    assert "Kyauktada" in normalize("Kyauktada").voice
    assert normalize("Kalay District").voice == "ကလေးခရိုင်"
    assert normalize("Hsipaw").voice == "သီပေါ"
    assert normalize("ပထမဆုံး").voice == "ပထမဆုံး"


def test_pyay_sri_ksetra_labels_and_variants():
    # Round 77 (Burmese Wikipedia သရေခေတ္တရာ /
    # နဝဒေးတံတား / ဆယ်ထပ်ကြီးဘုရား and English
    # Wikipedia Pyay, CC BY-SA): voice only.
    cases = {
        "principal town of Pyay Township":
            "ပြည်မြို့နယ်ရဲ့ ရုံးစိုက်ရာမြို့",
        "eastern bank of the Ayeyarwady River":
            "ဧရာဝတီမြစ်ရဲ့ အရှေ့ဘက်ကမ်း",
        "trade center for the Ayeyarwady Delta":
            "ဧရာဝတီမြစ်ဝကျွန်းပေါ်အတွက် ကုန်သွယ်ရေးဗဟိုဌာန",
        "Shwe Sandaw Pagoda": "ရွှေဆံတော်စေတီ",
        "Nawaday Bridge": "နဝဒေးတံတား",
        "Sehtatgyi": "ဆယ်ထပ်ကြီး",
        "Akauk Taung": "အကောက်တောင်",
        "Sriketra": "သရေခေတ္တရာ",
        "ပြည်မြိုး": "ပြည်မြို့",
        "သရေ ခေတ္တရာ": "သရေခေတ္တရာ",
        "ဘောဘော ကြီး": "ဘောဘောကြီး",
        "ဒွတ္တ ဘောင်": "ဒွတ္တဘောင်",
        "မှော် ဇာ": "မှော်ဇာ",
        "နဝဒေး တံတား": "နဝဒေးတံတား",
    }
    for given, spoken in cases.items():
        result = normalize(given)
        assert result.voice == spoken, (given, result.voice)
        assert result.screen == given, (given, result.screen)
    assert "Shwebontha" in normalize("Shwebontha Muni Pagoda").voice
    assert normalize("Pyay District").voice == "ပြည်ခရိုင်"
    assert normalize("ပထမဆုံး").voice == "ပထမဆုံး"


def test_kyaukphyu_ramree_maday_labels_and_variants():
    # Round 78 (Burmese Wikipedia ရမ်းဗြဲကျွန်း /
    # မဒေးကျွန်း / ကျောက်ဖြူခရိုင် and English
    # Wikipedia Ramree Island / Maday Island /
    # Kyaukphyu Township / Cheduba Island /
    # Myebon, CC BY-SA): voice only.
    cases = {
        "principal town is Kyaukphyu":
            "ရုံးစိုက်ရာမြို့က ကျောက်ဖြူမြို့",
        "largest island in Myanmar":
            "မြန်မာနိုင်ငံရဲ့ အကြီးဆုံးကျွန်း",
        "second capital of Rakhine State":
            "ရခိုင်ပြည်နယ်ရဲ့ ဒုတိယမြို့တော်",
        "Kyaukpyu Special Economic Zone":
            "ကျောက်ဖြူအထူးစီးပွားရေးဇုန်",
        "deep-water port on Kyaukphyu":
            "ကျောက်ဖြူရေနက်ဆိပ်ကမ်း",
        "Kyaukphyu District": "ကျောက်ဖြူခရိုင်",
        "Kyaukpyu Township": "ကျောက်ဖြူမြို့နယ်",
        "Ramree Island": "ရမ်းဗြဲကျွန်း",
        "Yanbye Island": "ရမ်းဗြဲကျွန်း",
        "Made Island": "မဒေးကျွန်း",
        "Maday Island": "မဒေးကျွန်း",
        "Ma Day Island": "မဒေးကျွန်း",
        "Cheduba Island": "မာန်အောင်ကျွန်း",
        "Manaung Island": "မာန်အောင်ကျွန်း",
        "Myebon Township": "မြေပုံမြို့နယ်",
        "Ann Township": "အမ်းမြို့နယ်",
        "Kyaukpyu": "ကျောက်ဖြူ",
        "US$1.3 billion": "ဒေါ်လာ တစ်ဒသမသုံး ဘီလီယံ",
        "USD 1.3 billion": "ဒေါ်လာ တစ်ဒသမသုံး ဘီလီယံ",
        "1,600-hectare": "တစ်ထောင့်ခြောက်ရာ ဟက်တာ",
        "4,000-acre": "လေးထောင် ဧက",
        "ကျောက်ဖြူမြိုး": "ကျောက်ဖြူမြို့",
        "ကျောက်ဖြူ ခရိုင်": "ကျောက်ဖြူခရိုင်",
        "ရမ်းဗြဲ ကျွန်း": "ရမ်းဗြဲကျွန်း",
        "မဒေး ကျွန်း": "မဒေးကျွန်း",
        "မာန်အောင် ကျွန်း": "မာန်အောင်ကျွန်း",
    }
    for given, spoken in cases.items():
        result = normalize(given)
        assert result.voice == spoken, (given, result.voice)
        assert result.screen == given, (given, result.screen)
    # Guards: bare Made/Ann and unverified names
    # stay Latin, earlier rounds intact.
    assert normalize("Made").voice == "Made"
    assert normalize("Ann").voice == "Ann"
    assert "Shwe Gas" in normalize("Shwe Gas Project").voice
    assert normalize("Pyay District").voice == "ပြည်ခရိုင်"
    assert normalize("ပထမဆုံး").voice == "ပထမဆုံး"



def test_myingyan_pakokku_chauk_labels_and_variants():
    # Round 79 (Burmese Wikipedia မြင်းခြံမြို့ /
    # ပခုက္ကူမြို့ / ချောက်မြို့နယ်, English
    # Wikipedia Pakokku / Pakokku Bridge /
    # Yenangyaung): district/township joins,
    # bridge/bank/oil-field phrases and spelling
    # variants spoken, voice only.
    cases = {
        "Myingyan District": "မြင်းခြံခရိုင်",
        "Myingyan Township": "မြင်းခြံမြို့နယ်",
        "principal town of Myingyan Township":
            "မြင်းခြံမြို့နယ်ရဲ့ ရုံးစိုက်ရာမြို့",
        "Natogyi Township": "နွားထိုးကြီးမြို့နယ်",
        "Taungtha Township": "တောင်သာမြို့နယ်",
        "Thaungtha Township": "တောင်သာမြို့နယ်",
        "Simeekhon": "ဆီမီးခုံ",
        "Myingyin": "မြင်းခြံ",
        "Myingan": "မြင်းခြံ",
        "principal town and administrative seat is Pakokku":
            "ရုံးစိုက်ရာမြို့က ပခုက္ကူမြို့",
        "largest city in the Magway Region":
            "မကွေးတိုင်းဒေသကြီးရဲ့ အကြီးဆုံးမြို့",
        "longest bridge in Myanmar":
            "မြန်မာနိုင်ငံရဲ့ အရှည်ဆုံးတံတား",
        "Ayeyarwady Bridge (Pakokku)":
            "ဧရာဝတီတံတား ပခုက္ကူ",
        "Irrawaddy Bridge (Pakokku)":
            "ဧရာဝတီတံတား ပခုက္ကူ",
        "western bank of the Irrawaddy River":
            "ဧရာဝတီမြစ်ရဲ့ အနောက်ဘက်ကမ်း",
        "west bank of the Irrawaddy":
            "ဧရာဝတီမြစ်ရဲ့ အနောက်ဘက်ကမ်း",
        "eastern bank of the Irrawaddy":
            "ဧရာဝတီမြစ်ရဲ့ အရှေ့ဘက်ကမ်း",
        "Pakokku University": "ပခုက္ကူတက္ကသိုလ်",
        "Pakkoku": "ပခုက္ကူ",
        "Pagukku": "ပခုက္ကူ",
        "Chauk oil field": "ချောက်ရေနံမြေ",
        "oil fields at Chauk and Yenangyaung":
            "ချောက်နဲ့ ရေနံချောင်း ရေနံမြေများ",
        "Yenanchaung": "ရေနံချောင်း",
        "Chauck Township": "ချောက်မြို့နယ်",
        "Nyaung-U Township": "ညောင်ဦးမြို့နယ်",
        "Nyoungoo": "ညောင်ဦး",
        "Nganzun Township": "ငါန်းဇွန်မြို့နယ်",
        "twinzayo": "တွင်းစားရိုး",
        "မြင်းခြံ ခရိုင်": "မြင်းခြံခရိုင်",
        "ပခုက္ကူမြိုး": "ပခုက္ကူမြို့",
        "စွန်းလွန်း ချောင်း": "စွန်းလွန်းချောင်း",
        "ငဇွန်": "ငါန်းဇွန်",
        "3.4 km": "သုံးဒသမလေး ကီလိုမီတာ",
        "115 miles": "တစ်ရာဆယ့်ငါး မိုင်",
    }
    for given, spoken in cases.items():
        result = normalize(given)
        assert result.voice == spoken, (given, result.voice)
        assert result.screen == given, (given, result.screen)
    # Guards: unverified names stay Latin,
    # earlier rounds intact.
    assert normalize("Sunlun").voice == "Sunlun"
    assert normalize("Yaw River").voice == "Yaw River"
    assert normalize("Kyaukphyu District").voice == \
        "ကျောက်ဖြူခရိုင်"
    assert normalize("ပထမဆုံး").voice == "ပထမဆုံး"



def test_thanbyuzayat_mudon_kyaikto_thaton_labels_and_variants():
    # Round 80: Mon State towns, Death Railway,
    # Kyaiktiyo spellings; voice only, screen kept.
    cases = {
        "Thanbyuzayat Township": "သံဖြူဇရပ်မြို့နယ်",
        "Thanbyuxayat": "သံဖြူဇရပ်",
        "Thanbyuzat": "သံဖြူဇရပ်",
        "administrative center for Thanbyuzayat Township":
            "သံဖြူဇရပ်မြို့နယ်ရဲ့ ရုံးစိုက်ရာမြို့",
        "Death Railway Museum":
            "သေမင်းတမန်မီးရထားလမ်းပြတိုက်",
        "Thanbyuzayat War Cemetery":
            "သံဖြူဇရပ်စစ်သင်္ချိုင်း",
        "western terminus of the Death Railway":
            "သေမင်းတမန်မီးရထားလမ်းရဲ့ အနောက်ဘက် အဆုံးမှတ်",
        "Burma Railway": "မြန်မာမီးရထားလမ်း",
        "Siam-Burma Railway":
            "ယိုးဒယား မြန်မာ မီးရထားလမ်း",
        "Mudon Township": "မုဒုံမြို့နယ်",
        "Win Sein Taw Ya": "ဝင်းစိန်တောရ",
        "Kangyi Pagoda": "ကန်ကြီးစေတီ",
        "Kyaikto Township": "ကျိုက်ထိုမြို့နယ်",
        "Kyaikhto": "ကျိုက်ထို",
        "Kyaikhtiyoe Pagoda": "ကျိုက်ထီးရိုး စေတီတော်",
        "Kyaikhtiyo": "ကျိုက်ထီးရိုး",
        "Mt. Kyaiktiyo": "ကျိုက်ထီးရိုးတောင်",
        "Kinpun base camp": "ကင်မွန်းစခန်း",
        "Thaton District": "သထုံခရိုင်",
        "Thaton Kingdom": "သထုံပြည်",
        "Thanton": "သထုံ",
        "Suwarnabhumi": "သုဝဏ္ဏဘူမိ",
        "Shwesaryan": "ရွှေစာရံ",
        "Paung Township": "ပေါင်မြို့နယ်",
        "Belin Township": "ဘီးလင်းမြို့နယ်",
        "Kyaik-kami": "ကျိုက္ခမီ",
        "old-Moulmein pagoda": "မော်လမြိုင်ဘုရားဟောင်း",
        "သံဖြူဇရပ်မြိုး": "သံဖြူဇရပ်မြို့",
        "သထုံ ခရိုင်": "သထုံခရိုင်",
        "ကျိုက်ထီးရိုး စေတီ": "ကျိုက်ထီးရိုးစေတီ",
        "ကင်ပွန်း စခန်း": "ကင်မွန်းစခန်း",
        "415 km": "လေးရာဆယ့်ငါး ကီလိုမီတာ",
        "၁၇၀,၄၈၀":
            "တစ်သိန်းခုနစ်သောင်းလေးရာရှစ်ဆယ်",
    }
    for given, spoken in cases.items():
        result = normalize(given)
        assert result.voice == spoken, (given, result.voice)
        assert result.screen == given, (given, result.screen)
    # Guards: unverified names stay Latin,
    # earlier rounds intact.
    assert normalize("Setse").voice == "Setse"
    assert normalize("Kyauktalon Taung").voice == \
        "Kyauktalon Taung"
    assert normalize("Myingyan District").voice == \
        "မြင်းခြံခရိုင်"
    assert normalize("ပထမဆုံး").voice == "ပထမဆုံး"


def test_lashio_muse_namkham_laukkai_labels_and_variants():
    # Round 81: northern Shan labels left in
    # Latin / half-converted, split compounds.
    cases = {
        "Mu Se": "မူဆယ်",
        "Muse, Myanmar": "မူဆယ်မြို့",
        "Mu Se District": "မူဆယ်ခရိုင်",
        "Namkham": "နမ့်ခမ်း",
        "Namhkan Township": "နမ့်ခမ်းမြို့နယ်",
        "Laukkai": "လောက်ကိုင်",
        "Laukkaing District": "လောက်ကိုင်ခရိုင်",
        "Chin Shwe Haw": "ချင်းရွှေဟော်",
        "Chinshwehaw": "ချင်းရွှေဟော်",
        "Kokang Self-Administered Zone":
            "ကိုးကန့်ကိုယ်ပိုင်အုပ်ချုပ်ခွင့်ရဒေသ",
        "Konkyan Township": "ကုန်းကြမ်းမြို့နယ်",
        "Kunlong": "ကွမ်းလုံ",
        "Hseni": "သိန္နီ",
        "Monekoe": "မုန်းကိုး",
        "Pansai": "ပန်ဆိုင်း",
        "Ruili": "ရွှေလီ",
        "105th mile Trade Zone":
            "တစ်ရာ့ငါးမိုင် ကုန်သွယ်ရေးဇုန်",
        "National Highway 3":
            "အမျိုးသားအဝေးပြေးလမ်း သုံး",
        "Burma Road": "မြန်မာလမ်းမကြီး",
        "Lashio University": "လားရှိုးတက္ကသိုလ်",
        "Manshu Market": "မန်ဆူဈေးကြီး",
        "capital of northern Shan State":
            "ရှမ်းပြည်နယ်မြောက်ပိုင်းရဲ့ မြို့တော်",
        "လောက်ကိုင် ခရိုင်": "လောက်ကိုင်ခရိုင်",
        "ချင်းရွှေဟော် မြို့": "ချင်းရွှေဟော်မြို့",
        "ကိုးကန့် ကိုယ်ပိုင်အုပ်ချုပ်ခွင့်ရဒေသ":
            "ကိုးကန့်ကိုယ်ပိုင်အုပ်ချုပ်ခွင့်ရဒေသ",
        "ရွှေလီ မြစ်": "ရွှေလီမြစ်",
        "450 km": "လေးရာငါးဆယ် ကီလိုမီတာ",
        "၁၅၄,၇၄၈":
            "တစ်သိန်းငါးသောင်းလေးထောင့်ခုနစ်ရာလေးဆယ့်ရှစ်",
    }
    for given, spoken in cases.items():
        result = normalize(given)
        assert result.voice == spoken, (given, result.voice)
        assert result.screen == given, (given, result.screen)
    # Guards: bare Muse (verb) and unverified
    # names stay Latin, earlier rounds intact.
    assert normalize("Muse").voice == "Muse"
    assert normalize("Mong Yu").voice == "Mong Yu"
    assert normalize("Yaw River").voice == "Yaw River"
    assert normalize("Thanbyuzayat").voice == "သံဖြူဇရပ်"
    assert normalize("ပထမဆုံး").voice == "ပထမဆုံး"

if __name__ == "__main__":
    # No pytest on the box: run every test group directly so a bare
    # `python3 tests/test_normalize.py` can never silently pass.
    import sys
    _fns = [v for k, v in sorted(globals().items())
            if k.startswith("test_") and callable(v)]
    for _fn in _fns:
        _fn()
        print("PASS", _fn.__name__)
    print(f"{len(_fns)} test groups pass")
    sys.exit(0)



def test_myawaddy_kawkareik_labels_and_variants():
    # Round 82 (Burmese Wikipedia မြဝတီမြို့ /
    # မြဝတီမြို့နယ် / မြဝတီခရိုင် / ကော့ကရိတ်မြို့,
    # English Wikipedia Myawaddy / Kawkareik /
    # Moei River): district/township joins,
    # bridge/river/range phrases and spelling
    # variants spoken, voice only.
    cases = {
        "Myawaddy District": "မြဝတီခရိုင်",
        "Myawaddi Township": "မြဝတီမြို့နယ်",
        "Myawadi": "မြဝတီ",
        "Myawady": "မြဝတီ",
        "administrative seat is the town of Myawaddy":
            "ရုံးစိုက်ရာမြို့က မြဝတီမြို့",
        "only township in Myawaddy District":
            "မြဝတီခရိုင်ရဲ့ တစ်ခုတည်းသော မြို့နယ်",
        "Kawkareik District": "ကော့ကရိတ်ခရိုင်",
        "Kawkarike": "ကော့ကရိတ်",
        "Kawkaraik Township": "ကော့ကရိတ်မြို့နယ်",
        "capital of Kawkaraik District and Kawkaraik Township":
            "ကော့ကရိတ်ခရိုင်နဲ့ ကော့ကရိတ်မြို့နယ်ရဲ့ ရုံးစိုက်ရာမြို့",
        "Kyain Seikgyi Township":
            "ကြာအင်းဆိပ်ကြီးမြို့နယ်",
        "Hlaingbwe Township": "လှိုင်းဘွဲ့မြို့နယ်",
        "Mae Sot": "မဲဆောက်",
        "Moei River": "သောင်ရင်းမြစ်",
        "Thaungyin River": "သောင်ရင်းမြစ်",
        "Thai-Myanmar Friendship Bridge":
            "ထိုင်း မြန်မာ ချစ်ကြည်ရေးတံတား",
        "Thai–Myanmar Friendship Bridge":
            "ထိုင်း မြန်မာ ချစ်ကြည်ရေးတံတား",
        "second Thai-Myanmar Friendship Bridge":
            "ဒုတိယ ထိုင်း မြန်မာ ချစ်ကြည်ရေးတံတား",
        "Myawaddy-Mae Sot Friendship Bridge":
            "မြဝတီ မဲဆောက် ချစ်ကြည်ရေးတံတား",
        "Dawna Range": "ဒေါနတောင်တန်း",
        "Dawna Mountains": "ဒေါနတောင်တန်း",
        "border town in Kayin State":
            "ကရင်ပြည်နယ်က နယ်စပ်မြို့",
        "most important trading point between Myanmar and Thailand":
            "မြန်မာနဲ့ ထိုင်းကြား အရေးအကြီးဆုံး ကုန်သွယ်ရေးနေရာ",
        "Myawaddy District Hospital":
            "မြဝတီခရိုင်ဆေးရုံကြီး",
        "Asian Highway 1": "အာရှအဝေးပြေးလမ်း တစ်",
        "East-West Economic Corridor":
            "အရှေ့အနောက်စီးပွားရေးစင်္ကြံ",
        "Tak Province": "တက်ခ်ပြည်နယ်",
        "170 km east of Mawlamyine":
            "တစ်ရာခုနစ်ဆယ် ကီလိုမီတာ မော်လမြိုင်ရဲ့ အရှေ့ဘက်",
        "426 km northwest of Bangkok":
            "လေးရာနှစ်ဆယ့်ခြောက် ကီလိုမီတာ ဘန်ကောက်ရဲ့ အနောက်မြောက်ဘက်",
        "မြဝတီ ခရိုင်": "မြဝတီခရိုင်",
        "မြဝတီမြိုး": "မြဝတီမြို့",
        "ကော့ကရိတ် မြို့နယ်": "ကော့ကရိတ်မြို့နယ်",
        "ကော့ကရိတ်မြိုး": "ကော့ကရိတ်မြို့",
        "ကြာအင်း ဆိပ်ကြီး": "ကြာအင်းဆိပ်ကြီး",
        "စုကလိ မြို့": "စုကလိမြို့",
        "ဝေါလေ မြိုင်": "ဝေါလေမြိုင်",
        "သောင်ရင်း မြစ်": "သောင်ရင်းမြစ်",
        "ဒေါန တောင်စဉ်": "ဒေါနတောင်စဉ်",
        "သင်္ကန်း ညီနောင်": "သင်္ကန်းညီနောင်",
        "ထိုင်း-မြန်မာ ချစ်ကြည်ရေး တံတား":
            "ထိုင်း မြန်မာ ချစ်ကြည်ရေးတံတား",
        "မဲဆောက် မြို့": "မဲဆောက်မြို့",
        "39 miles": "သုံးဆယ့်ကိုး မိုင်",
        "3,717 feet": "သုံးထောင့်ခုနစ်ရာဆယ့်ခုနစ် ပေ",
    }
    for given, spoken in cases.items():
        result = normalize(given)
        assert result.voice == spoken, (given, result.voice)
        assert result.screen == given, (given, result.screen)
    # Guards: unverified names stay Latin,
    # earlier rounds intact.
    assert normalize("Sukali").voice == "Sukali"
    assert normalize("Waw Lay").voice == "Waw Lay"
    assert normalize("Lay Kay Kaw").voice == "Lay Kay Kaw"
    assert normalize("Laukkai District").voice == \
        "လောက်ကိုင်ခရိုင်"
    assert normalize("ပထမဆုံး").voice == "ပထမဆုံး"
