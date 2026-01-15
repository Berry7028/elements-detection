from fastapi import APIRouter, UploadFile, File, Form, HTTPException

from app.services.model_service import ModelService
from app.services.image_service import ImageService
from app.models.schemas import DetectionResult

router = APIRouter()


@router.post("/detect", response_model=DetectionResult)
async def detect_ui_elements(
    file: UploadFile = File(description="Image file to analyze"),
    conf_threshold: float = Form(0.25),
):
    """
    Detect UI elements in an uploaded image.

    - **file**: Image file (jpg, jpeg, png)
    - **conf_threshold**: Confidence threshold for detections (0.0-1.0, default: 0.25)
    """
    # Validate conf_threshold
    if not 0.0 <= conf_threshold <= 1.0:
        raise HTTPException(status_code=400, detail="conf_threshold must be between 0.0 and 1.0")
    # Validate file
    ImageService.validate_file(file)

    # Save uploaded file
    image_path = await ImageService.save_upload_file(file)

    try:
        # Run inference
        results = ModelService.predict(image_path, conf_threshold=conf_threshold)

        # Process results
        result_data = ImageService.process_results(results, image_path)

        # Clean up uploaded file
        ImageService.cleanup(image_path)

        return DetectionResult(**result_data)

    except Exception as e:
        # Clean up on error
        ImageService.cleanup(image_path)
        raise
