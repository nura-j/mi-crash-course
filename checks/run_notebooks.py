"""Run all ten notebooks in order in the current environment and write checks/FINAL_TEST.md.

    python checks/run_notebooks.py

Every notebook runs in a fresh kernel. The saved notebooks are not changed. The printed output of each cell is
compared with the saved output, so the report also says whether the published numbers were reproduced.
"""
import os
import platform
import sys
import time
from pathlib import Path

import nbformat
from nbclient import NotebookClient
from nbclient.exceptions import CellExecutionError

ROOT = Path(__file__).resolve().parents[1]


def printed(cell):
    text = "".join(o.get("text", "") for o in cell.get("outputs", []) if o["output_type"] == "stream" and o.get("name") != "stderr")
    return "\n".join(line for line in text.splitlines() if not line.startswith("Loaded pretrained model")).strip()


rows, notes = [], []
for path in sorted((ROOT / "notebooks").glob("0*.ipynb")):
    saved = nbformat.read(path, 4)
    fresh = nbformat.read(path, 4)
    for cell in fresh.cells:
        if cell.cell_type == "code":
            cell.outputs, cell.execution_count = [], None
    start, status = time.time(), "PASS"
    try:
        NotebookClient(fresh, timeout=1800, kernel_name="python3", resources={"metadata": {"path": str(ROOT / "notebooks")}}).execute()
    except CellExecutionError as error:
        status = "FAIL"
        notes.append(f"- `{path.name}` failed: `{str(error).strip().splitlines()[-1][:200]}`")
    minutes = (time.time() - start) / 60
    different = [(i, printed(a), printed(b)) for i, (a, b) in enumerate(zip(saved.cells, fresh.cells))
                 if a.cell_type == "code" and printed(a) != printed(b)]
    for i, a, b in different:
        lines = [(x, y) for x, y in zip(a.splitlines() or [""], b.splitlines() or [""]) if x != y][:2]
        notes.append(f"- `{path.name}`, cell {i}: " + "; ".join(f"saved `{x.strip()[:110]}`, now `{y.strip()[:110]}`" for x, y in lines))
    rows.append(f"| `{path.name}` | {status} | {minutes:.1f} min | {len(different) or 'none'} |")
    print(rows[-1], flush=True)

report = f"""# Final test

All ten notebooks, run in order, each in a fresh kernel, by `checks/run_notebooks.py`.

- Python {platform.python_version()}, {os.cpu_count()} CPU cores, no GPU
- Environment built only from `requirements.txt`; models and SAEs downloaded into an empty cache during the run

| Notebook | Result | Time, downloads included | Cells whose printed output differs from the saved notebook |
|---|---|---|---|
{chr(10).join(rows)}

"""
if notes:
    report += "## Differences\n\n" + "\n".join(notes) + "\n"
(ROOT / "checks" / "FINAL_TEST.md").write_text(report)
sys.exit(any("FAIL" in r for r in rows))
