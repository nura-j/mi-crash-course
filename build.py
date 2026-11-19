"""Build the MI Crash Course site: home page, one page per lesson, and a syllabus page.

Run from anywhere:  python3 course_site/build.py
Sources: src/base.css, src/lesson3_body.html, and the lesson data below.
The syllabus PDF is compiled separately from syllabus/syllabus.tex and copied in.
"""
import html
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
E = html.escape

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">'
         '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=STIX+Two+Text:ital,wght@0,400;0,600;0,700;1,400'
         '&family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Mono:wght@400;500&display=swap">')

EXTRA_CSS = """
/* ---- shared additions ---- */
*, *::before, *::after { box-sizing: border-box; }
body { margin: 0; }
img { max-width: 100%; }
[hidden] { display: none !important; }
.home { max-width: 820px; margin: 0 auto; padding-block: 40px 80px;
  padding-left: max(16px, env(safe-area-inset-left, 0px)); padding-right: max(16px, env(safe-area-inset-right, 0px));
  display: flex; flex-direction: column; gap: 52px; }
.home > section { display: flex; flex-direction: column; gap: 16px; }
.syl-card { border: 1px solid var(--line); background: var(--panel); padding: 18px 20px; display: flex; flex-direction: column; gap: 12px; }
button.btn { cursor: pointer; font-family: var(--sans); }
.dlmsg { font-family: var(--sans); font-size: 0.86rem; color: var(--muted); min-height: 1.2em; }
.beyond { border-top: 1px solid var(--line); padding-top: 20px; }
.syl h2 { color: var(--navy); }
.syl .lesson-entry { display: flex; flex-direction: column; gap: 8px; padding-top: 18px; border-top: 1px solid var(--line); }
.syl .meta { font-family: var(--sans); font-size: 0.85rem; color: var(--muted); }
.syl .lab { font-family: var(--sans); font-size: 0.78rem; font-weight: 600; margin-right: 8px; }
.syl .lab.main { color: var(--navy); } .syl .lab.second { color: var(--orange); } .syl .lab.brk { color: var(--wine); }
.lab { font-family: var(--sans); font-size: 0.7rem; font-weight: 600; text-transform: uppercase; letter-spacing: 0.04em; margin-right: 4px; }
.lab.main { color: var(--navy); } .lab.second { color: var(--orange); }
table.compare { min-width: 640px; } table.compare tbody th { white-space: normal; }
table.compare .ours { background: var(--navy-tint); }
table.wide-l { min-width: 980px; }
.home { max-width: 1040px; }
.home .prose, .home .lede { max-width: 68ch; }
.check { list-style: none; padding-left: 0; }
.check li { padding-left: 1.6em; position: relative; }
.check li::before { content: ""; position: absolute; left: 0; top: 0.45em; width: 0.8em; height: 0.8em; border: 1.5px solid var(--teal); }
"""

TITLES = ["The transformer as interpretability sees it", "Reading a model's prediction", "Probing",
          "Activation patching", "Circuits, and how to evaluate them", "Sparse autoencoders",
          "Feature circuits and attribution graphs", "Steering", "Mechanisms over training", "Tricks and tips"]

SHORT = [
    "The parts of a transformer you will intervene on, and how to read and edit them with hooks.",
    "Turn a behaviour into a measurable task, then see which layers and components push the prediction.",
    "Train probes, check them against a control task, and test whether the model uses what they find.",
    "Copy activations between runs to find what causes a prediction, and see which of your choices change the answer.",
    "Find the components behind a behaviour, and measure how faithful that circuit really is.",
    "Use a pretrained sparse autoencoder to find features, and test them against a plain probe.",
    "Build circuits out of features, measure what the dictionary misses, and read a published attribution graph.",
    "Steer the model with a direction, and measure its effect, its side effects and whether it generalises.",
    "Watch a mechanism form across training checkpoints, then pull together what every method told you.",
    "The habits that keep your own experiments honest and fast: tokenisation traps, sanity checks, memory, and a reporting checklist.",
]

TIME = ["30 min reading<br>20 min code",
        "20 min reading, 2 videos<br>30 min code", "20 min reading, 3 videos<br>30 min code",
        "25 min reading, 3 videos<br>30 min code", "25 min reading, 3 videos<br>30 min code",
        "25 min reading, 3 videos<br>30 min code", "25 min reading, 2 videos<br>30 min code",
        "20 min reading, 2 videos<br>30 min code", "20 min reading, 2 videos<br>30 min code",
        "20 min reading<br>15 min code"]
# Which outline sections (1-based) carry one of the short videos.
VIDEO = {1: {2, 3}, 2: {1, 2, 4}, 4: {2, 4, 5}, 5: {2, 3, 5}, 6: {1, 4}, 7: {1, 3}, 8: {2, 3}}
NEEDS = ["–", "0", "1", "1", "3", "2", "4, 5", "2, 3", "2, 3", "1–3"]
NEEDS_WORDS = ["none", "lesson 0", "lesson 1", "lesson 1", "lesson 3", "lesson 2", "lessons 4 and 5",
               "lessons 2 and 3", "lessons 2 and 3", "lessons 1 to 3"]
NOTEBOOK = ["00_setup_and_hooks", "01_reading", "02_probing", "03_patching", "04_circuits", "05_saes",
            "06_feature_circuits", "07_steering", "08_training", "09_tips"]

