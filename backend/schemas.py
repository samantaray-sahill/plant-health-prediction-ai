from pydantic import BaseModel
from typing import Optional


class PlantObservation(BaseModel):

    plant_id: str

    species: str

    prediction: str

    confidence: float

    status: str

    image_path: Optional[str] = None

    gradcam_path: Optional[str] = None