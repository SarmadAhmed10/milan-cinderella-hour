"""Step 13. Exercise 5 asks for a PDF: print exercises/ex05-publishers-quality.md with the look of the project."""
import re
import subprocess

import markdown

from router import ROOT

REPO = "https://github.com/SarmadAhmed10/milan-cinderella-hour/blob/main/exercises/"
source = ROOT / "exercises" / "ex05-publishers-quality.md"
body = markdown.markdown(source.read_text(encoding="utf-8"), extensions=["tables", "sane_lists"])
body = re.sub(r'href="(?!http)([^"]+)"', lambda m: f'href="{REPO}{m.group(1)}"', body)      # links that work outside the repository
fonts = (ROOT / "assets/fonts").as_uri()
page = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Exercise 5. How the publishers of my data judge its quality</title><meta name="author" content="Sarmad Ahmed"><style>
@font-face{{font-family:"Atkinson Hyperlegible Next";src:url({fonts}/AtkinsonHyperlegibleNext-Regular.ttf);font-weight:400}}
@font-face{{font-family:"Atkinson Hyperlegible Next";src:url({fonts}/AtkinsonHyperlegibleNext-Bold.ttf);font-weight:700}}
@font-face{{font-family:"Atkinson Hyperlegible Mono";src:url({fonts}/AtkinsonHyperlegibleMono-Regular.ttf)}}
@page{{size:A4;margin:18mm 18mm 16mm}}
body{{font:10.6pt/1.45 "Atkinson Hyperlegible Next",sans-serif;color:#141a33;margin:0}}
h1{{font-size:20pt;line-height:1.15;margin:0 0 10pt}} h2{{font-size:13pt;margin:16pt 0 5pt;color:#b5440b;break-after:avoid}}
p,li{{margin:0 0 6pt}} table{{border-collapse:collapse;width:100%;font-size:9.4pt;margin:6pt 0 10pt}}
th,td{{text-align:left;vertical-align:top;border-bottom:.6pt solid #cfc6b0;padding:5pt 8pt 5pt 0}} tr{{break-inside:avoid}}
code{{font-family:"Atkinson Hyperlegible Mono",monospace;font-size:9.4pt}} a{{color:#2457ad}}
footer{{margin-top:14pt;font-size:8.8pt;color:#4b5270;border-top:.6pt solid #cfc6b0;padding-top:6pt}}
</style></head><body>{body}<footer>Sarmad Ahmed, project work «Milan's Cinderella hour», Data Visualization 2026/27. CC BY 4.0. First version written with Claude Opus 5.6 (see Appendix A of the project work).</footer></body></html>"""
html_file = ROOT / "private" / "ex05.html"
html_file.write_text(page, encoding="utf-8")
target = ROOT / "exercises" / "ex05-publishers-quality.pdf"
print(subprocess.run(["node", str(ROOT / "scripts/chrome.mjs"), "pdf", str(html_file), str(target)], capture_output=True, text=True).stdout.strip())
