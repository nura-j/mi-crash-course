# MI Crash Course

A crash course in mechanistic interpretability of language models. It takes you from Python and PyTorch to running and judging interpretability experiments on models a laptop can hold.

- Ten lessons of written text with runnable code, each with a notebook.
- One running case study through every lesson (subject–verb agreement in Pythia-70M), plus a second behaviour per lesson.
- Every lesson ends with a "break it" exercise that stress-tests the method.
- Runs on a laptop CPU or free Colab, with open models only.

Open `index.html` to start, or read the [syllabus](syllabus.html) ([PDF](syllabus.pdf)).

**Status:** all ten lessons and notebooks are written and have been run on a CPU. The short videos are planned but not recorded; their outlines are in `videos/`.

## Running the notebooks

Each lesson page links to its notebook on Colab. To run them on your own machine you need Python 3.12:

```bash
python3.12 -m venv .venv && source .venv/bin/activate
```

```bash
pip install -r requirements.txt jupyterlab
```

```bash
jupyter lab notebooks
```

Models, sparse autoencoders and checkpoints are downloaded from Hugging Face the first time they are used. The notebooks take between half a minute and about five minutes each on a 4-core CPU.

| Path | What it is |
|---|---|
| `notebooks/` | One notebook per lesson, saved with outputs |
| `notebooks/agreement.py` | The shared dataset and metric |
| `checks/` | Technical checks with their results, and `check_site.py`, which checks the pages against the notebooks |
| `videos/` | Outlines for the planned videos |

## Building the pages

The HTML pages are generated. Edit `src/lessonN_body.html` for the text of a lesson and `build.py` for everything else, then run:

```bash
python3 build.py
```

```bash
python3 checks/check_site.py
```

The syllabus PDF is built from `syllabus/syllabus.tex`:

```bash
cd syllabus && latexmk -pdf syllabus.tex && cd .. && python3 build.py
```
