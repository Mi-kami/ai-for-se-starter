"""Builds submission.html from the template, inlining prompts, outputs and evidence verbatim (HTML-escaped)."""
import html
import pathlib
import re

here = pathlib.Path(__file__).parent
tpl = (here / "submission.template.html").read_text(encoding="utf-8")


def inc(m):
    kind, rel = m.group(1), m.group(2)
    text = (here / rel).read_text(encoding="utf-8").rstrip("\n")
    if kind == "INC-BODY":  # drop the provenance header lines above the plan's first "# Plan"
        text = text[text.index("# Plan:"):]
    esc = html.escape(text, quote=False)
    if kind == "INC-DIFF":
        out = []
        for line in esc.split("\n"):
            if line.startswith("+") and not line.startswith("+++"):
                out.append(f'<span class="ok">{line}</span>')
            elif line.startswith("-") and not line.startswith("---"):
                out.append(f'<span class="bad">{line}</span>')
            elif line.startswith(("diff ", "index ", "---", "+++", "@@")):
                out.append(f'<span class="dim">{line}</span>')
            else:
                out.append(line)
        esc = "\n".join(out)
    return esc


out = re.sub(r"<!--(INC|INC-BODY|INC-DIFF):([^>]+?)-->", inc, tpl)
assert "<!--INC" not in out
(here / "submission.html").write_text(out, encoding="utf-8")
print("built submission.html", len(out), "chars")
