import html
import re
from decimal import Decimal, InvalidOperation

_PRICE_RE = re.compile(r"R\$\s*((?:[0-9]{1,3}(?:\.[0-9]{3})+|[0-9]+)(?:,[0-9]{1,2})?)(?![\d.,])", re.IGNORECASE)
_TAG_RE = re.compile(r"<[^>]+>")

def clean_text(value: str | None) -> str:
    return re.sub(r"\s+", " ", _TAG_RE.sub(" ", html.unescape(value or ""))).strip()

def parse_brl_price(value: str | None) -> Decimal | None:
    """Extract explicit BRL amounts only; never infer from arbitrary digits."""
    match = _PRICE_RE.search(clean_text(value))
    if not match:
        return None
    try:
        return Decimal(match.group(1).replace(".", "").replace(",", ".")).quantize(Decimal("0.01"))
    except InvalidOperation:
        return None
