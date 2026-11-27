"""
KrishiSathi AI – Image Classification Module

Uses a Hugging Face image-classification pipeline backed by
a PlantVillage-trained ResNet-18 model.

The model ID is read from the MODEL_ID environment variable so it
can be swapped without code changes:
  MODEL_ID=neghani/plantvillage-resnet18  (default)

IMPORTANT: This model was trained on controlled PlantVillage images.
Performance on real farm photographs varies. Results are possibilities,
not medical or agronomic diagnoses.
"""

import io
import logging
import os
from typing import Optional

from PIL import Image, UnidentifiedImageError

logger = logging.getLogger(__name__)

# ── Global pipeline (loaded once at startup) ───────────────────────────────────
_pipeline = None
_model_id: str = ""
_model_load_error: Optional[str] = None
SUPPORTED_IMAGE_FORMATS = {"JPEG", "PNG", "WEBP", "GIF"}
MAX_IMAGE_PIXELS = 40_000_000


def load_model() -> None:
    """
    Loads the Hugging Face image-classification pipeline.
    Called once during application startup (see lifespan in main.py).
    Raises RuntimeError if the model cannot be loaded.
    """
    global _pipeline, _model_id, _model_load_error

    model_id = os.getenv("MODEL_ID", "neghani/plantvillage-resnet18")
    if _pipeline is not None and _model_id == model_id:
        return
    _model_id = model_id

    try:
        # Import here so the rest of the app can still import predict.py
        # even if transformers isn't installed yet (useful for unit tests).
        from transformers import pipeline as hf_pipeline
        import torch

        device = 0 if torch.cuda.is_available() else -1
        logger.info("Loading model '%s' on device=%d …", model_id, device)

        _pipeline = hf_pipeline(
            "image-classification",
            model=model_id,
            top_k=3,
            device=device,
        )
        _model_load_error = None
        logger.info("Model '%s' loaded successfully.", model_id)

    except Exception as exc:
        _pipeline = None
        _model_load_error = (
            f"Could not load model '{model_id}'. "
            f"Error: {exc}. "
            "Make sure you have an internet connection the first time the backend starts "
            "(the model is downloaded from Hugging Face and cached locally). "
            "If the problem persists, check the MODEL_ID environment variable."
        )
        logger.error(_model_load_error)
        raise RuntimeError(_model_load_error) from exc


def predict_disease(image_bytes: bytes) -> list[dict]:
    """
    Runs the image classifier on raw image bytes.

    Args:
        image_bytes: Raw bytes of the uploaded image file.

    Returns:
        A list of up to 3 dicts: [{"label": str, "score": float}, …]
        Scores are raw model softmax outputs – they indicate relative
        confidence between classes, not an absolute probability of disease.

    Raises:
        RuntimeError: If the model was not loaded or failed to load.
        ValueError: If the image cannot be opened.
    """
    global _pipeline, _model_load_error

    # Validate the file contents before checking model availability so malformed
    # uploads consistently produce a client error, even during model startup.
    try:
        with Image.open(io.BytesIO(image_bytes)) as probe:
            if probe.format not in SUPPORTED_IMAGE_FORMATS:
                raise ValueError("Unsupported image format.")
            if probe.width * probe.height > MAX_IMAGE_PIXELS:
                raise ValueError("Image dimensions exceed the supported limit.")
            probe.verify()

        with Image.open(io.BytesIO(image_bytes)) as uploaded_image:
            uploaded_image.load()
            image = uploaded_image.convert("RGB")
    except ValueError:
        raise
    except (
        UnidentifiedImageError,
        OSError,
        SyntaxError,
        Image.DecompressionBombError,
        Image.DecompressionBombWarning,
    ) as exc:
        raise ValueError("Invalid or unreadable image.") from exc

    if _pipeline is None:
        error_msg = _model_load_error or "Model is not loaded. Please restart the backend."
        raise RuntimeError(error_msg)

    # Run prediction
    try:
        results = _pipeline(image)
    except Exception as exc:
        logger.exception("Pipeline inference failed")
        raise RuntimeError("Model inference failed.") from exc

    # Normalise output format
    predictions = []
    for item in results:
        label = item.get("label", "Unknown")
        score = float(item.get("score", 0.0))
        predictions.append({"label": label, "score": score})

    logger.info("Predictions: %s", predictions)
    return predictions
