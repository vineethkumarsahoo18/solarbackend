from pydantic import BaseModel, Field
from typing import Optional, List


class AnnotationCreate(BaseModel):
    image_id: str = Field(..., description="NASA id, URL, or local tile key")
    x: float = Field(..., ge=0.0, le=1.0)
    y: float = Field(..., ge=0.0, le=1.0)
    label: str
    notes: Optional[str] = None


class AnnotationRead(AnnotationCreate):
    id: int

    class Config:
        from_attributes = True


class TiledImageRead(BaseModel):
    id: int
    name: str
    key: str
    width: int
    height: int
    dzi_url: str

    class Config:
        from_attributes = True


class NasaSearchItem(BaseModel):
    id: str
    title: str
    description: Optional[str]
    preview_url: Optional[str]
    asset_manifest_url: Optional[str]


class NasaSearchResponse(BaseModel):
    total: int
    items: List[NasaSearchItem]
