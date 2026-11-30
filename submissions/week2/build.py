"""Builds submission.html from the template, inlining prompts/outputs verbatim (HTML-escaped)."""
import html, pathlib, re

here = pathlib.Path(__file__).parent
tpl = (here / "submission.template.html").read_text(encoding="utf-8")

def inc(m):
    text = (here / m.group(2)).read_text(encoding="utf-8").rstrip("\n")
    if m.group(1) == "INC-HEAD":
        text = text.split("```python", 1)[0].rstrip() + "\n\n[... full contents of reconcile.py pasted here ...]"
    return html.escape(text, quote=False)

out = re.sub(r"<!--(INC|INC-HEAD):([^>]+?)-->", inc, tpl)
assert "<!--INC" not in out
(here / "submission.html").write_text(out, encoding="utf-8")
print("built submission.html", len(out), "chars")
