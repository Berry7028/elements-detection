from huggingface_hub import hf_hub_download
from ultralytics import YOLO
from app.core.config import get_settings
import logging

logger = logging.getLogger(__name__)
settings = get_settings()


class ModelService:
    _model: YOLO | None = None

    @classmethod
    def get_model(cls) -> YOLO:
        """Get or load the YOLO model (singleton pattern)."""
        if cls._model is None:
            logger.info(f"Loading model from Hugging Face: {settings.MODEL_REPO_ID}")
            try:
                model_path = hf_hub_download(
                    repo_id=settings.MODEL_REPO_ID,
                    filename=settings.MODEL_FILENAME,
                )
                cls._model = YOLO(model_path)
                logger.info("Model loaded successfully")
            except Exception as e:
                logger.error(f"Failed to load model: {e}")
                raise
        return cls._model

    @classmethod
    def predict(cls, image_path: str, conf_threshold: float = 0.25):
        """Run prediction on an image."""
        model = cls.get_model()
        results = model.predict(image_path, conf=conf_threshold)
        return results