# Outline data for lessons without a full page yet (3 and 9 have full pages).
OUT = {
  0: dict(fmt="Reading and code; no video", time="30 min reading · 20 min code",
    sections=[("Tokens in, logits out: embedding and unembedding", "4 min read"), ("The residual stream: a shared channel every component reads from and writes to", "8 min read"), ("Attention heads: where to look (QK) and what to move (OV)", "8 min read"), ("MLPs: reading from and writing to each position", "4 min read"), ("Hooks: caching an activation, and replacing one", "6 min read")],
    main="Run Pythia-70M on The key to the cabinets is, look inside the activation cache, and remove one attention head to see the prediction move.",
    second="A previous-token head in GPT-2 small: the simplest attention pattern there is, and the same code working on a second model.",
    brk="Self-check: predict three activation shapes, then write a hook that removes a given head and report what changes.",
    topics="tokens in, logits out; the residual stream as a shared channel; attention heads as where to look (QK) and what to move (OV); MLPs; hooks for caching and replacing activations.",
    reads=["Vaswani et al. (2017), Attention is all you need, NeurIPS.", "Elhage et al. (2021), A mathematical framework for transformer circuits, Transformer Circuits Thread.", "Biderman et al. (2023), Pythia: a suite for analyzing large language models across training and scaling, ICML."]),
  1: dict(fmt="Text and code, with short videos", time="20 min reading · 2 short videos · 30 min code",
    sections=[("Minimal pairs and the logit difference", "6 min video"), ("The logit lens, and why the tuned lens exists", "6 min video"), ("Direct logit attribution", "6 min video"), ("Direct effect is not total effect", "5 min video")],
    main="Agreement across a prepositional phrase in Pythia-70M: where along the layers does the preference for is appear, and which heads push it?",
    second="Greater-than in GPT-2 small (from the year 1732 to the year 17__): designing a metric when the answer is a range of tokens.",
    brk="Rank components by direct attribution and by the effect of removing them, and find one where the two rankings disagree.",
    topics="minimal pairs and the logit difference; the logit lens and the tuned lens; direct logit attribution; why direct effect is not total effect.",
    reads=["Linzen, Dupoux and Goldberg (2016), Assessing the ability of LSTMs to learn syntax-sensitive dependencies, TACL.", "Belrose et al. (2023), Eliciting latent predictions from transformers with the tuned lens, arXiv.", "Hanna, Liu and Variengien (2023), How does GPT-2 compute greater-than?, NeurIPS."]),
  2: dict(fmt="Text and code, with short videos", time="20 min reading · 3 short videos · 30 min code",
    sections=[("A linear probe and a layer sweep", "5 min video"), ("Selectivity and control tasks", "6 min video"), ("Difference of means: the simplest direction", "4 min video"), ("Decodable is not used: erase the direction and measure the behaviour", "7 min video"), ("When a probe finds information the model should ignore", "3 min video")],
    main="Probe the number of the subject across every layer of Pythia-70M, then the number of the attractor noun, which the model should ignore.",
    second="A sentiment direction in GPT-2 small: find it, remove it, and measure what happens to sentiment words.",
    brk="Remove the subject-number direction from the model and measure how much agreement drops, compared with removing a random direction.",
    topics="linear probes and layer sweeps; selectivity and control tasks; difference-of-means directions; erasing a direction to test use; probes that find information the model should ignore.",
    reads=["Hewitt and Liang (2019), Designing and interpreting probes with control tasks, EMNLP.", "Elazar, Ravfogel, Jacovi and Goldberg (2021), Amnesic probing: behavioral explanation with amnesic counterfactuals, TACL.", "Belinkov (2022), Probing classifiers: promises, shortcomings, and advances, Computational Linguistics."]),
  3: dict(fmt="Text and code, with short videos", time="25 min reading · 3 short videos · 30 min code", sections=[],
    main="The key to the cabinets against The keys to the cabinet in Pythia-70M, patched by layer and position, then by component.",
    second="Causal tracing of factual recall in GPT-2 XL, with Gaussian noise against token swaps.",
    brk="Rerun with a probability metric and with Gaussian noise; keep only the conclusions that hold in all three settings.",
    topics="clean and corrupted runs; denoising (sufficiency) and noising (necessity); patching by layer and position, then by component; how corruption and metric change the result; reporting normalised recovery.",
    reads=["Meng, Bau, Andonian and Belinkov (2022), Locating and editing factual associations in GPT, NeurIPS.", "Zhang and Nanda (2024), Towards best practices of activation patching in language models: metrics and methods, ICLR.", "Heimersheim and Nanda (2024), How to use and interpret activation patching, arXiv."]),
  4: dict(fmt="Text and code, with short videos", time="25 min reading · 3 short videos · 30 min code",
    sections=[("A circuit is defined relative to an ablation", "5 min video"), ("Attribution patching: every component in one backward pass", "6 min video"), ("Checking the ranking with real patching", "4 min video"), ("Faithfulness, completeness and minimality", "6 min video"), ("Why the same circuit gets different scores", "5 min video")],
    main="Find the agreement circuit in Pythia-70M, score it under three kinds of ablation, then test it on relative-clause sentences.",
    second="Indirect object identification in GPT-2 small: run the same pipeline and compare with the published circuit.",
    brk="Report how much the same circuit's faithfulness moves between ablation types and between sentence types.",
    topics="a circuit defined relative to an ablation; attribution patching; checking the ranking with real patching; faithfulness, completeness and minimality; why the same circuit gets different scores.",
    reads=["Wang et al. (2023), Interpretability in the wild: a circuit for indirect object identification in GPT-2 small, ICLR.", "Syed, Rager and Conmy (2024), Attribution patching outperforms automated circuit discovery, BlackboxNLP.", "Miller, Chughtai and Saunders (2024), Transformer circuit faithfulness metrics are not robust, COLM."]),
  5: dict(fmt="Text and code, with short videos", time="25 min reading · 3 short videos · 30 min code",
    sections=[("Why directions are not neurons", "4 min video"), ("What a sparse autoencoder learns", "5 min video"), ("Reading a feature: examples, dashboards, effects", "5 min video"), ("Evaluating a sparse autoencoder", "5 min video"), ("Where they fail, and baselines that beat them", "6 min video")],
    main="Find features for singular and plural subjects in Pythia-70M's sparse autoencoders, and compare them with the probe direction from lesson 2.",
    second="First-letter spelling in GPT-2 small: look for feature absorption, where one feature silently takes over another's job.",
    brk="Pit a probe built on the best single feature against the plain probe from lesson 2, on sentence types neither was trained on.",
    topics="superposition, intuitively; what a sparse autoencoder learns; reading a feature; evaluating a sparse autoencoder; absorption, splitting, dead features, and baselines that beat them.",
    reads=["Bricken et al. (2023), Towards monosemanticity: decomposing language models with dictionary learning, Transformer Circuits Thread.", "Chanin et al. (2024), A is for absorption: studying feature splitting and absorption in sparse autoencoders, arXiv.", "Kantamneni et al. (2025), Are sparse autoencoders useful? A case study in sparse probing, ICML."]),
  6: dict(fmt="Text and code, with short videos", time="25 min reading · 2 short videos · 30 min code",
    sections=[("Attribution patching on features", "6 min video"), ("Error nodes: what the dictionary misses", "6 min video"), ("Testing a feature circuit", "6 min video"), ("Attribution graphs and replacement models", "7 min video")],
    main="Rebuild part of the published agreement feature circuit in Pythia-70M, and measure how much of the effect runs through what the dictionary cannot explain.",
    second="The two-hop recall graph (Dallas, then Texas, then Austin), explored in the browser on Neuronpedia.",
    brk="Compare the faithfulness of your feature circuit with the component circuit from lesson 4 at the same size.",
    topics="attribution patching on features; error nodes; testing a feature circuit; attribution graphs and replacement models.",
    reads=["Marks et al. (2025), Sparse feature circuits: discovering and editing interpretable causal graphs in language models, ICLR.", "Ameisen et al. (2025), Circuit tracing: revealing computational graphs in language models, Transformer Circuits Thread.", "Lindsey et al. (2025), On the biology of a large language model, Transformer Circuits Thread."]),
  7: dict(fmt="Text and code, with short videos", time="20 min reading · 2 short videos · 30 min code",
    sections=[("Adding a direction to the residual stream", "5 min video"), ("Choosing layer, position and strength", "4 min video"), ("Effect, side effects and generalisation", "6 min video"), ("Baselines: a random direction, a feature, and simply prompting", "5 min video"), ("What steering does and does not show", "4 min video")],
    main="Push Pythia-70M from singular to plural with the direction from lesson 2, and measure what else changes on unrelated text.",
    second="The refusal direction in an open instruction-tuned model on Colab.",
    brk="Build the steering vector on one sentence type and test it on another, then compare with simply prompting the model.",
    topics="adding a direction; choosing layer, position and strength; effect, side effects and generalisation; baselines; what steering does and does not show.",
    reads=["Turner et al. (2023), Steering language models with activation engineering, arXiv.", "Tan et al. (2024), Analysing the generalisation and reliability of steering vectors, NeurIPS.", "Wu et al. (2025), AxBench: steering LLMs? Even simple baselines outperform sparse autoencoders, ICML."]),
  8: dict(fmt="Text and code, with short videos", time="20 min reading · 2 short videos · 30 min code",
    sections=[("Training checkpoints as an experimental tool", "3 min video"), ("Behaviour, decodability and mechanism, side by side", "6 min video"), ("Phase changes", "5 min video"), ("The algorithm stays, the components change", "5 min video"), ("Putting it together: what each method claimed", "6 min video")],
    main="Track agreement, the probe from lesson 2 and the components from lesson 3 across Pythia-70M's training. Is number decodable before the model uses it?",
    second="Induction heads forming in the same checkpoints.",
    brk="Find a checkpoint where the probe succeeds but the behaviour is at chance, and say what that means for probing claims.",
    topics="checkpoints as an experimental tool; behaviour, decodability and mechanism side by side; phase changes; stable algorithms with changing components; synthesis.",
    reads=["Olsson et al. (2022), In-context learning and induction heads, Transformer Circuits Thread.", "Tigges, Hanna, Yu and Biderman (2024), LLM circuit analyses are consistent across training and scale, NeurIPS.", "Arora, Jurafsky and Potts (2024), CausalGym: benchmarking causal interpretability methods on linguistic tasks, ACL."]),
  9: dict(fmt="Reading and code; no video", time="20 min reading · 15 min code", sections=[],
    main="", second="", brk="Take one result from an earlier notebook and run it through the reporting checklist.",
    topics="check the model can do the task first; tokenisation traps; one-line sanity checks; memory and speed; finding models, sparse autoencoders and checkpoints; a reporting checklist.",
    reads=["Heimersheim and Nanda (2024), How to use and interpret activation patching, arXiv.", "Fiotto-Kaufman et al. (2025), NNsight and NDIF: democratizing access to open-weight foundation model internals, ICLR.", "Sharkey et al. (2025), Open problems in mechanistic interpretability, arXiv."]),
}

