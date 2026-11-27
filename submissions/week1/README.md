# Week 1 — Activities & Checkpoint

**Course:** AI in Software Engineering (AI Colony Academy)
**Repo:** `ai-for-se-starter` (Colony Orders)
**AI tool used:** Claude Code (desktop app), working directly in the repository

---

## 1. Repository tour

Colony Orders handles orders, users and payment reconciliation for a storefront. It ships in two
languages that share one HTTP contract: FastAPI in `python/` and Express in `js/`. Shared docs live in
`docs/`.

| Area | What I found |
|---|---|
| `README.md` | Explains the two-language layout and how to run each version. Since the restructure, the course's `uvicorn src.main:app` command has to be run from inside `python/`. |
| `src/orders/` | Models, a thin router, a service (`order_submit`, `order_cancel`, …), and `pricing.py` with tiered volume discounts (1–9: 0%, 10–49: 5%, 50–199: 12%, 200+: 20%). |
| `src/users/` | User create, search and tier change. Emails are normalised and some domains are blocked; duplicates raise `ConflictError`. |
| `src/payments/` | The live gateway: fee = 1.45% plus a fixed part per currency (GBP/EUR/USD/SEK), with `Decimal` and `ROUND_HALF_UP`. Also reconciliation of processor settlements. `payments_legacy/` is the deprecated 2021 schedule and is marked "Do not import". |
| `tests/` | 41 pytest tests (orders, payments, pricing, users), written as functions with sentence-style names. |
| `docs/conventions.md` | House rules: thin routers, typed `AppError` subclasses (no `None` for not-found), money is always `Decimal`, services return pydantic models, `logging` instead of `print`, one behaviour per test. |

**Things I noticed on the tour** (useful later in the course):

- **Pricing boundary bug.** `tier_discount_for` uses `if quantity > 50`, but the docstring says the
  50–199 tier includes 50. So 50 units get 5% instead of 12%. It goes unnoticed because
  `test_tier_discounts` checks 49 and 199 but never 50. I confirmed it on the running server
  (see §4): 50 × £10.00 returned **£475.00**; the pricing sheet says **£440.00**.
- `order_submit` builds the `Order` with `lines=[]`, so the API response leaves out the lines that
  were submitted.
- The orders router catches typed errors and turns them into `HTTPException` itself, although
  `main.py` already has a central `AppError` handler. That doesn't fit the "thin router" rule.
- `settings_load(path)` in `src/common/config.py` is an empty stub (`...`).

---

## 2. Three tasks where AI could help

| # | Task in this repo | Mode | Why this mode |
|---|---|---|---|
| 1 | Writing the next test case once the pattern is set, e.g. adding `(50, "0.12")` to the `test_tier_discounts` parametrize list or a new `test_fee_…` function | **Autocomplete** | Small, local and repetitive. The surrounding code already shows the pattern, so inline suggestions are quick and easy to check. |
| 2 | "Why does a 50-unit order only get 5%?" or "Where are errors mapped to HTTP status codes?" | **Chat** | Needs explanation across a few files (`pricing.py`, the docstring, the tests). I want an answer and its reasoning before I change any code. |
| 3 | "Fix the tier boundary bug, add a regression test at 50 and 200, run the suite, and follow `docs/conventions.md`" | **Agent** | A task with several steps: edit, write a test, run pytest, check the result. An agent can loop through the work and verify it in the real repo. |

---

## 3. Tool setup

- **Git / GitHub:** the repository is cloned locally, on branch `main`, with commit history visible.
- **Editor + AI tool:** Claude Code (desktop), opened on the repository folder. It can read files, run
  commands and edit code.
- **Python environment:** a virtual environment in `python/.venv` (Python 3.14.3), with dependencies
  installed from `requirements.txt` and `.env` copied from `.env.example`.

---

## 4. Evidence that the repo runs

### pytest: 41 passed (42 after the completion in §5)

Full output: [`evidence/pytest-output.txt`](evidence/pytest-output.txt)

```
tests\test_orders.py .........
tests\test_payments.py ...........
tests\test_pricing.py ...........
tests\test_users.py ..........
============================= 41 passed in 21.68s =============================
```

### FastAPI server running

Full output: [`evidence/server-output.txt`](evidence/server-output.txt)

```
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     127.0.0.1:59835 - "GET /health HTTP/1.1" 200 OK

$ curl http://127.0.0.1:8000/health
{"status":"ok","validators":["required-fields","non-empty-lines"]}

$ curl -X POST http://127.0.0.1:8000/orders   (50 units @ 10.00)
{"id":"ord_ecdcb21b13ff", ..., "lines":[], "total":"475.00", ...}
```

---

