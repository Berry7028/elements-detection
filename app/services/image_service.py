import os
import shutil
import uuid
from pathlib import Path
from typing import List
from fastapi import UploadFile, HTTPException
from PIL import Image
import numpy as np

from app.core.config import get_settings
from app.models.schemas import Detection, BoundingBox

settings = get_settings()


class ImageService:
    @staticmethod
    def ensure_directories():
        """Ensure upload and output directories exist."""
        os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
        os.makedirs(settings.OUTPUT_DIR, exist_ok=True)

    @staticmethod
    def validate_file(file: UploadFile) -> None:
        """Validate uploaded file."""
        if not file.filename:
            raise HTTPException(status_code=400, detail="No filename provided")

        ext = Path(file.filename).suffix.lower()
        if ext not in settings.ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid file type. Allowed: {settings.ALLOWED_EXTENSIONS}",
            )

    @staticmethod
    async def save_upload_file(file: UploadFile) -> str:
        """Save uploaded file to disk."""
        ImageService.ensure_directories()

        file_id = str(uuid.uuid4())
        ext = Path(file.filename).suffix.lower()
        filename = f"{file_id}{ext}"
        file_path = os.path.join(settings.UPLOAD_DIR, filename)

        try:
            with open(file_path, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)
            return file_path
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to save file: {e}")

    @staticmethod
    def process_results(results, image_path: str) -> dict:
        """Process YOLO results and save annotated image."""
        result = results[0]

        # Get original image dimensions
        original_image = Image.open(image_path)
        img_width, img_height = original_image.size

        # Save annotated image
        output_filename = f"annotated_{uuid.uuid4()}.jpg"
        output_path = os.path.join(settings.OUTPUT_DIR, output_filename)

        # Save the result (YOLO will draw bounding boxes)
        result.save(output_path)

        # Extract detection data
        detections = []
        if result.boxes is not None:
            for box in result.boxes:
                cls_id = int(box.cls[0])
                class_name = result.names[cls_id]
                confidence = float(box.conf[0])

                # Get bounding box coordinates
                xyxy = box.xyxy[0].cpu().numpy()
                x1, y1, x2, y2 = xyxy

                bbox = BoundingBox(
                    x=float(x1),
                    y=float(y1),
                    width=float(x2 - x1),
                    height=float(y2 - y1),
                )

                detections.append(
                    Detection(class_name=class_name, confidence=confidence, bbox=bbox)
                )

        return {
            "detections": detections,
            "image_width": img_width,
            "image_height": img_height,
            "annotated_image_url": f"/outputs/{output_filename}",
            "original_image_path": image_path,
        }

    @staticmethod
    def cleanup(file_path: str) -> None:
        """Clean up temporary files."""
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
        except Exception as e:
            print(f"Failed to cleanup file {file_path}: {e}")