LESSON9_BODY = """
    <section class="lesson-top">
      <div class="eyebrow">Lesson 9 · needs lessons 1 to 3</div>
      <h1>Tricks and tips</h1>
      <p class="lede">The earlier lessons each taught one method. This one collects the habits that make any of them work on your own question: checks that take one line, traps that cost a day, and a checklist to run before you report a result.</p>
      <div class="facts"><span><strong>20 min</strong> reading</span><span><strong>15 min</strong> notebook</span><span>No video</span></div>
      <div class="actions"><span class="btn off" aria-disabled="true">Open in Colab (at launch)</span></div>
      <div class="otp" aria-label="On this page">
        <button type="button" data-jump="t1">9.1 Check the model can do the task first</button>
        <button type="button" data-jump="t2">9.2 Tokenisation traps</button>
        <button type="button" data-jump="t3">9.3 Sanity checks that take one line</button>
        <button type="button" data-jump="t4">9.4 Memory and speed</button>
        <button type="button" data-jump="t5">9.5 Finding models, dictionaries and checkpoints</button>
        <button type="button" data-jump="t6">9.6 Before you report: a checklist</button>
      </div>
    </section>

    <section class="lsec" id="t1">
      <h2><span class="sn">9.1</span>Check the model can do the task first</h2>
      <p class="prose">Interpreting a behaviour the model does not have produces confident nonsense. Before any probe or patch, score the whole dataset and look at both the accuracy and the size of the logit difference. Analyse the items the model gets wrong separately, or drop them and say so.</p>
<pre class="code">lds = torch.stack([logit_diff(model(toks)) <span class="k">for</span> toks <span class="k">in</span> pairs_clean])
print(<span class="s">f"{(lds > 0).float().mean():.0%} correct, mean logit difference {lds.mean():.2f}"</span>)</pre>
    </section>

    <section class="lsec" id="t2">
      <h2><span class="sn">9.2</span>Tokenisation traps</h2>
      <ul class="prose">
        <li><strong>Leading spaces.</strong> <code>" is"</code> and <code>"is"</code> are different tokens. The word after another word almost always carries the space.</li>
        <li><strong>Single-token answers.</strong> A logit difference needs each answer to be one token. Check with <code>to_single_token</code>, which raises an error otherwise.</li>
        <li><strong>Equal lengths.</strong> A minimal pair only lines up position by position if both sentences have the same number of tokens. A plural can add a token.</li>
        <li><strong>The first token.</strong> TransformerLens adds a beginning-of-sequence token by default, so position 0 is not your first word.</li>
      </ul>
<pre class="code">model.to_str_tokens(<span class="s">"The key to the cabinets"</span>)   <span class="c"># look before you index positions</span>
model.to_single_token(<span class="s">" is"</span>)                     <span class="c"># fails loudly if the answer is two tokens</span></pre>
    </section>

    <section class="lsec" id="t3">
      <h2><span class="sn">9.3</span>Sanity checks that take one line</h2>
      <ul class="prose">
        <li>Patching every activation from the clean run should give recovery 1; patching nothing should give 0. If not, the metric or the normalisation is wrong.</li>
        <li>Compare every direction you find with a random direction of the same norm, and every probe with a control task.</li>
        <li>Rerun the headline result on templates you did not look at while developing it.</li>
      </ul>
<pre class="code"><span class="k">def</span> recovery(patched_ld):
    <span class="k">return</span> (patched_ld - corrupt_ld) / (clean_ld - corrupt_ld)

<span class="k">assert</span> abs(recovery(clean_ld) - 1) &lt; 1e-6     <span class="c"># everything clean: full recovery</span>
<span class="k">assert</span> abs(recovery(corrupt_ld)) &lt; 1e-6        <span class="c"># nothing patched: no recovery</span></pre>
    </section>

    <section class="lsec" id="t4">
      <h2><span class="sn">9.4</span>Memory and speed</h2>
      <ul class="prose">
        <li>Cache only the activations you need with <code>names_filter</code>, and run analysis under <code>torch.inference_mode()</code>.</li>
        <li>Batch your prompts rather than looping over single sentences.</li>
        <li>Screen many components with attribution patching (lesson 4), then confirm the top few with real patching.</li>
        <li>If a cell fails half-way through adding hooks, call <code>model.reset_hooks()</code> before trusting the next result.</li>
      </ul>
<pre class="code"><span class="k">with</span> torch.inference_mode():
    _, cache = model.run_with_cache(tokens, names_filter=<span class="k">lambda</span> name: name.endswith(<span class="s">"hook_resid_pre"</span>))</pre>
    </section>

    <section class="lsec" id="t5">
      <h2><span class="sn">9.5</span>Finding models, dictionaries and checkpoints</h2>
      <ul class="prose">
        <li><a href="https://www.neuronpedia.org">Neuronpedia</a> hosts sparse autoencoder features and attribution graphs you can explore before downloading anything.</li>
        <li>SAELens lists the pretrained sparse autoencoders it can load by name.</li>
        <li>Pythia models come with training checkpoints that TransformerLens can load directly.</li>
        <li>For models TransformerLens does not support, <a href="https://nnsight.net">nnsight</a> gives similar access to the model's internals.</li>
      </ul>
<pre class="code">early = HookedTransformer.from_pretrained(<span class="s">"pythia-70m-deduped"</span>, checkpoint_index=10)</pre>
    </section>

    <section class="lsec" id="t6">
      <h2><span class="sn">9.6</span>Before you report: a checklist</h2>
      <ul class="check prose">
        <li>Which experiment: denoising or noising, which ablation, which metric, which corruption.</li>
        <li>Which data: how many items, which templates, and whether a held-out set gave the same result.</li>
        <li>Which claim: decodable, necessary, sufficient, complete, or stable over training.</li>
        <li>Which baseline: random direction, control task, or prompting.</li>
        <li>What would refute it, and whether you tried.</li>
      </ul>
      <div class="breakit"><h3>Exercise</h3><p>Take one result from notebook 03 and run it through the checklist. Write down which item you could not answer yet.</p></div>
      <h3>Further reading</h3>
      <ul class="prose">
        <li>Heimersheim and Nanda (2024), <em>How to use and interpret activation patching</em>, arXiv.</li>
        <li>Fiotto-Kaufman et al. (2025), <em>NNsight and NDIF: democratizing access to open-weight foundation model internals</em>, ICLR.</li>
        <li>Sharkey et al. (2025), <em>Open problems in mechanistic interpretability</em>, arXiv.</li>
      </ul>
    </section>
"""


