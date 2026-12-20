METHODOLOGY_VERSION = 'v1.0'
WEIGHTS = {'labor': 0.40, 'material': 0.35, 'environment': 0.25}
PILLARS = ('labor', 'material', 'environment')

RUBRIC = {
    'labor': {
        'title': 'Labor & Wages',
        'items': [
            {'key': 'labor_supplier_list', 'points': 20,
             'label': 'Publishes a supplier or factory list (names and locations)'},
            {'key': 'labor_living_wage', 'points': 20,
             'label': 'Public living-wage commitment with progress reporting'},
            {'key': 'labor_third_party', 'points': 20,
             'label': 'Independent labor certification or multi-stakeholder membership covering a meaningful share of production'},
            {'key': 'labor_worker_voice', 'points': 15,
             'label': 'Worker grievance channel or binding freedom-of-association agreement'},
            {'key': 'labor_remediation', 'points': 15,
             'label': 'Publishes audit findings or remediation results'},
            {'key': 'labor_code_of_conduct', 'points': 10,
             'label': 'Public supplier code of conduct covering child and forced labor'},
        ],
        'penalty_key': 'labor_penalty',
        'penalty_label': 'Deduct 10, 20, or 30 points for a documented violation in a credible report within the last 3 years (source required).',
    },
    'material': {
        'title': 'Material Sustainability',
        'items': [
            {'key': 'mat_preferred_fiber_pct', 'points': 30, 'tiered': True,
             'label': 'Reported share of products made with preferred fibers (organic, recycled, or certified): 50% or more earns 30, 20 to 49% earns 20, 1 to 19% earns 10'},
            {'key': 'mat_virgin_synthetics_plan', 'points': 20,
             'label': 'Public target or plan to reduce virgin fossil-based synthetics'},
            {'key': 'mat_certified', 'points': 15,
             'label': 'Uses recognized material standards (such as GOTS, RWS, GRS or RCS) with disclosure'},
            {'key': 'mat_circularity', 'points': 20,
             'label': 'Operating take-back, resale, or repair program'},
            {'key': 'mat_durability', 'points': 15,
             'label': 'Published durability standards or a repair or lifetime guarantee'},
        ],
    },
    'environment': {
        'title': 'Environmental Transparency',
        'items': [
            {'key': 'env_emissions', 'points': 25,
             'label': 'Publishes greenhouse gas emissions data'},
            {'key': 'env_validated_target', 'points': 25,
             'label': 'Emissions target independently validated (for example by SBTi)'},
            {'key': 'env_chemicals', 'points': 15,
             'label': 'Public restricted-substances list or chemical-management commitment'},
            {'key': 'env_water', 'points': 10,
             'label': 'Public water policy or water-use reporting'},
            {'key': 'env_annual_report', 'points': 15,
             'label': 'Annual sustainability report with year-over-year data'},
            {'key': 'env_transparency_index', 'points': 10,
             'label': 'Scores at or above the midpoint in the latest Fashion Transparency Index'},
        ],
    },
}

for _pillar, _spec in RUBRIC.items():
    assert sum(i['points'] for i in _spec['items']) == 100, _pillar + ' points must sum to 100'


def parse_flag(value, key, brand, errors):
    s = (value or '').strip().lower()
    if s in ('', '0', 'n', 'no', 'false'):
        return 0
    if s in ('1', 'y', 'yes', 'true'):
        return 1
    errors.append(brand + ': ' + key + ' must be 1 or 0 (got ' + str(value) + ')')
    return 0


def fiber_points(value, key, brand, errors):
    s = (value or '').strip().rstrip('%')
    if s == '':
        return 0
    try:
        pct = float(s)
    except ValueError:
        errors.append(brand + ': ' + key + ' must be a number 0 to 100 (got ' + str(value) + ')')
        return 0
    if pct < 0 or pct > 100:
        errors.append(brand + ': ' + key + ' must be between 0 and 100 (got ' + str(value) + ')')
        return 0
    if pct >= 50:
        return 30
    if pct >= 20:
        return 20
    if pct >= 1:
        return 10
    return 0


def parse_penalty(value, key, brand, errors):
    s = (value or '').strip()
    if s == '':
        return 0
    if s in ('0', '10', '20', '30'):
        return int(s)
    errors.append(brand + ': ' + key + ' must be 0, 10, 20, or 30 (got ' + str(value) + ')')
    return 0


def compute_pillars(row, brand, errors):
    # Returns {'labor': 0-100, 'material': 0-100, 'environment': 0-100}
    scores = {}
    for pillar, spec in RUBRIC.items():
        total = 0
        for item in spec['items']:
            if item.get('tiered'):
                total += fiber_points(row.get(item['key']), item['key'], brand, errors)
            elif parse_flag(row.get(item['key']), item['key'], brand, errors):
                total += item['points']
        penalty = 0
        if spec.get('penalty_key'):
            penalty = parse_penalty(row.get(spec['penalty_key']), spec['penalty_key'], brand, errors)
        scores[pillar] = max(0, min(100, total - penalty))
    return scores