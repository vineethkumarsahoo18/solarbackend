from fastapi import APIRouter, UploadFile, File, HTTPException
from typing import List
from PIL import Image
from io import BytesIO
import numpy as np
from skimage import feature, filters

router = APIRouter()


@router.post("/detect")
async def detect_features(file: UploadFile = File(...)):
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Only image files are supported")

    content = await file.read()
    img = Image.open(BytesIO(content)).convert("L")  # grayscale
    arr = np.array(img)

    # Simple edge and blob detection as a placeholder for AI assisted detection
    edges = feature.canny(arr, sigma=2.0)
    log = filters.laplace(arr)

    # Create a few coarse clusters: coordinates where edges are strong
    ys, xs = np.where(edges)
    sample = list(zip(xs.tolist()[:: max(1, len(xs)//200) ], ys.tolist()[:: max(1, len(ys)//200) ]))  # subsample to ~200 pts

    return {
        "edges_count": int(edges.sum()),
        "laplace_mean": float(np.mean(log)),
        "samples": sample,
    }
