"""Builds submission.html from the template, inlining prompts/outputs/evidence verbatim (HTML-escaped)."""
import html, pathlib, re

here = pathlib.Path(__file__).parent
tpl = (here / "submission.template.html").read_text(encoding="utf-8")

def inc(m):
    text = (here / m.group(2)).read_text(encoding="utf-8").rstrip("\n")
    if m.group(1) == "INC-HEAD":  # prompt only, drop the pasted source files
        text = text.split("Here are the two files", 1)[0].rstrip() + "\n\n[... current pricing.py and gateway.py pasted here ...]"
    elif m.group(1) == "INC-TAIL":  # long pytest logs: keep the result lines only
        text = "\n".join(text.splitlines()[-6:])
    return html.escape(text, quote=False)

out = re.sub(r"<!--(INC|INC-HEAD|INC-TAIL):([^>]+?)-->", inc, tpl)
assert "<!--INC" not in out
(here / "submission.html").write_text(out, encoding="utf-8")
print("built submission.html", len(out), "chars")
