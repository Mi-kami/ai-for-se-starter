Add logging to this function.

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