# ---- Shared tables, matching latex/mi_crash_course.tex (pages 1 and 2) ----
COVERS = [
    "Embedding and unembedding; the residual stream; attention as QK and OV; MLPs; hooks for caching and replacing activations",
    "Minimal pairs and the logit difference; logit lens and tuned lens; direct logit attribution; direct versus total effect",
    "Linear probes and layer sweeps; control tasks; difference of means; erasing a direction to test use",
    "Clean and corrupted runs; denoising and noising; patching by layer, position and component; how metric and corruption change the answer",
    "Attribution patching; verifying with real patching; faithfulness, completeness, minimality; sensitivity to ablation type",
    "Superposition; the SAE objective; reading features; evaluating SAEs; absorption and baselines that beat SAEs",
    "Attribution on features; error nodes; testing a feature circuit; attribution graphs and replacement models",
    "Adding a direction; layer and strength; effect, side effects, generalisation; baselines including prompting",
    "Checkpoints as a tool; behaviour, decodability and mechanism side by side; phase changes; synthesis of all methods",
    "Checking the task first; tokenisation traps; one-line sanity checks; memory and speed; where to find models and SAEs; a reporting checklist",
]
EXAMPLES = [
    ("cache and edit Pythia-70M", "a previous-token head, GPT-2 small"),
    ("where the preference for <em>is</em> appears", "greater-than, GPT-2 small"),
    ("subject and attractor number", "a sentiment direction, GPT-2 small"),
    ("the <em>key</em>/<em>keys</em> minimal pair", "factual recall, GPT-2 XL"),
    ("the agreement circuit under three ablations", "IOI, GPT-2 small"),
    ("number features against the lesson 2 probe", "feature absorption, GPT-2 small"),
    ("part of the published agreement feature circuit", "a two-hop recall graph, Neuronpedia"),
    ("steering singular to plural", "a refusal direction, Colab"),
    ("agreement across Pythia training", "induction heads forming"),
    ("snippets reuse the running case study", None),
]

