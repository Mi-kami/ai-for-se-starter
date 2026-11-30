**Intent:** The on-call engineer needs to see in the logs that the daily payment reconciliation ran, how many settlements it checked, how many didn't match, and when a day's settlement file is missing. The function is `reconcile_day` in `python/src/payments/reconcile.py` (FastAPI "Colony Orders" service).

**Context: the function:**

```python
def reconcile_day(day: str) -> dict:
    rows = db.db_query(
        "SELECT id, currency, gross, net FROM settlements WHERE settled_on = ?",
        (day,),
    )
    if not rows:
        raise UpstreamError("no settlement file for that day", context={"day": day})
    mismatches = reconcile_with_retry(rows)
    return {"day": day, "checked": len(rows), "mismatched": len(mismatches)}
```

**Context: our house logging rules** (`docs/conventions.md`):
- Use the `logging` module. Never `print`.
- Log lines are lower case and don't end in a full stop.
- Never log a value that came from `settings` without passing it through `settings_redacted` first.

**Example of the log line I want after a run:**
`INFO payments.reconcile: reconciled 2026-11-28: 120 checked, 3 mismatched`

**Constraints:**
- Use a module-level `logger = logging.getLogger(__name__)` and %-style lazy arguments, not f-strings.
- INFO for a normal run. WARNING when there are mismatches. Log the missing file at WARNING before raising.
- Don't log amounts, customer data or individual settlement rows. Counts and the day only.
- Don't change the return value, the exception or the query.

**Definition of done:**
1. The updated function plus the import and logger lines.
2. Every log line it can emit, with its level.
3. A list of any assumptions.