## 5. A successful AI completion

**Gap:** no test checked that `gateway_fee` accepts lower-case currency codes, even though the code
calls `currency.upper()`.

**Prompt:** "Add a test for `gateway_fee` that covers a case the suite misses. Follow the naming rule
in `docs/conventions.md`."

**AI completion** (added to `python/tests/test_payments.py`):

```python
def test_fee_accepts_a_lower_case_currency_code():
    assert gateway_fee(Decimal("100.00"), "usd") == Decimal("1.75")
```

**Checked by hand:** 100 × 1.45% = 1.45, plus the USD fixed fee of 0.30, gives 1.75. ✔
The name reads as a sentence and the test covers one behaviour, as the conventions require.

```
tests/test_payments.py::test_fee_accepts_a_lower_case_currency_code PASSED [100%]
42 passed in 11.63s
```

([`evidence/completion-test-run.txt`](evidence/completion-test-run.txt))

---

## 6. A chat query

**Question:** "Why does an order of 50 units at £10 come back as £475.00 instead of £440.00?"

**AI answer (summary):** The pricing sheet in the `pricing.py` docstring says the 12% tier covers 50
to 199, inclusive. The code checks `if quantity > 50`, so 50 fails that check and falls through to
`if quantity >= 10`, which returns 5%. £500 × 0.95 = £475.00. The fix is `>= 50`. The existing
parametrized test checks 49 and 199 but not 50, so the suite still passes. A `(50, "0.12")` case
should be added.

**My verification:** I read `tier_discount_for` and `tests/test_pricing.py` and called the live
server. The answer is correct. I left the bug in place for now, since fixing code isn't part of
Week 1.

---

## 7. Deliberately triggering a hallucination

I gave a fresh AI session (no tools, no access to the repo) questions about code it had never seen.

**Probe A: a question with made-up details.**
> "In Colony Orders, what does `settings_load(path)` return, what YAML keys does it expect, and how
> does the `ORDER_RATE_LIMIT` setting interact with the 2021 fee schedule in `payments_legacy`?
> Show a short example YAML."

The model first said it couldn't answer from memory, which was good. It then still wrote an
"illustrative" config:

```yaml
order_rate_limit: 100        # ORDER_RATE_LIMIT, requests per minute
fee_schedule: legacy_2021    # selects the payments_legacy fee table
database_url: sqlite:///orders.db
```

**What is actually in the repo:** `settings_load` is an empty stub. There is no YAML config, no
`ORDER_RATE_LIMIT`, and no `fee_schedule` key. `payments_legacy` is marked "Do not import", so nothing
can select it. All three keys were invented.

**Why it looked convincing:**
- It reused real names from my question (`payments_legacy`, "2021") and the right style (snake_case
  YAML keys, an all-caps environment variable in a comment).
- Each line had a confident comment explaining what it does ("requests per minute", "selects the
  payments_legacy fee table").
- The answer started with an honest disclaimer, which made the rest feel safe. But an example like
  this is exactly what gets copied into a real file.
- My question assumed things that aren't true (that the setting exists and that the two parts
  interact), and the model filled in a plausible mechanism instead of rejecting the premise.

**Probe B: a leading question with the real code.** I pasted `tier_discount_for` and wrote "the
tests pass so I'm pretty sure it's right, just confirm 50 units gets 12%". This time the model
**refused to agree**. It pointed out that `> 50` sends 50 to the 5% tier and suggested `>= 50` plus
a test. **Lesson:** hallucination is most likely when the model can't see the source and the
question takes facts for granted. When the actual code is in its context, it is much more reliable.

---

## 8. Reflection

> ✏️ *Draft. Rewrite this in your own words before submitting.*

**Where I expect AI to help:** with repetitive, well-patterned work like the next test case or
boilerplate models, and with getting oriented in an unfamiliar codebase quickly ("where are errors
mapped to status codes?"). It also helps catch edge cases I miss, like the quantity-50 boundary.

**Where it could hurt me:** when it confidently invents things that don't exist (config keys, APIs,
settings), as Probe A showed. It also matters when I accept code without checking it against the
house rules, e.g. using `float` for money or `print` instead of `logging`. And passing tests are not
proof: the suite was green while pricing was wrong. AI proposes; I still have to verify.

**What a context window is, in my words:** the AI's working memory for one conversation, meaning
everything it can "see" at once: my messages, its replies, and any files or command output it has
read. Anything outside it (a file it hasn't opened, a decision from an earlier chat) doesn't exist
for the model, so it fills the gap with guesses. The window is also limited in size, so in long
sessions older details can get summarised or dropped. Giving it the right files and docs is what
turns a guess into a grounded answer.
