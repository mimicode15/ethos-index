from sqlalchemy import func, select

from .database import Base, SessionLocal, engine
from .models import Material

# Draft weights from 0 to 100 (higher means lower impact). Cite sources for these before launch.
MATERIALS = [
    ('organic cotton', 85, True, 'Wash cool and air dry to extend life.'),
    ('hemp', 85, True, 'Gets softer with every wash.'),
    ('linen', 80, True, 'Wash cool; it softens over time.'),
    ('lyocell', 80, True, 'Gentle cycle, low heat.'),
    ('wool', 65, True, 'Spot clean and air out instead of washing often.'),
    ('recycled polyester', 60, False, 'Use a microfiber-catching wash bag.'),
    ('cotton', 55, True, 'Wash cool and line dry.'),
    ('viscose', 40, True, 'Check the tag; many viscose pieces are delicate.'),
    ('elastane', 30, False, 'Avoid high heat; it breaks down elastic fibers.'),
    ('polyester', 25, False, 'Use a microfiber-catching wash bag.'),
    ('nylon', 25, False, 'Wash cold, use a wash bag.'),
    ('acrylic', 15, False, 'Wash cold; it sheds microfibers.'),
]


def seed_if_empty(db) -> None:
    if db.scalar(select(func.count()).select_from(Material)) == 0:
        for name, weight, bio, tip in MATERIALS:
            db.add(Material(fiber_name=name, sustainability_weight=weight,
                            biodegradable=bio, care_tip=tip))
        db.commit()


if __name__ == '__main__':
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as session:
        seed_if_empty(session)
    print('Seeded materials.')