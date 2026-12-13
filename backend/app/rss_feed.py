import hashlib
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from urllib.parse import urljoin, urlsplit
from app.normalization import clean_text, parse_brl_price

@dataclass(frozen=True)
class FeedOffer:
    external_id: str
    title: str
    url: str
    description: str
    price_brl: str | None
    published_at: str | None

def local(tag):
    return tag.rsplit("}", 1)[-1].lower()

def child(element, name):
    nodes = [c for c in element if local(c.tag) == name]
    if not nodes:
        return ""
    if name == "link":
        node = next((c for c in nodes if c.get("rel", "alternate") == "alternate"), nodes[0])
        return (node.get("href") or "".join(node.itertext())).strip()
    return "".join(nodes[0].itertext()).strip()

def published(value):
    if not value:
        return None
    try:
        stamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        try:
            stamp = parsedate_to_datetime(value)
        except (TypeError, ValueError, OverflowError):
            return None
    if stamp.tzinfo is None:
        stamp = stamp.replace(tzinfo=timezone.utc)
    return stamp.astimezone(timezone.utc).isoformat()

def parse_feed(xml_text: str, feed_url: str) -> list[FeedOffer]:
    # Reject DTDs/entities before parsing untrusted feeds.
    if "<!DOCTYPE" in xml_text.upper() or "<!ENTITY" in xml_text.upper():
        raise ValueError("DTD and entities are not supported")
    root = ET.fromstring(xml_text)
    tag = local(root.tag)
    if tag == "feed":
        entries = [c for c in root if local(c.tag) == "entry"]
    elif tag in ("rss", "rdf"):
        entries = [c for c in root.iter() if local(c.tag) == "item"]
    else:
        raise ValueError("Not an RSS or Atom feed")
    offers = []
    for entry in entries[:2000]:
        title = clean_text(child(entry, "title"))[:500]
        if not title:
            continue
        raw_link = child(entry, "link")
        link = urljoin(feed_url, raw_link) if raw_link else feed_url
        try:
            parsed = urlsplit(link)
            if parsed.scheme not in ("https", "http") or not parsed.hostname or parsed.username or parsed.password:
                continue
        except ValueError:
            continue
        desc = clean_text(child(entry, "description") or child(entry, "summary") or child(entry, "content"))[:10000]
        raw_id = child(entry, "guid") or child(entry, "id") or raw_link or title
        price = parse_brl_price(f"{title} {desc}")
        offers.append(FeedOffer(
            hashlib.sha256(raw_id.encode()).hexdigest()[:32], title, link, desc,
            str(price) if price is not None else None,
            published(child(entry, "pubdate") or child(entry, "published") or child(entry, "updated"))
        ))
    return offers
