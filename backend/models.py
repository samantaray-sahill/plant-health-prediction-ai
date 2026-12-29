from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    DateTime
)

from datetime import datetime

from database import Base


class PlantObservation(Base):

    __tablename__ = "plant_observations"


    id = Column(
        Integer,
        primary_key=True,
        index=True
    )


    plant_id = Column(
        String,
        index=True,
        nullable=False
    )


    species = Column(
        String,
        nullable=False
    )


    prediction = Column(
        String,
        nullable=False
    )


    confidence = Column(
        Float,
        nullable=False
    )


    status = Column(
        String,
        nullable=False
    )


    image_path = Column(
        String,
        nullable=True
    )


    gradcam_path = Column(
        String,
        nullable=True
    )


    timestamp = Column(
        DateTime,
        default=datetime.now
    )