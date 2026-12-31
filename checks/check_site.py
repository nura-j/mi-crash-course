"""Check the built site: links, anchors, images, notebooks, and that page code comes from the notebooks.

    python checks/check_site.py            # everything that can be checked offline
"""
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
pages = [ROOT / "index.html", ROOT / "syllabus.html"] + sorted((ROOT / "lessons").glob("lesson-*.html"))
problems, counts = [], {"links": 0, "images": 0, "jumps": 0, "code blocks": 0, "output blocks": 0, "external links": 0,
                        "notebook links": 0}
RAW, COLAB = "https://raw.githubusercontent.com/nura-j/mi-crash-course/main/", "https://colab.research.google.com/github/nura-j/mi-crash-course/blob/main/"


def text(fragment):
    return html.unescape(re.sub(r"</?(?:span|em|strong|code)[^>]*>", "", fragment)).rstrip("\n")


def notebook(n):
    found = sorted((ROOT / "notebooks").glob(f"{n:02d}_*.ipynb"))
    return json.loads(found[0].read_text()) if found else None


for page in pages:
    src = page.read_text()
    ids = re.findall(r'\bid="([^"]+)"', src)
    problems += [f"{page.name}: duplicate id {i}" for i in {i for i in ids if ids.count(i) > 1}]
    for href in re.findall(r'<a [^>]*href="([^"]+)"', src):
        href = html.unescape(href)
        if href.startswith(("http:", "https:")):
            counts["external links"] += 1
            for prefix in (RAW, COLAB):
                if href.startswith(prefix):
                    counts["notebook links"] += 1
                    if not (ROOT / href[len(prefix):]).exists():
                        problems.append(f"{page.name}: notebook link to a missing file {href}")
            continue
        counts["links"] += 1
        path, _, anchor = href.partition("#")
        target = (page.parent / path).resolve() if path else page
        if not target.exists():
            problems.append(f"{page.name}: broken link {href}")
        elif anchor and f'id="{anchor}"' not in target.read_text():
            problems.append(f"{page.name}: missing anchor {href}")
    for img in re.findall(r'<img [^>]*src="([^"]+)"', src):
        counts["images"] += 1
        if not (page.parent / img).exists():
            problems.append(f"{page.name}: missing image {img}")
    for jump in re.findall(r'data-jump="([^"]+)"', src):
        counts["jumps"] += 1
        if jump not in ids:
            problems.append(f"{page.name}: jump to missing section {jump}")
    for quiz in src.split('<div class="quiz">')[1:]:
        if quiz.split("</section>")[0].split('<div class="quiz">')[0].count('data-ok="1"') != 1:
            problems.append(f"{page.name}: a question without exactly one right answer")

for page in pages[2:]:
    n = int(re.search(r"\d", page.stem)[0])
    nb = notebook(n)
    src = page.read_text()
    if nb is None:
        if '<pre class="code">' in src:
            problems.append(f"{page.name}: has code but no notebook")
        continue
    cells = [c for c in nb["cells"] if c["cell_type"] == "code"]
    sources = ["".join(c["source"]).rstrip("\n") for c in cells]
    outputs = ["".join("".join(o.get("text", [])) for o in c["outputs"]).strip("\n") for c in cells]
    errors = [o for c in cells for o in c["outputs"] if o["output_type"] == "error"]
    if errors:
        problems.append(f"notebook {n}: saved with an error")
    if not all(c["execution_count"] for c in cells if "".join(c["source"]).strip()):
        problems.append(f"notebook {n}: cells without a saved run")
    for block in re.findall(r'<pre class="code">(.*?)</pre>', src, re.S):
        counts["code blocks"] += 1
        rest = text(block)
        # A block is one notebook cell, or several joined by a blank line.
        for s in sorted(sources, key=len, reverse=True):
            if s:
                rest = rest.replace(s, "")
        if rest.strip():
            problems.append(f"{page.name}: code not in notebook {n}: {rest.strip()[:80]!r}")
    for block in re.findall(r'<div class="out text">(.*?)</div>', src, re.S):
        counts["output blocks"] += 1
        if text(block) not in outputs:
            problems.append(f"{page.name}: output differs from notebook {n}: {text(block)[:80]!r}")

print(", ".join(f"{v} {k}" for k, v in counts.items()))
print("\n".join(problems) if problems else "PASS: no problems found")
sys.exit(bool(problems))
