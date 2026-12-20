import csv
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path

from sqlalchemy import select

from .database import Base, SessionLocal, engine
from .models import Brand, BrandSource
from .rubric import METHODOLOGY_VERSION, PILLARS, compute_pillars, parse_penalty
from .scoring import ethos_from_pillars

DATA_DIR = Path(__file__).resolve().parent.parent / 'data'


def _g(row, key):
    return (row.get(key) or '').strip()


def _read(path, key):
    if not path.exists():
        return []
    with path.open(newline='', encoding='utf-8-sig') as f:
        rows = list(csv.DictReader(f))
    clean = []
    for r in rows:
        value = _g(r, key)
        if value and not value.upper().startswith('EXAMPLE'):
            clean.append(r)
    return clean


def _valid_date(s):
    try:
        return date.fromisoformat((s or '').strip()) <= date.today()
    except ValueError:
        return False


def run(check_only=False, quiet=False):
    def out(*args):
        if not quiet:
            print(*args)

    errors = []
    warnings = []
    brand_rows = _read(DATA_DIR / 'brands.csv', 'name')
    source_rows = _read(DATA_DIR / 'sources.csv', 'brand')
    if not brand_rows:
        out('No real brands in backend/data/brands.csv yet (EXAMPLE rows are ignored).')
        return False

    names = {}
    for r in brand_rows:
        k = _g(r, 'name').lower()
        if k in names:
            errors.append('Duplicate brand name: ' + _g(r, 'name'))
        names[k] = _g(r, 'name')

    sources = defaultdict(list)
    for i, s in enumerate(source_rows, start=1):
        k = _g(s, 'brand').lower()
        where = 'sources.csv entry ' + str(i) + ' (' + _g(s, 'brand') + ')'
        if k not in names:
            errors.append(where + ': brand name does not match any row in brands.csv')
            continue
        if _g(s, 'pillar') not in PILLARS:
            errors.append(where + ': pillar must be labor, material, or environment')
            continue
        if not _g(s, 'source_url').startswith('http'):
            errors.append(where + ': source_url must start with http')
            continue
        if not _g(s, 'claim_summary'):
            errors.append(where + ': claim_summary is empty')
            continue
        if not _valid_date(_g(s, 'accessed_on')):
            errors.append(where + ': accessed_on must be a past date like 2026-12-20')
            continue
        sources[k].append(s)

    records = []
    for r in brand_rows:
        name = _g(r, 'name')
        k = name.lower()
        scores = compute_pillars(r, name, errors)

        try:
            tier = int(_g(r, 'price_tier'))
            if tier not in (1, 2, 3):
                raise ValueError('bad tier')
        except ValueError:
            errors.append(name + ': price_tier must be 1, 2, or 3')
            tier = 1
        if not _valid_date(_g(r, 'reviewed_on')):
            errors.append(name + ': reviewed_on must be a past date like 2026-12-20')

        penalty = parse_penalty(r.get('labor_penalty'), 'labor_penalty', name, [])
        if penalty > 0 and not any(_g(s, 'item') == 'labor_penalty' for s in sources[k]):
            errors.append(name + ': labor_penalty needs a source row with item = labor_penalty')

        counts = {}
        for p in PILLARS:
            counts[p] = sum(1 for s in sources[k] if _g(s, 'pillar') == p)
        thin = [p for p in PILLARS if counts[p] < 2]
        label = 'Source-Backed' if not thin else 'Limited data'
        if thin:
            warnings.append(name + ': fewer than 2 sources for ' + ', '.join(thin) + ' (labeled Limited data)')

        records.append({
            'row': r, 'name': name, 'tier': tier, 'scores': scores, 'counts': counts,
            'label': label, 'sources': sources[k],
            'ethos': ethos_from_pillars(scores['labor'], scores['material'], scores['environment']),
        })

    out('')
    out('Brand'.ljust(24) + 'Lab  Mat  Env  Ethos  Tier  Sources(L/M/E)  Label')
    for x in records:
        c = x['counts']
        sc = x['scores']
        line = x['name'][:23].ljust(24)
        line += str(sc['labor']).ljust(5) + str(sc['material']).ljust(5) + str(sc['environment']).ljust(5)
        line += str(x['ethos']).ljust(7) + str(x['tier']).ljust(6)
        line += (str(c['labor']) + '/' + str(c['material']) + '/' + str(c['environment'])).ljust(16)
        line += x['label']
        out(line)
    for w in warnings:
        out('WARNING: ' + w)

    if errors:
        print('')
        print('ERRORS (nothing was loaded):')
        for e in errors:
            print(' - ' + e)
        return False
    if check_only:
        out('')
        out('Check passed. Run without --check to load.')
        return True

    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        existing = {b.name.lower(): b for b in db.scalars(select(Brand)).all()}
        keep = set()
        for x in records:
            r = x['row']
            s = x['scores']
            brand = existing.get(x['name'].lower()) or Brand(name=x['name'])
            brand.name = x['name']
            brand.aliases = _g(r, 'aliases').lower()
            brand.category = _g(r, 'category')
            brand.website = _g(r, 'website')
            brand.affordability_tier = x['tier']
            brand.tier_note = _g(r, 'tier_note')
            brand.labor_score = s['labor']
            brand.material_score = s['material']
            brand.transparency_score = s['environment']
            brand.ethos_score = x['ethos']
            brand.summary_notes = _g(r, 'summary_notes')
            brand.confidence_label = x['label']
            brand.methodology_version = METHODOLOGY_VERSION
            brand.reviewed_on = _g(r, 'reviewed_on')
            brand.sources.clear()
            for src in x['sources']:
                brand.sources.append(BrandSource(
                    pillar=_g(src, 'pillar'), item=_g(src, 'item'),
                    claim_summary=_g(src, 'claim_summary'),
                    source_url=_g(src, 'source_url'),
                    accessed_on=_g(src, 'accessed_on'),
                ))
            db.add(brand)
            keep.add(x['name'].lower())
        for key, b in existing.items():
            if key not in keep:
                db.delete(b)
        db.commit()
    out('')
    out('Loaded ' + str(len(records)) + ' brands.')
    return True


if __name__ == '__main__':
    sys.exit(0 if run(check_only='--check' in sys.argv) else 1)