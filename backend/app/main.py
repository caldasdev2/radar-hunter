import asyncio
import os
import secrets
from pathlib import Path
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from urllib.parse import urlsplit
import httpx
from fastapi import FastAPI, HTTPException, Request, Depends, Query
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field, HttpUrl
from app import store
from app.rss_feed import parse_feed

MIN_SYNC_SECONDS = 300
MAX_FEED_BYTES = 5 * 1024 * 1024
ALLOWED_FEED_HOSTS = {h.strip().lower() for h in os.getenv("ALLOWED_FEED_HOSTS","pelando.com.br,www.pelando.com.br").split(",") if h.strip()}
_sync_lock = asyncio.Lock()

@asynccontextmanager
async def lifespan(app):
    store.init_db()
    yield

app = FastAPI(title="Radar Hunter API", version="0.1.1", lifespan=lifespan)

class RssSourceInput(BaseModel):
    name: str = Field(min_length=2,max_length=80)
    feed_url: HttpUrl

def authorize(request: Request):
    token = os.getenv("RADAR_API_TOKEN","")
    if token:
        supplied = request.headers.get("authorization","")
        if not secrets.compare_digest(supplied.encode(),("Bearer "+token).encode()):
            raise HTTPException(401,"Token inválido",headers={"WWW-Authenticate":"Bearer"})
    else:
        if not request.client or request.client.host not in {"127.0.0.1","::1"}:
            raise HTTPException(403,"Configure RADAR_API_TOKEN; sem token, acesso apenas local.")
        if request.method not in {"GET","HEAD","OPTIONS"}:
            origin = request.headers.get("origin")
            if origin and origin != str(request.base_url).rstrip("/"):
                raise HTTPException(403,"Origem não autorizada.")

def validate_feed_url(raw_url: str) -> str:
    try:
        parsed = urlsplit(raw_url)
        if (parsed.scheme != "https" or parsed.hostname not in ALLOWED_FEED_HOSTS or
            parsed.username or parsed.password or parsed.port not in (None,443)):
            raise ValueError
    except ValueError:
        raise HTTPException(422,"Use HTTPS e um domínio explicitamente autorizado.")
    return raw_url

def seconds_since(stamp):
    if not stamp:
        return None
    try:
        dt = datetime.fromisoformat(stamp.replace("Z","+00:00"))
        return (datetime.now(timezone.utc)-dt).total_seconds()
    except (ValueError,TypeError):
        return None

@app.get("/api/health")
def health():
    return {"status":"ok","module":"rss-ingestion","version":app.version}

@app.post("/api/sources/rss",status_code=201,dependencies=[Depends(authorize)])
def add_source(payload: RssSourceInput):
    name = payload.name.strip()
    if len(name)<2:
        raise HTTPException(422,"Nome inválido")
    return store.create_source(name,validate_feed_url(str(payload.feed_url)))

@app.get("/api/sources",dependencies=[Depends(authorize)])
def sources():
    return store.list_sources()

@app.post("/api/sources/{source_id}/sync",dependencies=[Depends(authorize)])
async def sync_source(source_id:int):
    async with _sync_lock:
        source = store.get_source(source_id)
        if not source:
            raise HTTPException(404,"Fonte não encontrada")
        elapsed = seconds_since(store.source_last_synced_at(source_id))
        if elapsed is not None and elapsed < MIN_SYNC_SECONDS:
            retry = max(1,int(MIN_SYNC_SECONDS-elapsed)+1)
            raise HTTPException(429,"Aguarde antes de sincronizar novamente",headers={"Retry-After":str(retry)})
        url = validate_feed_url(source["feed_url"])
        try:
            async with asyncio.timeout(30):
                async with httpx.AsyncClient(timeout=15,follow_redirects=False,trust_env=False,headers={"User-Agent":"RadarHunter/0.1 RSS reader"}) as client:
                    async with client.stream("GET",url) as response:
                        response.raise_for_status()
                        data = bytearray()
                        async for chunk in response.aiter_bytes():
                            data.extend(chunk)
                            if len(data)>MAX_FEED_BYTES:
                                raise HTTPException(413,"Feed excede 5 MB")
            items = parse_feed(data.decode("utf-8-sig"),url)
        except (httpx.HTTPError,TimeoutError):
            raise HTTPException(502,"Não foi possível obter o feed")
        except (ValueError,UnicodeError,SyntaxError):
            raise HTTPException(422,"RSS ou Atom inválido")
        result = store.save_feed_items(source_id,items)
        return {"source_id":source_id,"source_name":source["name"],"items_received":len(items),**result,"last_synced_at":store.source_last_synced_at(source_id)}

@app.get("/api/offers",dependencies=[Depends(authorize)])
def offers(limit:int=Query(100,ge=1,le=500)):
    return store.list_offers(limit)

@app.get("/api/offers/{offer_id}/history",dependencies=[Depends(authorize)])
def history(offer_id:int):
    return store.offer_history(offer_id)

@app.get("/", include_in_schema=False)
def dashboard():
    return FileResponse(Path(__file__).with_name("dashboard.html"), headers={"Cache-Control":"no-store","X-Content-Type-Options":"nosniff","Referrer-Policy":"no-referrer","Content-Security-Policy":"default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'self'; base-uri 'none'; frame-ancestors 'none'; form-action 'self'"})
