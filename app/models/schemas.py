from pydantic import BaseModel
from typing import List


class BoundingBox(BaseModel):
    x: float
    y: float
    width: float
    height: float


class Detection(BaseModel):
    class_name: str
    confidence: float
    bbox: BoundingBox


class DetectionResult(BaseModel):
    detections: List[Detection]
    image_width: int
    image_height: int
    annotated_image_url: str


class ErrorResponse(BaseModel):
    detail: str
