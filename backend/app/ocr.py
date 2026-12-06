import base64
import json
import os
import re
from typing import Optional

from rapidfuzz import fuzz, process

FIBER_ALIASES = {
    "organic cotton": "organic cotton", "recycled polyester": "recycled polyester",
    "cotton": "cotton", "polyester": "polyester", "elastane": "elastane",
    "spandex": "elastane", "lycra": "elastane", "viscose": "viscose", "rayon": "viscose",
    "lyocell": "lyocell", "tencel": "lyocell", "nylon": "nylon", "polyamide": "nylon",
    "wool": "wool", "linen": "linen", "hemp": "hemp", "acrylic": "acrylic",
}

PCT_BEFORE = re.compile(r"(\d{1,3})\s*%\s*([A-Za-z]+(?: [A-Za-z]+)?)")
PCT_AFTER = re.compile(r"([A-Za-z]+(?: [A-Za-z]+)?)\s*(\d{1,3})\s*%")
COUNTRY = re.compile(r"made in\s+([A-Za-z]+(?: [A-Za-z]+)?)", re.IGNORECASE)

PROMPT = (
    "This is a photo of a clothing tag. Transcribe all printed text exactly. "
    'Respond with ONLY JSON like {"raw_text": "...", "brand": "brand name or null"}.'
)


def normalize_fiber(raw: str) -> Optional[str]:
    s = re.sub(r"[^a-z ]", "", raw.lower()).strip()
    for alias in sorted(FIBER_ALIASES, key=len, reverse=True):
        if alias in s:
            return FIBER_ALIASES[alias]
    return None


def parse_fabrics(text: str) -> dict[str, float]:
    fabrics: dict[str, float] = {}
    for pct, name in PCT_BEFORE.findall(text):
        fiber = normalize_fiber(name)
        if fiber:
            fabrics[fiber] = fabrics.get(fiber, 0) + float(pct)
    if not fabrics:
        for name, pct in PCT_AFTER.findall(text):
            fiber = normalize_fiber(name)
            if fiber:
                fabrics[fiber] = fabrics.get(fiber, 0) + float(pct)
    return fabrics


def parse_country(text: str) -> Optional[str]:
    m = COUNTRY.search(text)
    return m.group(1).title() if m else None


def match_brand(text: Optional[str], lookup: dict[str, int], cutoff: int = 85) -> Optional[int]:
    """lookup maps lowercase brand name/alias -> brand id."""
    if not text:
        return None
    best_id, best_score = None, 0.0
    candidates = [text] + [ln.strip() for ln in text.splitlines() if ln.strip()]
    for c in candidates:
        hit = process.extractOne(c.lower(), list(lookup.keys()),
                                 scorer=fuzz.WRatio, score_cutoff=cutoff)
        if hit and hit[1] > best_score:
            best_id, best_score = lookup[hit[0]], hit[1]
    return best_id


def parse_tag_text(text: str, brand_hint: Optional[str], lookup: dict[str, int]) -> dict:
    return {
        "brand_id": match_brand(brand_hint or text, lookup),
        "brand_guess": brand_hint,
        "fabrics": parse_fabrics(text),
        "country": parse_country(text),
        "raw_text": text,
    }


def read_tag_image(image_bytes: bytes, media_type: str) -> tuple[str, Optional[str]]:
    """Ask Claude to transcribe the tag. Returns (raw_text, brand_hint)."""
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        raise RuntimeError("ANTHROPIC_API_KEY is not set in backend/.env")
    import anthropic

    client = anthropic.Anthropic(api_key=api_key)
    resp = client.messages.create(
        model=os.getenv("ANTHROPIC_MODEL", "claude-haiku-5-5"),
        max_tokens=500,
        messages=[{"role": "user", "content": [
            {"type": "image", "source": {
                "type": "base64", "media_type": media_type,
                "data": base64.b64encode(image_bytes).decode()}},
            {"type": "text", "text": PROMPT},
        ]}],
    )
    out = "".join(b.text for b in resp.content if b.type == "text")
    out = re.sub(r"^```(?:json)?|```$", "", out.strip(), flags=re.MULTILINE).strip()
    try:
        data = json.loads(out)
        return data.get("raw_text", ""), data.get("brand")
    except json.JSONDecodeError:
        return out, None