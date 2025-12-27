from fastapi import APIRouter, HTTPException
from ..schemas import NasaSearchResponse, NasaSearchItem
import requests

router = APIRouter()

NASA_SEARCH_URL = "https://images-api.nasa.gov/search"
NASA_ASSET_URL = "https://images-api.nasa.gov/asset/{}"  # {nasa_id}


@router.get("/search", response_model=NasaSearchResponse)
def search(q: str, media_type: str = "image", page: int = 1):
    try:
        r = requests.get(NASA_SEARCH_URL, params={"q": q, "media_type": media_type, "page": page}, timeout=15)
        r.raise_for_status()
        data = r.json()
        collection = data.get("collection", {})
        items = collection.get("items", [])
        out_items = []
        for it in items:
            data0 = (it.get("data") or [{}])[0]
            links0 = (it.get("links") or [{}])
            thumb = None
            for ln in links0:
                if ln.get("rel") == "preview" or ln.get("render") == "image":
                    thumb = ln.get("href")
                    break
            nasa_id = data0.get("nasa_id") or data0.get("id") or ""
            out_items.append(NasaSearchItem(
                id=nasa_id,
                title=data0.get("title", nasa_id),
                description=data0.get("description"),
                preview_url=thumb,
                asset_manifest_url=NASA_ASSET_URL.format(nasa_id) if nasa_id else None,
            ))
        total = collection.get("metadata", {}).get("total_hits", len(out_items))
        return NasaSearchResponse(total=total, items=out_items)
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"NASA API error: {e}")
