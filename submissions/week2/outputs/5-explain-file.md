# python/src/payments/reconcile.py

This module compares settlement rows from the payment processor against our own records. It has three public functions (`reconcile_settlement`, `reconcile_day`, `reconcile_replay`) and one helper (`reconcile_with_retry`). Nothing here is a web route, so it is probably called from elsewhere in the service.

**Module-level names**
- `_TOLERANCE = Decimal("0.01")`: an absolute difference allowed before a settlement counts as a mismatch. It is the same for every currency.
- `_checker = RequiredFields("customer_id", "lines")`: a validator built once at import time. Only its `.check(record)` method is used here.
- `_submit` is `order_submit` imported under a private-looking alias. This module therefore depends on the orders package.

## Functions

### `reconcile_settlement(settlement: dict) -> dict`
- **Does:** Recomputes the expected net from the gross amount and compares it with the net the processor reported.
- **Inputs:** A dict with `id`, `gross`, `currency` and `net`. Amounts are converted with `Decimal(str(...))`, which avoids most float artifacts.
- **Outputs:** A dict with `settlement_id`, `expected_net`, `actual_net`, `fee` (all as strings) and `matched` (a bool, true when the absolute difference is at most 0.01).
- **Side effects:** None. It is pure.
- **Errors:** `KeyError` for a missing key, `decimal.InvalidOperation` for a non-numeric amount. Nothing is caught.
- **Surprises:**
  - `gateway_net` and `gateway_fee` are both called with the same gross amount. **[assumption]** They return `Decimal` values and implement the processor's fee rules.
  - The reported `fee` is never checked against anything. The fee actually charged is only implied by `gross - actual_net`, so the fee is informational only.
  - The tolerance is absolute and ignores currency. A zero-decimal currency such as JPY, or a currency with three decimals, may be judged incorrectly.

### `reconcile_with_retry(settlements: list[dict]) -> list[dict]`
- **Does:** Runs `reconcile_settlement` on each item and returns only the unmatched results.
- **Inputs:** A list of settlement dicts.
- **Outputs:** A list of result dicts where `matched` is false. Matched items are dropped, so the caller cannot see the total count from this return value.
- **Side effects:** None.
- **Errors:** Any exception from one settlement aborts the whole batch.
- **Surprises:** The name says "retry", but the function never retries anything. The name should probably be something like `find_mismatches`.

### `reconcile_replay(day: str) -> list[dict]`
- **Does:** Finds settlement rows for the given day that have no `order_id`, rebuilds an order record from each, validates it and submits it. Its docstring says this is for recovery after an outage.
- **Inputs:** `day`, passed as a bound parameter to the SQL.
- **Outputs:** A list of `order_submit(...).model_dump(mode="json")` results, or `[]` when no rows match.
- **Side effects:**
  - **Reads:** `db.db_query` selects `id, customer_id, currency, gross, payload_lines` from `settlements`, filtered by `settled_on = ?` and `order_id IS NULL`. **[assumption]** `db_query` uses `?` placeholders and returns dict-like rows, since the code calls `row.get(...)`.
  - **Writes:** `_submit(record)` creates an order. **[assumption]** This inserts into the orders table.
  - **Writes not done:** The function never updates `settlements.order_id`.
- **Errors:** A validation failure from `_checker.check`, or any exception from `_submit`, propagates immediately. Orders already submitted earlier in the loop stay submitted, and the partial result list is lost.
- **Surprises:**
  - **Likely bug:** Because `order_id` is never set on the settlement row, running the function twice for the same day submits duplicate orders, unless `order_submit` is idempotent. **[assumption]** I cannot see that from this file.
  - The SQL selects `payload_lines`, but the record uses the key `lines`. The rename is intentional, but it is easy to get wrong.
  - `row.get("payload_lines") or []` turns a missing value into an empty list. Whether `RequiredFields` rejects an empty `lines` depends on its implementation. **[assumption]**
  - `gross` is selected but not used. The rebuilt order carries no amount, so the amount must come from the lines. **[assumption]** `order_submit` may compute totals from the lines.
  - The record's `id` is the settlement id. Whether that collides with order ids depends on the orders schema. **[assumption]**

### `reconcile_day(day: str) -> dict`
- **Does:** Loads all settlements for the day, runs the mismatch check on them, and returns counts.
- **Inputs:** `day`.
- **Outputs:** `{"day": day, "checked": n, "mismatched": m}`.
- **Side effects:** A read only. It runs `db.db_query` on `settlements`.
- **Errors:** Raises `UpstreamError("no settlement file for that day", context={"day": day})` when no rows exist. **[assumption]** `UpstreamError` accepts `context` as a keyword and maps to a server-side error response.
- **Surprises:**
  - The error message says "settlement file", but the code queries the database. The message and the check are about different things.
  - "No rows" is reported as an upstream fault. A missing day in our own database arguably isn't an upstream problem, so the error type may be wrong.
  - The mismatch details are computed and then thrown away. The caller gets only counts, not which settlements failed.
  - This is the only function without a docstring.

## Things to check first
1. **`reconcile_replay` can duplicate orders** because it never marks the settlement as handled. This is the most serious issue in the file. Check whether `order_submit` is idempotent.
2. **The tolerance ignores currency**, and the fee is never verified.
3. **Naming:** `reconcile_with_retry` does not retry, and `reconcile_day` says "file" when it queries the database.
4. **Results are discarded:** `reconcile_day` throws away the mismatch details, and `reconcile_with_retry` does not report the total count.
