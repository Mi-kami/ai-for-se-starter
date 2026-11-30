Updated `reconcile_day` (for `python/src/payments/reconcile.py`). I did not open the repo or `docs/conventions.md`; this is written from the snippet and rules in the request, so check the `db` and `UpstreamError` imports against the real file.

**Import and logger (module level):**
```python
import logging

logger = logging.getLogger(__name__)
```

**Function:**
```python
def reconcile_day(day: str) -> dict:
    rows = db.db_query(
        "SELECT id, currency, gross, net FROM settlements WHERE settled_on = ?",
        (day,),
    )
    if not rows:
        logger.warning("no settlement file for %s", day)
        raise UpstreamError("no settlement file for that day", context={"day": day})
    mismatches = reconcile_with_retry(rows)
    checked = len(rows)
    mismatched = len(mismatches)
    if mismatched:
        logger.warning("reconciled %s: %d checked, %d mismatched", day, checked, mismatched)
    else:
        logger.info("reconciled %s: %d checked, %d mismatched", day, checked, mismatched)
    return {"day": day, "checked": checked, "mismatched": mismatched}
```

The query, exception, and return value are unchanged.

**Every log line the function can emit:**
1. WARNING `no settlement file for <day>`. Emitted when no rows exist for the day, just before the `UpstreamError` is raised.
2. INFO `reconciled <day>: <checked> checked, <mismatched> mismatched`. Emitted on a normal run with zero mismatches.
3. WARNING `reconciled <day>: <checked> checked, <mismatched> mismatched`. Emitted when there is at least one mismatch.

Only one of 2 or 3 is emitted per run. Nothing logs amounts, currencies, IDs, or rows, and `settings` is not touched, so `settings_redacted` is not needed here.

**Assumptions and open points:**
- **Level conflict in the example:** the example line `reconciled 2026-11-28: 120 checked, 3 mismatched` is shown with INFO, but the rule says WARNING when there are mismatches. I followed the rule, so that run logs at WARNING with the same wording. If the example is the intended output, the level rule needs changing.
- **Logger name:** `__name__` gives `payments.reconcile` only if the module is imported as `payments.reconcile` from `python/src`. The example suggests that is the case.
- **`day` is safe to log:** it is a settlement date passed in by the caller, not a settings value or customer data.
- **`len(rows)` is the checked count and `len(mismatches)` is the mismatch count:** this assumes `reconcile_with_retry` returns a sized collection with one entry per mismatch.
- **Missing-file path logs once:** the WARNING is emitted before the raise. If the caller or a handler also logs `UpstreamError`, that will be a second line outside this function.
- **Not run:** I did not execute or test this code.
