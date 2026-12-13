import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import httpx
from fastapi.testclient import TestClient
from app import store
from app.main import app

def feed(price):
    return f'<rss version="2.0"><channel><item><guid>fixture-1</guid><title>Produto de teste R$ {price}</title><link>https://example.com/item</link></item></channel></rss>'

class IntegrationTests(unittest.TestCase):
    def test_sync_history_rate_limit_and_failure(self):
        original = store.DB_PATH
        real_client = httpx.AsyncClient
        payload = {"body":feed("199,90"),"status":200}
        calls = []
        def remote(request):
            calls.append(str(request.url))
            return httpx.Response(payload["status"], text=payload["body"])
        def client_factory(*args, **kwargs):
            return real_client(*args, transport=httpx.MockTransport(remote), **kwargs)
        with tempfile.TemporaryDirectory() as folder:
            store.DB_PATH = Path(folder)/"test.sqlite3"
            try:
                with patch.dict(os.environ,{"RADAR_API_TOKEN":"fixture-token"}), TestClient(app) as client:
                    headers={"Authorization":"Bearer fixture-token"}
                    self.assertEqual(client.get("/").status_code,200)
                    source=client.post("/api/sources/rss",headers=headers,json={"name":"Fixture","feed_url":"https://www.pelando.com.br/rss/recents"})
                    self.assertEqual(source.status_code,201)
                    path=f"/api/sources/{source.json()['id']}/sync"
                    with patch("app.main.httpx.AsyncClient",side_effect=client_factory):
                        first=client.post(path,headers=headers)
                        self.assertEqual(first.status_code,200,first.text)
                        self.assertEqual(first.json()["new_price_observations"],1)
                        self.assertEqual(client.post(path,headers=headers).status_code,429)
                        self.assertEqual(len(calls),1)
                        with patch("app.main.MIN_SYNC_SECONDS",0):
                            second=client.post(path,headers=headers)
                            self.assertEqual(second.json()["new_price_observations"],0)
                            payload["body"]=feed("149,90")
                            third=client.post(path,headers=headers)
                            self.assertEqual(third.json()["new_price_observations"],1)
                            payload["status"]=503
                            self.assertEqual(client.post(path,headers=headers).status_code,502)
                            payload.update(status=200,body="<bad")
                            self.assertEqual(client.post(path,headers=headers).status_code,422)
                    offers=client.get("/api/offers",headers=headers).json()
                    self.assertEqual(len(offers),1)
                    history=client.get(f"/api/offers/{offers[0]['id']}/history",headers=headers).json()
                    self.assertEqual([p["price_brl"] for p in history],["199.90","149.90"])
            finally:
                store.DB_PATH=original
