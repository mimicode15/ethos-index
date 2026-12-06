from contextlib import asynccontextmanager
from typing import Optional
from urllib.parse import quote_plus

from fastapi import Depends, FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from . import ocr
from .database import Base, SessionLocal, engine, get_db
from .models import Brand, Material
from .scoring import THRIFT_BONUS, fabric_adjustment, fabric_only_score, final_score
from .seed import seed_if_empty


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        seed_if_empty(db)
    yield


app = FastAPI(title="Ethos Index API", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


def brand_out(b: Brand, include_sources: bool = False) -> dict:
    d = {
        "id": b.id,
        "name": b.name,
        "ethos_score": b.ethos_score,
        "labor_score": b.labor_score,
        "material_score": b.material_score,
        "transparency_score": b.transparency_score,
        "affordability_tier": b.affordability_tier,
        "category": b.category,
        "summary_notes": b.summary_notes,
        "confidence_label": b.confidence_label,
        "methodology_version": b.methodology_version,
        "thrifted_score": min(100, b.ethos_score + THRIFT_BONUS),
    }
    if include_sources:
        d["sources"] = [
            {"pillar": s.pillar, "claim_summary": s.claim_summary, "source_url": s.source_url}
            for s in b.sources
        ]
    return d


@app.get("/")
def health():
    return {"status": "ok", "app": "Ethos Index"}


@app.get("/brands")
def list_brands(
    query: str = "",
    tier: Optional[int] = None,
    min_score: Optional[int] = None,
    db: Session = Depends(get_db),
):
    stmt = select(Brand)
    if query:
        like = f"%{query}%"
        stmt = stmt.where(Brand.name.ilike(like) | Brand.aliases.ilike(like))
    if tier:
        stmt = stmt.where(Brand.affordability_tier == tier)
    if min_score is not None:
        stmt = stmt.where(Brand.ethos_score >= min_score)
    stmt = stmt.order_by(Brand.ethos_score.desc())
    return [brand_out(b) for b in db.scalars(stmt).all()]


@app.get("/brands/{brand_id}")
def get_brand(brand_id: int, db: Session = Depends(get_db)):
    b = db.get(Brand, brand_id)
    if not b:
        raise HTTPException(404, "Brand not found")
    return brand_out(b, include_sources=True)


@app.get("/brands/{brand_id}/alternatives")
def alternatives(brand_id: int, db: Session = Depends(get_db)):
    b = db.get(Brand, brand_id)
    if not b:
        raise HTTPException(404, "Brand not found")
    stmt = (
        select(Brand)
        .where(
            Brand.id != b.id,
            Brand.affordability_tier <= b.affordability_tier,
            Brand.ethos_score > b.ethos_score,
        )
        .order_by(Brand.ethos_score.desc())
        .limit(3)
    )
    return [brand_out(x) for x in db.scalars(stmt).all()]


@app.get("/resale-links")
def resale_links(brand: str, garment: str = ""):
    q = quote_plus(f"{brand} {garment}".strip())
    return {
        "depop": f"https://www.depop.com/search/?q={q}",
        "poshmark": f"https://poshmark.com/search?query={q}&type=listings",
        "ebay": f"https://www.ebay.com/sch/i.html?_nkw={q}&LH_BIN=1",
    }


def _lookup(db: Session) -> dict[str, int]:
    lookup: dict[str, int] = {}
    for b in db.scalars(select(Brand)).all():
        lookup[b.name.lower()] = b.id
        for alias in filter(None, (a.strip().lower() for a in b.aliases.split(","))):
            lookup[alias] = b.id
    return lookup


def _scan_result(parsed: dict, db: Session) -> dict:
    weights = {m.fiber_name: m.sustainability_weight for m in db.scalars(select(Material)).all()}
    fabrics = parsed["fabrics"]
    adj = fabric_adjustment(fabrics, weights)
    brand = db.get(Brand, parsed["brand_id"]) if parsed["brand_id"] else None
    if brand:
        base, is_estimate = brand.ethos_score, False
    else:
        base, is_estimate = fabric_only_score(fabrics, weights), True
        adj = 0.0  # already fabric-based
    return {
        "brand": brand_out(brand) if brand else None,
        "brand_guess": parsed["brand_guess"],
        "fabrics": fabrics,
        "country": parsed["country"],
        "raw_text": parsed["raw_text"],
        "fabric_adjustment": adj,
        "final_score": final_score(base, adj, thrifted=False),
        "thrifted_final_score": final_score(base, adj, thrifted=True),
        "is_estimate": is_estimate,
    }


class ScanTextIn(BaseModel):
    text: str
    brand_hint: Optional[str] = None


@app.post("/scan/text")
def scan_text(body: ScanTextIn, db: Session = Depends(get_db)):
    """Test the parser without a photo or API key."""
    return _scan_result(ocr.parse_tag_text(body.text, body.brand_hint, _lookup(db)), db)


@app.post("/scan")
async def scan_image(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not (file.content_type or "").startswith("image/"):
        raise HTTPException(400, "Upload an image")
    data = await file.read()
    if len(data) > 8_000_000:
        raise HTTPException(413, "Image too large (max 8 MB)")
    try:
        text, brand_hint = ocr.read_tag_image(data, file.content_type)
    except RuntimeError as e:
        raise HTTPException(503, str(e))
    return _scan_result(ocr.parse_tag_text(text, brand_hint, _lookup(db)), db)