"""Run as a separate single-instance worker, not inside API processes."""
import asyncio
import logging
import os
from apscheduler.schedulers.blocking import BlockingScheduler
from app.adapters.base import CachedAdapter
from app.adapters.ipo_list import adapter, normalize_candidate
from app.repositories.catalog import replace_catalog

log=logging.getLogger(__name__)

async def acquire():
    observation=await CachedAdapter(adapter()).fetch()
    if observation.stale or observation.mock:
        raise ValueError("Refusing stale or mock catalog replacement")
    rows=[normalize_candidate(row) for row in observation.data if row.get("slug")]
    if not rows or len({r["ipo_id"] for r in rows})!=len(rows):
        raise ValueError("Empty or duplicate catalog")
    return {"candidates":rows,"fetched_at":observation.fetched_at.isoformat(),"stale":False}

def refresh():
    try:
        dataset=asyncio.run(acquire())
        replace_catalog(os.environ.get("IPO_DATABASE_URL","sqlite:///ipo.db"),dataset)
        log.info("Refreshed %d candidates",len(dataset["candidates"]))
    except Exception:
        log.exception("Catalog refresh failed; retaining previous catalog")
        raise

def main():
    logging.basicConfig(level=logging.INFO)
    scheduler=BlockingScheduler(timezone="Asia/Kolkata")
    scheduler.add_job(refresh,"cron",hour=3,minute=0,id="catalog_refresh",max_instances=1,coalesce=True,misfire_grace_time=3600)
    scheduler.start()

if __name__=="__main__":
    main()
