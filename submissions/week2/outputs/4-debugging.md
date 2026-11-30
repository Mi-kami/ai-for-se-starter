Verdict: the hypothesis is confirmed. The `>` in `quantity > 50` is the cause.

1. Trace of tier_discount_for(50):
- `if quantity < 1:` is False.
- `if quantity >= 200:` is False.
- `if quantity > 50:` is `50 > 50`, which is False, so the 12% branch is skipped.
- `if quantity >= 10:` is True, so it returns Decimal("0.05"). This matches the failure Decimal('0.05') == Decimal('0.12').

Trace of line_total(Decimal("10.00"), 50):
- gross = Decimal("10.00") * 50 = Decimal("500.00").
- discount = 0.05, so net = 500.00 * (1 - 0.05) = 500.00 * 0.95 = 475.0000.
- quantize(Decimal("0.01"), ROUND_HALF_UP) gives 475.00. This matches the failure Decimal('475.00') == Decimal('440.00').

2. Alternatives:
- (a) Rounding in line_total is ruled out. The rate is already 0.05 before rounding, and 475.0000 is exact to the cent, so quantizing changes nothing. The expected 440.00 is also exact (500.00 * 0.88), so rounding cannot explain the £35 gap.
- (b) The TIERS table is ruled out as the cause. Its values (0.00, 0.05, 0.12, 0.20) match the docstring. However, TIERS is never referenced in the pasted code; tier_discount_for uses hard-coded literals, so the table is effectively dead data here. If other code reads TIERS, I cannot see it.

3. Boundary check against the docstring (inclusive bounds):
- 9 -> 0.00, expected 0.00 (1-9): correct.
- 10 -> 0.05, expected 0.05 (10-49): correct.
- 49 -> 0.05, expected 0.05 (10-49): correct.
- 50 -> 0.05, expected 0.12 (50-199): WRONG.
- 199 -> 0.12, expected 0.12 (50-199): correct.
- 200 -> 0.20, expected 0.20 (200+): correct.
Only the 49/50 boundary is wrong.

4. Smallest fix: in tier_discount_for, change `if quantity > 50:` to `if quantity >= 50:`. Then 49 still gives 5%, 50 gives 12%, and line_total(Decimal("10.00"), 50) gives 440.00, so both failing tests should pass. This is from tracing by hand; I have not run the tests.

Bigger refactor (separate, optional): derive tier_discount_for from TIERS so the boundaries live in one place, e.g. loop over the tuples and return the rate where low <= quantity and (high is None or quantity <= high). This removes the duplicate source of truth that caused the bug, but it is a larger change, and I cannot see the test file to confirm it covers the boundaries. Before either change, add parametrized tests for 9, 10, 49, 50, 199 and 200; that would have caught this bug.

Caveats: the analysis is limited to the pasted code. I did not run pytest or read the other files in the project.
