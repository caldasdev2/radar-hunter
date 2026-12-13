import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterable
from app.rss_feed import FeedOffer

DB_PATH = Path(os.getenv("RADAR_DB_PATH", "data/radar-hunter.sqlite3"))
NOW = "strftime('%Y-%m-%dT%H:%M:%fZ','now')"

@contextmanager
def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DB_PATH, timeout=10)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    try:
        with connection:
            yield connection
    finally:
        connection.close()

def init_db():
    with connect() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS sources (
          id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL,
          kind TEXT NOT NULL CHECK(kind='rss'), feed_url TEXT NOT NULL UNIQUE,
          created_at TEXT NOT NULL DEFAULT(strftime('%Y-%m-%dT%H:%M:%fZ','now')),
          last_synced_at TEXT
        );
        CREATE TABLE IF NOT EXISTS offers (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          source_id INTEGER NOT NULL REFERENCES sources(id) ON DELETE CASCADE,
          external_id TEXT NOT NULL, title TEXT NOT NULL, url TEXT NOT NULL,
          description TEXT NOT NULL DEFAULT '', latest_feed_price_brl TEXT,
          latest_feed_price_at TEXT, published_at TEXT,
          first_seen_at TEXT NOT NULL DEFAULT(strftime('%Y-%m-%dT%H:%M:%fZ','now')),
          last_seen_at TEXT NOT NULL DEFAULT(strftime('%Y-%m-%dT%H:%M:%fZ','now')),
          UNIQUE(source_id,external_id)
        );
        CREATE TABLE IF NOT EXISTS price_snapshots (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          offer_id INTEGER NOT NULL REFERENCES offers(id) ON DELETE CASCADE,
          price_brl TEXT NOT NULL,
          observed_at TEXT NOT NULL DEFAULT(strftime('%Y-%m-%dT%H:%M:%fZ','now')),
          source_kind TEXT NOT NULL DEFAULT 'rss'
        );
        CREATE INDEX IF NOT EXISTS idx_offers_last_seen ON offers(last_seen_at DESC);
        CREATE INDEX IF NOT EXISTS idx_snapshots_offer_time ON price_snapshots(offer_id,observed_at DESC);
        """)

def create_source(name, feed_url):
    with connect() as db:
        row = db.execute("INSERT INTO sources(name,kind,feed_url) VALUES (?,'rss',?) ON CONFLICT(feed_url) DO UPDATE SET name=excluded.name RETURNING *", (name,feed_url)).fetchone()
        return dict(row)

def get_source(source_id):
    with connect() as db:
        row = db.execute("SELECT * FROM sources WHERE id=?", (source_id,)).fetchone()
        return dict(row) if row else None

def list_sources():
    with connect() as db:
        return [dict(r) for r in db.execute("SELECT * FROM sources ORDER BY id")]

def source_last_synced_at(source_id):
    row = get_source(source_id)
    return row["last_synced_at"] if row else None

def save_feed_items(source_id: int, items: Iterable[FeedOffer]) -> dict:
    added = updated = observations = 0
    with connect() as db:
        db.execute("BEGIN IMMEDIATE")
        for item in items:
            existing = db.execute("SELECT id,latest_feed_price_brl FROM offers WHERE source_id=? AND external_id=?", (source_id,item.external_id)).fetchone()
            if existing is None:
                cursor = db.execute(f"""INSERT INTO offers(source_id,external_id,title,url,description,latest_feed_price_brl,latest_feed_price_at,published_at)
                    VALUES (?,?,?,?,?,?,CASE WHEN ? IS NULL THEN NULL ELSE {NOW} END,?)""",
                    (source_id,item.external_id,item.title,item.url,item.description,item.price_brl,item.price_brl,item.published_at))
                offer_id = cursor.lastrowid
                prior_price = None
                added += 1
            else:
                offer_id, prior_price = existing["id"], existing["latest_feed_price_brl"]
                db.execute(f"""UPDATE offers SET title=?,url=?,description=?,
                    latest_feed_price_brl=COALESCE(?,latest_feed_price_brl),
                    latest_feed_price_at=CASE WHEN ? IS NULL THEN latest_feed_price_at ELSE {NOW} END,
                    published_at=COALESCE(?,published_at),last_seen_at={NOW} WHERE id=?""",
                    (item.title,item.url,item.description,item.price_brl,item.price_brl,item.published_at,offer_id))
                updated += 1
            if item.price_brl is not None and item.price_brl != prior_price:
                db.execute("INSERT INTO price_snapshots(offer_id,price_brl) VALUES (?,?)",(offer_id,item.price_brl))
                observations += 1
        db.execute(f"UPDATE sources SET last_synced_at={NOW} WHERE id=?", (source_id,))
    return {"new_offers":added,"updated_offers":updated,"new_price_observations":observations}

def list_offers(limit=100):
    with connect() as db:
        return [dict(r) for r in db.execute("""SELECT offers.*,sources.name AS source_name
          FROM offers JOIN sources ON sources.id=offers.source_id
          ORDER BY offers.last_seen_at DESC,offers.id DESC LIMIT ?""",(limit,))]

def offer_history(offer_id):
    with connect() as db:
        return [dict(r) for r in db.execute("""SELECT price_brl,observed_at,source_kind FROM price_snapshots
          WHERE offer_id=? ORDER BY observed_at,id""",(offer_id,))]
