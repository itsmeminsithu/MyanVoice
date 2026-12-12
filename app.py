"""MyanVoice Studio — type Burmese, pick a voice, export narration audio.

Run:  pip install -e ".[app]"  &&  python app.py
Then open http://localhost:7860

Exports WAV + MP3 + SRT subtitles, ready to drop into an AI video project.
Default engine is the official VoxCPM2 Hugging Face demo (no GPU needed);
only your text and the voice description are sent.
"""

import gradio as gr

from myanvoice.export import VOICE_LABELS, export_narration
from myanvoice.normalize import normalize, split_sentences

CHOICES = [(label, key) for key, label in VOICE_LABELS.items()]


def preview(text: str) -> str:
    if not text.strip():
        return ""
    lines = []
    for sentence in split_sentences(text):
        n = normalize(sentence)
        lines.append(f"SCREEN: {n.screen}\nVOICE:  {n.voice}")
    return "\n\n".join(lines)


def generate(text: str, voice: str, takes: int):
    if not text.strip():
        raise gr.Error("စာသား အရင် ထည့်ပါ။")
    result = export_narration(
        text, out_dir="exports", voice=voice, basename="narration", takes=int(takes))
    return result["mp3"], [result["wav"], result["mp3"], result["srt"], result["manifest"]]


with gr.Blocks(title="MyanVoice Studio") as demo:
    gr.Markdown("# 🇲🇲 MyanVoice Studio\nမြန်မာစာ ထည့်ပါ → အသံ ရွေးပါ → narration audio export လုပ်ပါ။")
    text = gr.Textbox(label="မြန်မာစာ (စာကြောင်း တစ်ကြောင်းချင်း ဖတ်ပေးမယ်)",
                      lines=6, placeholder="ပုဂံ အင်ပါယာဟာ ပထမဆုံး မြန်မာ အင်ပါယာ ဖြစ်ပါတယ်။")
    voice = gr.Dropdown(choices=CHOICES, value="narrator_male", label="အသံ")
    takes = gr.Slider(1, 3, value=1, step=1, label="Takes per sentence (များရင် အသံထွက် ပိုရွေးလို့ရတယ်၊ ပိုကြာတယ်)")
    preview_box = gr.Textbox(label="Screen / Voice preview", lines=6, interactive=False)
    text.change(preview, inputs=text, outputs=preview_box)
    button = gr.Button("🎙️ Generate + Export", variant="primary")
    audio = gr.Audio(label="Narration", type="filepath")
    files = gr.File(label="Download: WAV + MP3 + SRT + manifest", file_count="multiple")
    button.click(generate, inputs=[text, voice, takes], outputs=[audio, files])

if __name__ == "__main__":
    demo.launch()