COMPARE_TABLE = """<div class="scroll"><table class="compare">
  <thead><tr><th></th><th>Learn MI</th><th>ARENA, chapter 1</th><th class="ours">MI Crash Course</th></tr></thead>
  <tbody>
    <tr><th>Format</th><td>Written articles</td><td>Notebook exercises</td><td class="ours">Text with runnable code, short explanation videos</td></tr>
    <tr><th>Time to complete</th><td>Many hours of reading</td><td>Several weeks full time</td><td class="ours">About nine hours</td></tr>
    <tr><th>Compute</th><td>n/a</td><td>16 GB GPU and gated models for the modern methods</td><td class="ours">Laptop CPU or free Colab</td></tr>
    <tr><th>Method evaluation</th><td>Strong, in prose</td><td>Mostly in bonus material</td><td class="ours">In every lesson, done by the learner</td></tr>
    <tr><th>Running case</th><td>IOI, for patching and circuits</td><td>None across methods</td><td class="ours">One case study through every lesson, plus a second case each</td></tr>
    <tr><th>Training dynamics</th><td>None</td><td>Toy grokking</td><td class="ours">Real checkpoints (Pythia)</td></tr>
  </tbody>
</table></div>"""


def lesson_table(prefix=""):
    rows = ""
    for n in range(10):
        main, second = EXAMPLES[n]
        ex = f'<span class="lab main">Main</span> {main}'
        if second:
            ex += f'<br><span class="lab second">Second</span> {second}'
        tag = ' <span class="chip anchor">Sample</span>' if n in (3, 9) else ''
        rows += (f'<tr><td class="n">{n}</td><td><a class="lt" href="{prefix}lessons/lesson-{n}.html">{E(TITLES[n])}</a>{tag}</td>'
                 f'<td>{E(COVERS[n])}</td><td>{ex}</td><td><span class="time">{TIME[n]}</span></td><td>{NEEDS[n]}</td></tr>')
    return ('<div class="scroll"><table class="lessons wide-l"><thead><tr><th>#</th><th>Lesson</th><th>What it covers</th>'
            '<th>Examples</th><th>Time</th><th>Needs</th></tr></thead><tbody>' + rows + '</tbody></table></div>')


def topbar(prefix):
    return (f'<div class="topbar"><div class="topbar-in"><a class="brand" href="{prefix}index.html">MI Crash Course</a>'
            f'<div class="toplinks"><a href="{prefix}index.html#lessons">Lessons</a><a href="{prefix}syllabus.html">Syllabus</a>'
            f'<a href="{prefix}lessons/lesson-0.html">Start</a></div></div></div>')


def sidebar(current):
    def link(n):
        cur = ' aria-current="page"' if n == current else ''
        return f'<a href="lesson-{n}.html"{cur}><span class="n">{n}</span><span>{E(TITLES[n])}</span></a>'
    h = '<aside class="side" aria-label="Lessons"><nav>'
    h += '<a href="../index.html"><span class="n">·</span><span>Course home</span></a>'
    h += '<a href="../syllabus.html"><span class="n">·</span><span>Syllabus</span></a>'
    h += '<div class="grp">Before you start</div>' + link(0)
    h += '<div class="grp">Lessons</div>' + ''.join(link(n) for n in range(1, 9))
    h += '<div class="grp">After the lessons</div>' + link(9)
    return h + '</nav></aside>'


def pager(n):
    h = '<nav class="pager" aria-label="Lesson navigation">'
    if n > 0:
        h += f'<a class="prev" href="lesson-{n-1}.html"><span>Previous</span>{n-1} · {E(TITLES[n-1])}</a>'
    else:
        h += '<a class="prev" href="../index.html"><span>Back</span>Course home</a>'
    if n < 9:
        h += f'<a class="next" href="lesson-{n+1}.html"><span>Next</span>{n+1} · {E(TITLES[n+1])}</a>'
    return h + '</nav>'


