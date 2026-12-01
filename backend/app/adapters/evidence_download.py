import hashlib
from pathlib import Path
from urllib.parse import urlparse
from datetime import datetime,timezone
import httpx
from app.jobs.reconcile_evidence import HOSTS

async def download_evidence(url:str,directory:Path,*,transport=None):
    parsed=urlparse(url)
    if parsed.scheme!="https" or parsed.hostname not in HOSTS or parsed.username or parsed.password or parsed.port not in (None,443):
        raise ValueError("Unsupported official source")
    limit=20*1024*1024
    data=bytearray()
    async with httpx.AsyncClient(timeout=30,follow_redirects=False,transport=transport) as client:
        async with client.stream("GET",url) as response:
            response.raise_for_status()
            async for chunk in response.aiter_bytes():
                if len(data)+len(chunk)>limit:
                    raise ValueError("Evidence exceeds size limit")
                data.extend(chunk)
            mime=response.headers.get("content-type","").split(";")[0]
    if not data or mime not in {"application/pdf","application/zip","application/x-zip-compressed","text/csv","application/octet-stream"}:
        raise ValueError("Unsupported evidence content")
    digest=hashlib.sha256(data).hexdigest()
    directory.mkdir(parents=True,exist_ok=True)
    path=directory/digest
    try:
        with path.open("xb") as f:
            f.write(data)
    except FileExistsError:
        if hashlib.sha256(path.read_bytes()).hexdigest()!=digest:
            raise ValueError("Stored evidence integrity failure")
    return {"source_url":url,"sha256":digest,"bytes":len(data),"content_type":mime,"fetched_at":datetime.now(timezone.utc).isoformat(),"verified":False}
