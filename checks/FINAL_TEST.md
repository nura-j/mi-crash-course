# Final test

All ten notebooks, run in order, each in a fresh kernel, by `checks/run_notebooks.py`.

- Python 3.12.3, 4 CPU cores, no GPU
- Environment built only from `requirements.txt`; models and SAEs downloaded into an empty cache during the run

| Notebook | Result | Time, downloads included | Cells whose printed output differs from the saved notebook |
|---|---|---|---|
| `00_setup_and_hooks.ipynb` | PASS | 0.7 min | none |
| `01_reading.ipynb` | PASS | 0.5 min | none |
| `02_probing.ipynb` | PASS | 0.6 min | none |
| `03_patching.ipynb` | PASS | 0.9 min | none |
| `04_circuits.ipynb` | PASS | 1.3 min | none |
| `05_saes.ipynb` | PASS | 2.0 min | none |
| `06_feature_circuits.ipynb` | PASS | 0.5 min | none |
| `07_steering.ipynb` | PASS | 2.5 min | 1 |
| `08_training.ipynb` | PASS | 0.6 min | none |
| `09_tips.ipynb` | PASS | 0.3 min | none |

## Differences

- `07_steering.ipynb`, cell 17: saved `refusals out of 8          harmful  harmless`, now `skipped: set RUN_REFUSAL = True on Colab`

The one differing cell is the optional refusal experiment, which is off by default and was therefore skipped here. The saved output comes from a separate CPU run with `RUN_REFUSAL=1`.

## Other checks

- **Graded cells:** all ten accept the answers their solutions give, rounded to two decimals.
- **Site** (`checks/check_site.py`): PASS. Internal links, section jumps, images, notebook links, one right answer per question, and every code block and printed output on the pages matched against the notebooks.
- **Neuronpedia links** on the pages: all answered with status 200.

## Not tested

- **Colab.** The links point to notebooks on `main`, so they work only once this branch is merged. The set-up cell and `requirements-colab.txt` have not been run on Colab. They downgrade numpy, which may need a runtime restart.
- **External links** to ARENA, Learn MI and nnsight: these hosts could not be reached from the test machine.
- **GPT-2 XL** part of notebook 03: needs a GPU. Its code was run with GPT-2 small only.
- **Xet downloads:** the test used plain HTTPS downloads from Hugging Face (`HF_HUB_DISABLE_XET=1`), because the test machine's network does not allow the Xet hosts.
