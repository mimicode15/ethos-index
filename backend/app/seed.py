from sqlalchemy import func, select

from .database import Base, SessionLocal, engine
from .models import Brand, BrandSource, Material
from .scoring import ethos_from_pillars
# Draft weights (0-100, higher = lower impact). Document and source these on Day 2.
MATERIALS = [
    ("organic cotton", 85, True, "Wash cool and air dry to extend life."),
    ("hemp", 85, True, "Gets softer with every wash."),
    ("linen", 80, True, "Wash cool; it softens over time."),
    ("lyocell", 80, True, "Gentle cycle, low heat."),
    ("wool", 65, True, "Spot clean and air out instead of washing often."),
    ("recycled polyester", 60, False, "Use a microfiber-catching wash bag."),
    ("cotton", 55, True, "Wash cool and line dry."),
    ("viscose", 40, True, "Check the tag; many viscose pieces are delicate."),
    ("elastane", 30, False, "Avoid high heat; it breaks down elastic fibers."),
    ("polyester", 25, False, "Use a microfiber-catching wash bag."),
    ("nylon", 25, False, "Wash cold, use a wash bag."),
    ("acrylic", 15, False, "Wash cold; it sheds microfibers."),
]

# FICTIONAL demo brands for development only. Replace with researched, cited data on Day 2.
DEMO_BRANDS = [
    dict(name="Maple & Thread", aliases="maple and thread", tier=2, cat="Basics", l=82, m=78, t=85),
    dict(name="Pebble Tees", aliases="pebble", tier=1, cat="Basics", l=70, m=66, t=60),
    dict(name="Juniper Denim Co.", aliases="juniper denim,juniper", tier=3, cat="Denim", l=74, m=70, t=66),
    dict(name="Rowan Basics", aliases="rowan", tier=1, cat="Basics", l=58, m=52, t=61),
    dict(name="Hollis Outerwear", aliases="hollis", tier=3, cat="Outerwear", l=40, m=45, t=50),
    dict(name="Quickfit Active", aliases="quickfit", tier=1, cat="Activewear", l=35, m=28, t=40),
    dict(name="Fastline", aliases="fast line", tier=1, cat="Trends", l=22, m=18, t=30),
]


def seed_if_empty(db) -> None:
    if db.scalar(select(func.count()).select_from(Material)) == 0:
        for name, weight, bio, tip in MATERIALS:
            db.add(Material(fiber_name=name, sustainability_weight=weight,
                            biodegradable=bio, care_tip=tip))
    if db.scalar(select(func.count()).select_from(Brand)) == 0:
        for b in DEMO_BRANDS:
            brand = Brand(
                name=b["name"], aliases=b["aliases"],
                labor_score=b["l"], material_score=b["m"], transparency_score=b["t"],
                ethos_score=ethos_from_pillars(b["l"], b["m"], b["t"]),
                affordability_tier=b["tier"], category=b["cat"],
                summary_notes="Fictional demo brand for development.",
                confidence_label="Demo data",
            )
            brand.sources.append(BrandSource(
                pillar="all",
                claim_summary="Demo data. Replace with researched, cited sources.",
                source_url="https://example.com",
            ))
            db.add(brand)
    db.commit()


if __name__ == "__main__":
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as session:
        seed_if_empty(session)
    print("Seeded.")