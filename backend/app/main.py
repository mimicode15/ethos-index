from contextlib import asynccontextmanager
from typing import Optional
from urllib.parse import quote_plus

from fastapi import Depends, FastAPI, File, HTTPException, Query, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from . import load_brands, ocr
from .database import Base, SessionLocal, engine, get_db
from .models import Brand, Material
from .rubric import METHODOLOGY_VERSION, RUBRIC, WEIGHTS
from .scoring import THRIFT_BONUS, fabric_adjustment, fabric_only_score, final_score
from .seed import seed_if_empty


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        seed_if_empty(db)
        empty = db.scalar(select(func.count()).select_from(Brand)) == 0
    if empty:
        load_brands.run(quiet=True)
    yield


app = FastAPI(title='Ethos Index API', lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=['*'], allow_methods=['*'], allow_headers=['*'])


def brand_out(b: Brand, include_sources: bool = False) -> dict:
    d = {
        'id': b.id,
        'name': b.name,
        'ethos_score': b.ethos_score,
        'labor_score': b.labor_score,
        'material_score': b.material_score,
        'transparency_score': b.transparency_score,
        'affordability_tier': b.affordability_tier,
        'tier_note': b.tier_note,
        'category': b.category,
        'website': b.website,
        'summary_notes': b.summary_notes,
        'confidence_label': b.confidence_label,
        'methodology_version': b.methodology_version,
        'reviewed_on': b.reviewed_on,
        'thrifted_score': min(100, b.ethos_score + THRIFT_BONUS),
    }
    if include_sources:
        d['sources'] = [
            {
                'pillar': s.pillar,
                'item': s.item,
                'claim_summary': s.claim_summary,
                'source_url': s.source_url,
                'accessed_on': s.accessed_on,
            }
            for s in b.sources
        ]
    return d


@app.get('/')
def health():
    return {'status': 'ok', 'app': 'Ethos Index'}


@app.get('/methodology')
def methodology():
    return {
        'version': METHODOLOGY_VERSION,
        'formula': 'Ethos Score = 40% Labor & Wages + 35% Material Sustainability + 25% Environmental Transparency',
        'pillars': [
            {
                'key': key,
                'title': spec['title'],
                'weight_pct': int(WEIGHTS[key] * 100),
                'items': [{'label': i['label'], 'points': i['points']} for i in spec['items']],
                'penalty': spec.get('penalty_label'),
            }
            for key, spec in RUBRIC.items()
        ],
        'tiers': [
            'Tier 1: under 25 USD average item price',
            'Tier 2: 25 to 65 USD',
            'Tier 3: 65 USD and up',
        ],
        'thrift_bonus': THRIFT_BONUS,
        'disclaimers': [
            'Scores reflect publicly available information as of each brand review date. They are an educational guide, not a certification.',
            'A point is awarded only when we can cite a public source. No public evidence found means no points, not proof of wrongdoing.',
            'Scores are never sold or changed for payment.',
            'Brands can request corrections. Use Report an error on any brand page.',
        ],
    }


@app.get('/brands')
def list_brands(
    query: str = Query('', max_length=100),
    tier: Optional[int] = Query(None, ge=1, le=3),
    min_score: Optional[int] = Query(None, ge=0, le=100),
    db: Session = Depends(get_db),
):
    stmt = select(Brand)
    if query:
        like = '%' + query + '%'
        stmt = stmt.where(Brand.name.ilike(like) | Brand.aliases.ilike(like))
    if tier:
        stmt = stmt.where(Brand.affordability_tier == tier)
    if min_score is not None:
        stmt = stmt.where(Brand.ethos_score >= min_score)
    stmt = stmt.order_by(Brand.ethos_score.desc())
    return [brand_out(b) for b in db.scalars(stmt).all()]


@app.get('/brands/{brand_id}')
def get_brand(brand_id: int, db: Session = Depends(get_db)):
    b = db.get(Brand, brand_id)
    if not b:
        raise HTTPException(404, 'Brand not found')
    return brand_out(b, include_sources=True)


@app.get('/brands/{brand_id}/alternatives')
def alternatives(brand_id: int, db: Session = Depends(get_db)):
    b = db.get(Brand, brand_id)
    if not b:
        raise HTTPException(404, 'Brand not found')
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


@app.get('/resale-links')
def resale_links(brand: str = Query(..., min_length=1, max_length=100), garment: str = Query('', max_length=60)):
    q = quote_plus((brand + ' ' + garment).strip())
    return {
        'depop': 'https://www.depop.com/search/?q=' + q,
        'poshmark': 'https://poshmark.com/search?query=' + q + '&type=listings',
        'ebay': 'https://www.ebay.com/sch/i.html?_nkw=' + q + '&LH_BIN=1',
    }


def _lookup(db: Session) -> dict:
    lookup = {}
    for b in db.scalars(select(Brand)).all():
        lookup[b.name.lower()] = b.id
        for alias in filter(None, (a.strip().lower() for a in b.aliases.split(','))):
            lookup[alias] = b.id
    return lookup


def _scan_result(parsed: dict, db: Session) -> dict:
    weights = {m.fiber_name: m.sustainability_weight for m in db.scalars(select(Material)).all()}
    fabrics = parsed['fabrics']
    adj = fabric_adjustment(fabrics, weights)
    brand = db.get(Brand, parsed['brand_id']) if parsed['brand_id'] else None
    if brand:
        base, is_estimate = brand.ethos_score, False
    else:
        base, is_estimate = fabric_only_score(fabrics, weights), True
        adj = 0.0
    return {
        'brand': brand_out(brand) if brand else None,
        'brand_guess': parsed['brand_guess'],
        'fabrics': fabrics,
        'country': parsed['country'],
        'raw_text': parsed['raw_text'],
        'fabric_adjustment': adj,
        'final_score': final_score(base, adj, thrifted=False),
        'thrifted_final_score': final_score(base, adj, thrifted=True),
        'is_estimate': is_estimate,
    }


class ScanTextIn(BaseModel):
    text: str
    brand_hint: Optional[str] = None


@app.post('/scan/text')
def scan_text(body: ScanTextIn, db: Session = Depends(get_db)):
    # Test the tag parser without a photo or API key.
    return _scan_result(ocr.parse_tag_text(body.text, body.brand_hint, _lookup(db)), db)


@app.post('/scan')
async def scan_image(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not (file.content_type or '').startswith('image/'):
        raise HTTPException(400, 'Upload an image')
    data = await file.read()
    if len(data) > 8_000_000:
        raise HTTPException(413, 'Image too large (max 8 MB)')
    try:
        text, brand_hint = ocr.read_tag_image(data, file.content_type)
    except RuntimeError as e:
        raise HTTPException(503, str(e))
    return _scan_result(ocr.parse_tag_text(text, brand_hint, _lookup(db)), db)