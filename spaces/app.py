"""Gradio UI for the free Hugging Face ZeroGPU deployment option."""

from __future__ import annotations

import io
import logging
import sys
from pathlib import Path

import gradio as gr
import spaces
from PIL import Image

BACKEND_DIR = Path(__file__).resolve().parents[1] / "backend"
sys.path.insert(0, str(BACKEND_DIR))

from predict import MAX_IMAGE_PIXELS, load_model, predict_disease  # noqa: E402
from recommendations import generate_recommendation  # noqa: E402

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def _to_png_bytes(image: Image.Image) -> bytes:
    if image.width * image.height > MAX_IMAGE_PIXELS:
        raise ValueError("The image is too large. Please choose an image under 40 megapixels.")
    buffer = io.BytesIO()
    image.convert("RGB").save(buffer, format="PNG")
    return buffer.getvalue()


def _prediction_markdown(predictions: list[dict]) -> str:
    lines = [
        f"{index}. **{item['label'].replace('_', ' ')}** — {item['score']:.1%}"
        for index, item in enumerate(predictions, start=1)
    ]
    return "\n".join(lines)


@spaces.GPU
def classify_leaf(image: Image.Image | None):
    if image is None:
        return None, "Please upload a clear crop leaf image."

    try:
        # Load lazily inside the leased GPU context; the model isn't downloaded
        # or initialized until an authorized judge submits an image.
        load_model()
        predictions = predict_disease(_to_png_bytes(image))
        return predictions, _prediction_markdown(predictions)
    except ValueError as exc:
        return None, str(exc)
    except Exception as exc:
        logger.warning("Leaf classification failed (%s).", type(exc).__name__)
        return None, "The image model is temporarily unavailable. Please try again later."


def make_recommendation(predictions: list[dict] | None, language: str) -> str:
    if not predictions:
        return "Upload an image and run the analysis to see crop guidance."

    try:
        result = generate_recommendation(predictions, language)
        return result["recommendation"]
    except Exception as exc:
        logger.warning("Recommendation generation failed (%s).", type(exc).__name__)
        return "Guidance is temporarily unavailable. Please consult a local KVK or agricultural expert."


with gr.Blocks(title="KrishiSathi AI") as demo:
    gr.Markdown(
        "# 🌱 KrishiSathi AI\n"
        "Upload a crop leaf photo to explore possible diseases and practical next steps. "
        "Available in English, ಕನ್ನಡ, and हिन्दी."
    )
    gr.Markdown(
        "AI results are possibilities, not confirmed diagnoses. Photos taken in real fields "
        "may differ from the controlled images used to train the model. Consult a KVK or "
        "qualified agricultural expert before acting on treatment advice."
    )

    with gr.Row():
        image = gr.Image(
            label="Crop leaf photo",
            type="pil",
            sources=["upload", "webcam"],
            image_mode="RGB",
        )
        language = gr.Dropdown(
            choices=[("English", "en"), ("ಕನ್ನಡ (Kannada)", "kn"), ("हिन्दी (Hindi)", "hi")],
            value="en",
            label="Guidance language",
        )

    analyze = gr.Button("Analyze leaf", variant="primary")
    predictions_state = gr.State(value=None)
    predictions_output = gr.Markdown(label="Top possibilities")
    recommendations_output = gr.Markdown(label="Crop guidance")

    analyze.click(
        classify_leaf,
        inputs=image,
        outputs=[predictions_state, predictions_output],
        api_name=False,
    ).then(
        make_recommendation,
        inputs=[predictions_state, language],
        outputs=recommendations_output,
        api_name=False,
    )


if __name__ == "__main__":
    demo.queue(default_concurrency_limit=1).launch()
