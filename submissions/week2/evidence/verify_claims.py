"""Checks AI claims against the real code (run from python/)."""
from datetime import datetime, timezone
from decimal import Decimal
from src.orders.models import Order, OrderLine
from src.orders.service import order_submit
from src.protocols import RequiredFields
from src.errors import ValidationError
from src.payments.gateway import gateway_fee

line = {"sku": "a", "quantity": 2, "unit_price": "7.50"}
print("1. current order_submit lines:", order_submit({"customer_id": "c", "lines": [line]}).lines)
o = Order(id="x", customer_id="c", currency="GBP", lines=[line], total=Decimal("15.00"))
print("2. weak fix (lines=lines, raw dicts) ->", o.model_dump(mode="json")["lines"])
o2 = Order(id="x", customer_id="c", currency="GBP",
           lines=[OrderLine.model_validate(l) for l in [line]], total=Decimal("15.00"))
print("3. improved fix (model_validate) ->", o2.model_dump(mode="json")["lines"])
try:
    OrderLine.model_validate({"sku": "", "quantity": 0, "unit_price": "1"})
except Exception as e:
    print("4. invalid line raises:", type(e).__module__ + "." + type(e).__name__)
try:
    RequiredFields("customer_id", "lines").check({"customer_id": "c", "lines": []})
    print("5. RequiredFields accepts empty lines")
except ValidationError as e:
    print("5. RequiredFields rejects empty lines:", e.context)
try:
    gateway_fee(Decimal("100"), "JPY")
except ValidationError as e:
    print("6. JPY settlement ->", type(e).__name__, e.message)
import inspect, src.orders.service as svc
src_ = inspect.getsource(svc.order_submit)
print("7. order_submit touches db:", "db." in src_)
