from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List

from ..database import get_db
from .. import models
from ..schemas import AnnotationCreate, AnnotationRead

router = APIRouter()


@router.post("/", response_model=AnnotationRead)
def create_annotation(payload: AnnotationCreate, db: Session = Depends(get_db)):
    row = models.Annotation(
        image_id=payload.image_id,
        x=payload.x,
        y=payload.y,
        label=payload.label,
        notes=payload.notes,
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return AnnotationRead.model_validate(row)


@router.get("/", response_model=List[AnnotationRead])
def list_annotations(
    image_id: str = Query(..., description="Filter by image id/url/local key"),
    db: Session = Depends(get_db),
):
    rows = db.query(models.Annotation).filter(models.Annotation.image_id == image_id).order_by(models.Annotation.id.asc()).all()
    return [AnnotationRead.model_validate(r) for r in rows]


@router.delete("/{annotation_id}")
def delete_annotation(annotation_id: int, db: Session = Depends(get_db)):
    row = db.query(models.Annotation).filter(models.Annotation.id == annotation_id).first()
    if not row:
        raise HTTPException(status_code=404, detail="Annotation not found")
    db.delete(row)
    db.commit()
    return {"ok": True}