def outline_body(n):
    m = OUT[n]
    h = (f'<section class="lesson-top"><div class="eyebrow">Lesson {n} · needs {E(NEEDS_WORDS[n])}</div>'
         f'<h1>{E(TITLES[n])}</h1><p class="lede">{E(SHORT[n])}</p>'
         f'<div class="facts"><span><strong>{E(m["time"])}</strong></span><span>{E(m["fmt"])}</span>'
         '<span class="chip status">Outline · full lesson in production</span></div>'
         '<div class="actions"><span class="btn off" aria-disabled="true">Open in Colab (at launch)</span></div></section>')
    h += '<section><h2>In this lesson</h2><ol class="outline-list prose">'
    for i, (t, d) in enumerate(m["sections"], 1):
        d = d.replace(" video", "").replace(" read", "")
        if i in VIDEO.get(n, ()):
            d += " · short video"
        h += f'<li>{n}.{i} {E(t)} <span class="min">· {E(d)}</span></li>'
    h += '</ol></section>'
    h += ('<section><h2>What you will run</h2><div class="stack-sm prose">'
          f'<p class="case anchor"><span class="chip anchor">Main example</span> {E(m["main"])}</p>'
          f'<p class="case contrast"><span class="chip contrast">Second case</span> {E(m["second"])}</p></div>'
          f'<div class="breakit"><h3>Break it</h3><p>{E(m["brk"])}</p></div></section>')
    h += '<section><h2>Further reading</h2><ul class="prose">' + ''.join(f'<li>{E(r)}</li>' for r in m["reads"]) + '</ul></section>'
    return h


def doc(title, body, prefix):
    return ('<!doctype html><html lang="en"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
            f'<title>{E(title)}</title>{FONTS}<style>{(SRC / "base.css").read_text() + EXTRA_CSS}</style></head>'
            f'<body>{body}<script>{COURSE_JS}</script></body></html>\n')


def lesson_page(n):
    if n == 3:
        content = (SRC / "lesson3_body.html").read_text()
    elif n == 9:
        content = LESSON9_BODY
    else:
        content = outline_body(n)
    body = (topbar("../") + '<div class="shell">' + sidebar(n) +
            f'<main><div class="view">{content}{pager(n)}</div></main></div>')
    return doc(f"Lesson {n}: {TITLES[n]} · MI Crash Course", body, "../")


DOWNLOAD_JS = """<script>
(async function () {
  var url = '%s';
  var btn = document.getElementById('dl-pdf'), msg = document.getElementById('dl-msg');
  if (!btn) return;
  var downloads = null, pdf = null;
  try { downloads = window.claude && window.claude.use ? await window.claude.use('downloads') : null; } catch (e) { downloads = null; }
  if (!downloads) {
    var a = document.createElement('a');
    a.className = 'btn primary'; a.href = url; a.setAttribute('download', 'MI-crash-course-syllabus.pdf'); a.textContent = 'Download PDF';
    btn.replaceWith(a); return;
  }
  try { var r = await fetch(url); if (r.ok) pdf = await r.blob(); } catch (e) { pdf = null; }
  if (!pdf) { msg.textContent = 'The PDF is not available right now. You can read the full syllabus online.'; return; }
  btn.hidden = false;
  btn.addEventListener('click', function () {
    msg.textContent = '';
    downloads.save({ filename: 'MI-crash-course-syllabus.pdf', data: pdf })
      .then(function () { msg.textContent = 'Saved.'; })
      .catch(function (e) {
        var c = e && e.code;
        msg.textContent = c === 'declined' ? 'Download cancelled.' : c === 'rate_limited' ? 'A download prompt is already open.' : 'The download is not available here. You can read the syllabus online.';
      });
  });
})();
</script>"""


def home_page():
    css = (SRC / "base.css").read_text() + EXTRA_CSS
    return f"""<title>MI Crash Course</title>
<meta name="claude:viewport-fit-sides" content="cover">
{FONTS}
<style>{css}</style>
{topbar('')}
<div class="home">
  <section class="hero">
    <div class="eyebrow">Crash course · mechanistic interpretability of language models</div>
    <h1>MI Crash Course</h1>
    <p class="lede">A crash course that takes you from Python and PyTorch to running and judging mechanistic interpretability experiments on language models your laptop can hold.</p>
    <div class="facts"><span><strong>10</strong> lessons</span><span>Text and code first, short videos where they help</span><span>Runs on a laptop CPU or free Colab</span><span>Open models only</span></div>
    <div class="actions"><a class="btn primary" href="lessons/lesson-0.html">Start with lesson 0</a><a class="btn secondary" href="lessons/lesson-1.html">I know transformers: go to lesson 1</a></div>
  </section>

  <section>
    <h2>Why this course?</h2>
    <p class="prose">Mechanistic interpretability asks how a language model computes what it outputs. Its methods are easy to run and easy to misread. A probe can reach high accuracy on information the model never uses. A patching experiment can name different components depending on how you corrupt the input. A circuit can look faithful under one ablation and not under another. This course teaches each method with the test that tells you how far to trust it.</p>
  </section>

  <section>
    <h2>Who it is for</h2>
    <ul class="prose">
      <li>Researchers and students in NLP or machine learning who want to start doing mechanistic interpretability.</li>
      <li>Linguists with some machine-learning experience who want to test claims about how models handle language.</li>
      <li>You need Python, basic PyTorch and linear algebra up to projections. Lesson 0 covers the transformer; a ten-question self-check tells you whether you can skip it.</li>
    </ul>
  </section>

  <section>
    <h2>What you will be able to do</h2>
    <ol class="prose">
      <li>Turn a behaviour of an open model into a measurable task, run activation patching on it, and report which conclusions survive a change of metric or corruption.</li>
      <li>Train a linear probe against a control baseline, and test whether the model actually uses what the probe finds.</li>
      <li>Find a circuit with attribution patching, and report how faithful it is under at least two ablation schemes.</li>
      <li>Use a pretrained sparse autoencoder to locate features, steer a model with a direction, and compare both against simple baselines.</li>
      <li>Given any interpretability result, say what kind of claim it supports and name the experiment that could refute it.</li>
    </ol>
  </section>

  <section id="lessons">
    <h2>Lessons</h2>
    <p class="prose">Each lesson is its own page of text and runnable code, with a notebook that runs alongside. Most lessons add two or three short videos, a few minutes each, for the ideas that are easier to see than to read. Take them in order, or follow the "Needs" column.</p>
    {lesson_table()}
    <p class="note">Tools: TransformerLens, SAELens and Neuronpedia. Models: Pythia-70M, GPT-2 small, and a few larger open models on free Colab.</p>
  </section>

  <section>
    <h2>Syllabus</h2>
    <div class="syl-card">
      <p>The full syllabus: course description, outcomes, format, assessment, a suggested timetable, and every lesson with its topics, examples and readings.</p>
      <div class="actions"><a class="btn secondary" href="syllabus.html">Read the syllabus</a><button type="button" class="btn primary" id="dl-pdf" hidden>Download PDF</button></div>
      <p class="dlmsg" id="dl-msg" aria-live="polite"></p>
    </div>
  </section>

  <section class="beyond">
    <h2>Beyond this course</h2>
    <p class="prose">Looking for breadth or depth beyond a crash course? <a href="https://learnmechinterp.com/topics/">Learn MI</a> is a wide written reference, and <a href="https://learn.arena.education/">ARENA</a> offers weeks of in-depth exercises. Every lesson here ends with pointers to both.</p>
  </section>

  <footer class="foot">Design draft of the course page. Lessons 3 and 9 are written as samples; the others show their outline.</footer>
</div>
{DOWNLOAD_JS % 'syllabus.pdf'}
"""


