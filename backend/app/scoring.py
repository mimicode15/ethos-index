THRIFT_BONUS = 25          # documented design choice, explain on the Methodology screen
FABRIC_ADJ_CAP = 10        # fabric can move a brand score by at most +/- 10
DEFAULT_FIBER_WEIGHT = 50  # for fibers not in the materials table


def ethos_from_pillars(labor: int, material: int, transparency: int) -> int:
    return round(0.40 * labor + 0.35 * material + 0.25 * transparency)


def _avg_weight(composition: dict[str, float], weights: dict[str, int]) -> float:
    total = sum(composition.values())
    if total <= 0:
        return DEFAULT_FIBER_WEIGHT
    return sum(
        weights.get(fiber, DEFAULT_FIBER_WEIGHT) * pct for fiber, pct in composition.items()
    ) / total


def fabric_adjustment(composition: dict[str, float], weights: dict[str, int]) -> float:
    if not composition:
        return 0.0
    avg = _avg_weight(composition, weights)
    return round((avg - 50) / 50 * FABRIC_ADJ_CAP, 1)


def fabric_only_score(composition: dict[str, float], weights: dict[str, int]) -> int:
    """Used when the brand isn't indexed: a 'Material Estimate'."""
    return round(_avg_weight(composition, weights))


def final_score(brand_score: float, adjustment: float, thrifted: bool) -> int:
    score = brand_score + adjustment + (THRIFT_BONUS if thrifted else 0)
    return max(0, min(100, round(score)))