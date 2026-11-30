Here is `reconcile_day` with logging added. I did not run or test it, since I had no tools in this session. It assumes the module has a standard `logging` setup, and `reconcile_with_retry` may already log on its own, so check for duplicate messages.

```python
import logging

logger = logging.getLogger(__name__)


def reconcile_day(day: str) -> dict:
    logger.info("reconcile_day started day=%s", day)
    rows = db.db_query(
        "SELECT id, currency, gross, net FROM settlements WHERE settled_on = ?",
        (day,),
    )
    logger.debug("fetched %d settlement rows for day=%s", len(rows or []), day)
    if not rows:
        logger.error("no settlement file found for day=%s", day)
        raise UpstreamError("no settlement file for that day", context={"day": day})
    mismatches = reconcile_with_retry(rows)
    if mismatches:
        logger.warning(
            "day=%s has %d mismatched rows out of %d checked",
            day, len(mismatches), len(rows),
        )
    logger.info(
        "reconcile_day finished day=%s checked=%d mismatched=%d",
        day, len(rows), len(mismatches),
    )
    return {"day": day, "checked": len(rows), "mismatched": len(mismatches)}
```

Notes on the choices:
- Start and finish are logged at INFO with the day and counts. The per-row query result is at DEBUG so it stays quiet in normal runs.
- The missing-settlement case is logged at ERROR just before the `UpstreamError` is raised, so the log shows the failure even if a caller swallows the exception.
- Row contents (amounts, IDs) are not logged, since gross and net figures may be sensitive. Only counts and the day are logged.
- The `%s`-style arguments defer string formatting until the record is emitted, which is the standard `logging` practice.