def syllabus_page():
    readings = [
        "Elhage et al. (2021), <em>A mathematical framework for transformer circuits</em>, Transformer Circuits Thread.",
        "Linzen, Dupoux and Goldberg (2016), <em>Assessing the ability of LSTMs to learn syntax-sensitive dependencies</em>, TACL.",
        "Hewitt and Liang (2019), <em>Designing and interpreting probes with control tasks</em>, EMNLP.",
        "Zhang and Nanda (2024), <em>Towards best practices of activation patching in language models: metrics and methods</em>, ICLR.",
        "Miller, Chughtai and Saunders (2024), <em>Transformer circuit faithfulness metrics are not robust</em>, COLM.",
        "Kantamneni et al. (2025), <em>Are sparse autoencoders useful? A case study in sparse probing</em>, ICML.",
        "Marks et al. (2025), <em>Sparse feature circuits: discovering and editing interpretable causal graphs in language models</em>, ICLR.",
        "Tan et al. (2024), <em>Analysing the generalisation and reliability of steering vectors</em>, NeurIPS.",
        "Tigges, Hanna, Yu and Biderman (2024), <em>LLM circuit analyses are consistent across training and scale</em>, NeurIPS.",
        "Heimersheim and Nanda (2024), <em>How to use and interpret activation patching</em>, arXiv.",
    ]
    rtab = ''.join(f'<tr><td class="n">{n}</td><td>{E(TITLES[n])}</td><td>{r}</td></tr>' for n, r in enumerate(readings))
    body = topbar('') + f"""<div class="home syl">
  <section class="hero">
    <div class="eyebrow">Syllabus</div>
    <h1>MI Crash Course syllabus</h1>
    <p class="lede">Mechanistic interpretability of language models.</p>
    <div class="actions"><button type="button" class="btn primary" id="dl-pdf" hidden>Download PDF</button><a class="btn secondary" href="index.html">Course home</a></div>
    <p class="dlmsg" id="dl-msg" aria-live="polite"></p>
  </section>

  <section><h2>Introduction</h2>
    <p class="prose">Mechanistic interpretability asks how a language model computes what it outputs. Its methods are easy to run and easy to misread. A probe can reach high accuracy on information the model never uses. A patching experiment can name different components depending on how the input is corrupted. A circuit can look faithful under one ablation and not under another.</p>
    <p class="prose">This crash course teaches the main methods of the field, one per lesson, each with the test that tells you how far to trust it. Lessons are written text with runnable code; a few short videos explain the key ideas. One running case study threads through every lesson, so the methods can be compared on the same mechanism, and each lesson also tries its method on a second behaviour. All code runs on a laptop CPU or free Colab, with open models only.</p>
  </section>

  <section><h2>Who it is for</h2><ul class="prose">
    <li>Researchers and students in NLP or machine learning who want to start doing mechanistic interpretability.</li>
    <li>Linguists with some machine-learning experience who want to test claims about how models handle language.</li>
    <li>Prerequisites: Python, basic PyTorch, and linear algebra up to projections. Lesson 0 covers the transformer; a ten-question self-check tells learners whether they can skip it.</li></ul></section>

  <section><h2>Expected outcomes</h2><p class="prose">By the end of the course a learner can:</p><ol class="prose">
    <li>turn a behaviour of an open model into a measurable task, run activation patching on it, and report which conclusions survive a change of metric or corruption;</li>
    <li>train a linear probe against a control baseline, and test whether the model uses what the probe finds;</li>
    <li>find a circuit with attribution patching, and report how faithful it is under at least two ablation schemes;</li>
    <li>use a pretrained sparse autoencoder to locate features, steer a model with a direction, and compare both against simple baselines;</li>
    <li>given an interpretability result, say what kind of claim it supports (decodable, necessary, sufficient, complete, stable over training) and name the experiment that could refute it.</li></ol></section>

  <section><h2>Course plan</h2>
    <p class="prose">Ten lessons. Each lesson is a page of text with runnable code and a notebook of about 30 minutes. Most lessons add two or three short videos of 3 to 6 minutes, each explaining one idea; the text never depends on them. <em>Main</em> is the running case study (subject–verb agreement in Pythia-70M); <em>second</em> is the other behaviour each lesson tries.</p>
    {lesson_table()}
    <div class="scroll"><table>
      <tbody>
        <tr><th>Break it</th><td>Every lesson ends with a stress test: the learner changes the metric, the corruption, the ablation or the prompts, and keeps only the conclusions that survive.</td></tr>
        <tr><th>Order</th><td>Lessons build on the ones in the <em>Needs</em> column. Short paths for limited time: 1–3–4 (circuits) and 1–2–7 (directions).</td></tr>
        <tr><th>Videos</th><td>Twenty short videos, about 80 minutes in all, for ideas that are easier to see than to read. The text and notebooks carry the course on their own.</td></tr>
      </tbody></table></div>
  </section>

  <section><h2>Format and materials</h2>
    <div class="scroll"><table>
      <tbody>
        <tr><th>Lesson pages</th><td>Written text with runnable code is the core of every lesson; where it helps, a short video explains one idea, and the text covers everything the video says.</td></tr>
        <tr><th>Notebooks</th><td>One per lesson, about 30 minutes each. Notebook <code>00_setup_and_hooks</code> builds the dataset and metric that every later notebook imports.</td></tr>
        <tr><th>Tools</th><td>TransformerLens, SAELens, and Neuronpedia in the browser.</td></tr>
        <tr><th>Models and compute</th><td>Pythia-70M (laptop CPU) for the running case study; GPT-2 small and a few larger open models on free Colab for second cases. No gated models, no API keys, no large downloads.</td></tr>
        <tr><th>Assessment</th><td>No exam. Each notebook ends with a graded cell that checks the matching outcome, and each lesson page ends with short questions with feedback. Lesson 8 closes with a synthesis table of what each method showed about the running case study.</td></tr>
        <tr><th>Accessibility</th><td>The text covers everything the videos say, so the course can be followed by reading alone; every video is captioned. Notebooks run in a browser through Colab.</td></tr>
      </tbody></table></div>
  </section>

  <section><h2>Suggested timetable</h2>
    <div class="scroll"><table><thead><tr><th>Session</th><th>Lessons</th><th>Time</th></tr></thead><tbody>
      <tr><td>1</td><td>0 Transformer basics; 1 Reading a prediction; 2 Probing; 3 Activation patching</td><td class="num">about 3.5 h</td></tr>
      <tr><td>2</td><td>4 Circuits; 5 Sparse autoencoders; 6 Feature circuits</td><td class="num">about 3 h</td></tr>
      <tr><td>3</td><td>7 Steering; 8 Mechanisms over training; 9 Tricks and tips</td><td class="num">about 2.5 h</td></tr>
    </tbody></table></div>
  </section>

  <section><h2>Core reading, one per lesson</h2>
    <div class="scroll"><table><thead><tr><th>#</th><th>Lesson</th><th>Reading</th></tr></thead><tbody>{rtab}</tbody></table></div>
    <p class="note">Each lesson page lists two further readings.</p>
  </section>

  <section class="beyond"><h2>Going further</h2><p class="prose">For breadth, <a href="https://learnmechinterp.com/topics/">Learn MI</a> is a wide written reference. For depth, <a href="https://learn.arena.education/">ARENA</a> offers weeks of in-depth exercises. Every lesson ends with pointers to the matching material in both.</p></section>
</div>
{DOWNLOAD_JS % 'syllabus.pdf'}"""
    return doc("Syllabus · MI Crash Course", body, "")

