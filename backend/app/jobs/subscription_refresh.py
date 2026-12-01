from datetime import date,datetime,timezone
from zoneinfo import ZoneInfo
from app.repositories.subscriptions import store_subscription

async def refresh_subscriptions(sessions,candidates,adapter,now,clock=None):
    clock=clock or (lambda: datetime.now(timezone.utc))
    if now.utcoffset() is None:
        raise ValueError("Timezone required")
    local=now.astimezone(ZoneInfo("Asia/Kolkata"))
    report={"stored":0,"skipped":0,"failures":[]}
    for row in candidates:
        try:
            if row.get("board") not in ("mainboard","sme") or not date.fromisoformat(row["open_date"])<=local.date()<=date.fromisoformat(row["close_date"]):
                report["skipped"]+=1
                continue
            observation=await adapter(row)
            if observation["ipo_id"]!=row["ipo_id"] or observation["board"]!=row["board"] or observation.get("mock") or observation.get("stale"):
                raise ValueError("Invalid live observation")
            observed=datetime.fromisoformat(observation["observed_at"])
            fetched=datetime.fromisoformat(observation["fetched_at"])
            received=clock()
            if any(t.utcoffset() is None for t in (observed,fetched,received)) or not observed<=fetched<=received:
                raise ValueError("Future observation")
            with sessions() as session:
                store_subscription(session,observation)
                session.commit()
            report["stored"]+=1
        except Exception as exc:
            report["failures"].append({"ipo_id":row.get("ipo_id"),"error_type":type(exc).__name__})
    return report

def register_refresh(scheduler,job):
    return scheduler.add_job(job,"interval",minutes=15,id="subscription-refresh",max_instances=1,coalesce=True,replace_existing=True)
