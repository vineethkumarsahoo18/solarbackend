from pathlib import Path
import secrets
from fastapi import APIRouter, UploadFile, File, HTTPException, Depends, Form
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import TiledImage
from ..schemas import TiledImageRead
from ..utils.deepzoom import generate_tiles

BASE_DIR = Path(__file__).resolve().parents[2]
TILES_DIR = BASE_DIR / "tiles"
TILES_DIR.mkdir(parents=True, exist_ok=True)

router = APIRouter()


@router.post("/upload", response_model=TiledImageRead)
async def upload_image(
    file: UploadFile = File(...),
    name: str = Form(None),
    db: Session = Depends(get_db),
):
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Only image files are supported")

    key = secrets.token_hex(8)
    tmp_path = TILES_DIR / f"{key}_src"
    tmp_path.write_bytes(await file.read())

    try:
        out_dir = TILES_DIR / key
        width, height, dzi_path, _files_dir = generate_tiles(tmp_path, out_dir, key)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Tiling failed: {e}")
    finally:
        if tmp_path.exists():
            tmp_path.unlink()

    tiled = TiledImage(
        name=name or file.filename or key,
        key=key,
        width=width,
        height=height,
        dzi_path=str(Path("tiles") / key / f"{key}.dzi"),
    )
    db.add(tiled)
    db.commit()
    db.refresh(tiled)

    return TiledImageRead(
        id=tiled.id,
        name=tiled.name,
        key=tiled.key,
        width=tiled.width,
        height=tiled.height,
        dzi_url=f"/tiles/{key}/{key}.dzi",
    )


@router.get("/list", response_model=list[TiledImageRead])
def list_tiled(db: Session = Depends(get_db)):
    rows = db.query(TiledImage).order_by(TiledImage.created_at.desc()).all()
    return [
        TiledImageRead(
            id=r.id,
            name=r.name,
            key=r.key,
            width=r.width,
            height=r.height,
            dzi_url=f"/tiles/{r.key}/{r.key}.dzi",
        )
        for r in rows
    ]


@router.get("/{key}/manifest")
def get_manifest(key: str, db: Session = Depends(get_db)):
    row = db.query(TiledImage).filter(TiledImage.key == key).first()
    if not row:
        raise HTTPException(status_code=404, detail="Not found")
    return JSONResponse(
        {
            "id": row.id,
            "name": row.name,
            "key": row.key,
            "width": row.width,
            "height": row.height,
            "dzi_url": f"/tiles/{row.key}/{row.key}.dzi",
        }
    )
