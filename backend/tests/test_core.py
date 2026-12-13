import os
import tempfile
import unittest
from pathlib import Path
from decimal import Decimal
from unittest.mock import patch
from fastapi.testclient import TestClient
from app import store
from app.main import app, validate_feed_url
from app.normalization import parse_brl_price
from app.rss_feed import parse_feed
from fastapi import HTTPException

RSS = '<rss version="2.0"><channel><item><guid>abc</guid><title>Teclado R$ 129,90</title><link>https://example.com/deal</link><description>Oferta de teste</description></item></channel></rss>'

class CoreTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.original = store.DB_PATH
        store.DB_PATH = Path(self.temp.name)/"test.sqlite3"
        store.init_db()
    def tearDown(self):
        store.DB_PATH = self.original
        self.temp.cleanup()

    def test_price_normalization(self):
        self.assertEqual(parse_brl_price("R$ 1.299,90"), Decimal("1299.90"))
        self.assertEqual(parse_brl_price("R$ 0,00"), Decimal("0.00"))
        self.assertIsNone(parse_brl_price("128 GB"))
        self.assertIsNone(parse_brl_price("R$ 1.2"))

    def test_deduplication_and_history(self):
        source = store.create_source("Example", "https://pelando.com.br/rss")
        entries = parse_feed(RSS,source["feed_url"])
        self.assertEqual(store.save_feed_items(source["id"],entries)["new_offers"],1)
        self.assertEqual(store.save_feed_items(source["id"],entries)["new_price_observations"],0)
        changed = parse_feed(RSS.replace("129,90","99,90"),source["feed_url"])
        self.assertEqual(store.save_feed_items(source["id"],changed)["new_price_observations"],1)
        offers = store.list_offers()
        self.assertEqual(len(offers),1)
        self.assertEqual([x["price_brl"] for x in store.offer_history(offers[0]["id"])],["129.90","99.90"])

    def test_atom(self):
        data = '<feed xmlns="http://www.w3.org/2005/Atom"><entry><id>atom-1</id><title>R$ 25</title><link href="/deal"/></entry></feed>'
        item = parse_feed(data,"https://example.com/rss")[0]
        self.assertEqual(item.url,"https://example.com/deal")
        self.assertEqual(item.price_brl,"25.00")

    def test_reject_entities_and_invalid_links(self):
        with self.assertRaises(ValueError):
            parse_feed('<!DOCTYPE rss [<!ENTITY x "bad">]><rss/>',"https://example.com")
        self.assertEqual(parse_feed(RSS.replace("https://example.com/deal","javascript:alert(1)"),"https://example.com"),[])

    def test_url_allowlist(self):
        self.assertEqual(validate_feed_url("https://pelando.com.br/rss"),"https://pelando.com.br/rss")
        for url in ["http://pelando.com.br/rss","https://evil.pelando.com.br/rss","https://pelando.com.br:444/rss","https://user@pelando.com.br/rss","https://127.0.0.1/rss"]:
            with self.subTest(url=url),self.assertRaises(HTTPException):
                validate_feed_url(url)

    def test_api_auth_and_validation(self):
        with patch.dict(os.environ,{"RADAR_API_TOKEN":"test-only-token"}), TestClient(app) as client:
            self.assertEqual(client.get("/api/health").status_code,200)
            self.assertEqual(client.get("/api/offers").status_code,401)
            headers={"Authorization":"Bearer test-only-token"}
            self.assertEqual(client.get("/api/offers",headers=headers).json(),[])
            self.assertEqual(client.get("/api/offers?limit=501",headers=headers).status_code,422)
            self.assertEqual(client.post("/api/sources/rss",headers=headers,json={"name":"Demo","feed_url":"https://pelando.com.br/rss"}).status_code,201)

if __name__ == "__main__":
    unittest.main()