COURSE_JS = """(function () {
  document.addEventListener('click', function (e) {
    var j = e.target.closest('[data-jump]');
    if (j) { var t = document.getElementById(j.dataset.jump); if (t) t.scrollIntoView({ behavior: 'smooth', block: 'start' }); return; }
    var b = e.target.closest('.quiz .opts button');
    if (b) {
      var q = b.closest('.quiz');
      q.querySelectorAll('.opts button').forEach(function (x) { x.classList.remove('right', 'wrong'); });
      b.classList.add(b.dataset.ok === '1' ? 'right' : 'wrong');
      q.querySelector('.fb').textContent = b.dataset.fb;
    }
  });
})();
"""


def ascii_html(s):
    """Write every non-ASCII character as a numeric entity, so a page reads correctly
    whatever encoding the browser assumes (for example when opened straight from disk).
    Safe here because every <style> and <script> block is plain ASCII."""
    return "".join(c if ord(c) < 128 else f"&#{ord(c)};" for c in s)


def write(path, text):
    path.write_text(ascii_html(text), encoding="ascii")


def make_syllabus_tex():
    """Write syllabus/syllabus.tex as a standalone copy of ../latex/mi_crash_course.tex with the
    production schedule (page 4) removed. Skipped when the full document is not next to this folder,
    as in the public repository, where syllabus.tex is already the learner-only version."""
    full = ROOT.parent / "latex" / "mi_crash_course.tex"
    if not full.exists():
        return
    t = full.read_text()
    start = t.index("% The syllabus build")
    end = t.index("\\fi\n", t.index("\\ifdefined\\noschedule")) + len("\\fi\n")
    t = t[:start] + t[end:]
    t = t.replace("% MI Crash Course: overview, course plan, syllabus and production schedule (four pages)",
                  "% MI Crash Course syllabus (three pages). Generated by build.py; edit the source document, not this copy.")
    (ROOT / "syllabus" / "syllabus.tex").write_text(t)


def main():
    (ROOT / "lessons").mkdir(exist_ok=True)
    # The home page is wrapped by the viewer's skeleton on claude.ai, but it is served raw when a
    # lesson page links back to it, so it declares its own charset first.
    home = home_page()
    cut = home.index('<div class="topbar">')
    # GitHub Pages and local viewing: a complete document.
    write(ROOT / "index.html",
          '<!doctype html><html lang="en"><head><meta charset="utf-8">'
          '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">\n'
          + home[:cut] + '</head><body>\n' + home[cut:] + '</body></html>\n')
    # claude.ai artifact: the viewer adds its own skeleton, so publish the page without one.
    write(ROOT / "_artifact_home.html", '<meta charset="utf-8">\n' + home)
    make_syllabus_tex()
    write(ROOT / "syllabus.html", syllabus_page())
    for n in range(10):
        write(ROOT / "lessons" / f"lesson-{n}.html", lesson_page(n))
    pdf = ROOT / "syllabus" / "syllabus.pdf"
    if pdf.exists():
        shutil.copy(pdf, ROOT / "syllabus.pdf")
    print("built", sorted(str(p.relative_to(ROOT)) for p in ROOT.rglob("*.html")))


if __name__ == "__main__":
    main()
