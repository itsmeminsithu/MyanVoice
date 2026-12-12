"""Example: Burmese documentary narration with MyanVoice (GPU required)."""

from myanvoice.tts import MyanVoice

SCRIPT = (
    "ပုဂံ အင်ပါယာဟာ ပထမဆုံး မြန်မာ အင်ပါယာ ဖြစ်ပါတယ်။ "
    "အနော်ရထာမင်းဟာ 1044 ခုနှစ်မှာ နန်းတက်ခဲ့ပါတယ်။ "
    "ဒါကြောင့် ပုဂံဟာ မြန်မာ့ သမိုင်းရဲ့ အစ ဖြစ်လာခဲ့ပါတယ်။"
)

if __name__ == "__main__":
    tts = MyanVoice()
    print(tts.speak(SCRIPT, "bagan_narration.wav"))
