# MI Crash Course

A crash course in mechanistic interpretability of language models. It takes you from Python and PyTorch to running and judging interpretability experiments on models a laptop can hold.

- Ten lessons of written text with runnable code. Most lessons add two or three short explanation videos.
- One running case study through every lesson (subject–verb agreement in Pythia-70M), plus a second behaviour per lesson.
- Every lesson ends with a "break it" exercise that stress-tests the method.
- Runs on a laptop CPU or free Colab, with open models only.

Open `index.html` to start, or read the [syllabus](syllabus.html) ([PDF](syllabus.pdf)).

**Status:** design draft. Lessons 3 and 9 are written as samples; the other lessons show their outline. Notebooks and videos are not published yet.

## Building the pages

The HTML pages are generated:

```bash
python3 build.py
```

The syllabus PDF is built from `syllabus/syllabus.tex`:

```bash
cd syllabus && latexmk -pdf syllabus.tex && cd .. && python3 build.py
```
