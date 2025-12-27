from sqlalchemy import Column, Integer, String, Float, DateTime, Text
from sqlalchemy.sql import func

from .database import Base


class Annotation(Base):
    __tablename__ = "annotations"

    id = Column(Integer, primary_key=True, index=True)
    image_id = Column(String(128), index=True, nullable=False)  # can be NASA id, URL, or local tile id
    x = Column(Float, nullable=False)  # normalized [0,1]
    y = Column(Float, nullable=False)  # normalized [0,1]
    label = Column(String(64), nullable=False)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)


class TiledImage(Base):
    __tablename__ = "tiled_images"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    key = Column(String(200), unique=True, nullable=False)  # folder name under tiles/
    width = Column(Integer, nullable=False)
    height = Column(Integer, nullable=False)
    dzi_path = Column(String(300), nullable=False)  # relative path served from /tiles
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
