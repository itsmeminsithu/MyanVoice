"""MyanVoice Hugging Face Space (ZeroGPU-ready).

Deploy: create a Space (Gradio, ZeroGPU hardware), upload this folder.
Runs VoxCPM2 on the Space GPU instead of the shared public demo queue.
"""
import gradio as gr

try:
    import spaces  # ZeroGPU decorator, present on HF Spaces
except ImportError:
    class spaces:  # local fallback
        @staticmethod
        def GPU(fn):
            return fn

from myanvoice.export import export_narration
from myanvoice.voices import VOICES


@spaces.GPU
def generate(text, voice):
    result = export_narration(text, "exports", voice=voice, engine="local", takes=1)
    return result["mp3"], result["srt"]


demo = gr.Interface(
    fn=generate,
    inputs=[gr.Textbox(label="မြန်မာစာ", lines=5),
            gr.Dropdown(choices=list(VOICES), value="narrator_male", label="အသံ")],
    outputs=[gr.Audio(label="အသံ"), gr.File(label="စာတန်းထိုး .srt")],
    title="MyanVoice — မြန်မာအသံ",
)

if __name__ == "__main__":
    demo.launch()
