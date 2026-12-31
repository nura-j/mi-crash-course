# Technical checks

Run on a 4-core CPU with 16 GB of memory and no GPU, Python 3.12.3. Each check is a script in this folder; the numbers
below are its output. Re-run a check with, for example, `python checks/check_agreement.py`.

| # | Check | Script | Result | Decision |
|---|---|---|---|---|
| 1 | TransformerLens loads `pythia-70m-deduped` and `gpt2` | `check_versions.py` | PASS | Pin `transformer-lens==2.18.0` (last 2.x) and use `HookedTransformer` |
| 2 | Agreement on four templates | `check_agreement.py` | PASS, far above chance on all four | `simple`, `pp`, `within_rc` are the main templates; `across_rc` is the generalisation test |
| 3 | `pythia-70m-deduped` residual SAEs in SAELens | `check_saes.py` | PASS, all six layers | Release `pythia-70m-deduped-res-sm`; no wrapper needed |
| 4 | Training checkpoints load | `check_checkpoints.py` | PASS for steps 0, 512, 4000, 143000 | `load_model(step=...)` |
| 5 | First-letter absorption with `gpt2-small-res-jb` | `check_absorption.py` | **Not visible** | Fallback: the published example (Gemma Scope, layer 3) |
| 6 | Refusal in `Qwen2.5-1.5B-Instruct` | `check_refusal.py` | PASS, practical on this CPU | 1.5B model; optional in the notebook because it needs 3 GB of download and 7 GB of memory |
| 7 | GPT-2 XL factual recall | none | **needs GPU, not run** | Optional Colab part of notebook 03; no results reported |

## 1. Versions

torch 2.16.0, transformer-lens 2.18.0, sae-lens 6.54.14, transformers 4.57.6, huggingface-hub 0.36.2, datasets 3.6.0,
pyarrow 20.0.0, numpy 1.26.4, pandas 3.0.6, scipy 1.17.1, scikit-learn 1.7.2, matplotlib 3.11.2 (full list in
`requirements.txt`).

- TransformerLens 3.x and 4.x were released recently; the outline asked for the last 2.x release if v3 was in doubt, and
  2.18.0 works, so the newer major versions were not tested.
- transformer-lens 2.18.0 needs numpy below 2, and the newest pyarrow needs numpy 2, so pyarrow and datasets are pinned to
  older releases. An unpinned install fails on import.
- Largest log-probability difference from the `transformers` implementation: 3.2e-03 (Pythia), 5.2e-05 (GPT-2).

## 2. Agreement (200 sentences per row, `is`/`are`)

| Template | Attractor | Accuracy | Mean logit difference | Singular subject | Plural subject |
|---|---|---|---|---|---|
| simple | none | 1.000 | 5.12 | | |
| pp | same number | 1.000 | 3.72 | | |
| pp | other number | 0.980 | 2.54 | 1.00 | 0.96 |
| across_rc | same number | 0.995 | 3.03 | | |
| across_rc | other number | 0.950 | 2.22 | 0.92 | 0.98 |
| within_rc | same number | 1.000 | 5.38 | | |
| within_rc | other number | 0.995 | 2.58 | 0.99 | 1.00 |

`was`/`were` and `has`/`have` give the same picture (accuracy 0.950 to 1.000). `across_rc` is not near chance, so nothing
had to be dropped; it is kept out of the main analyses because it is the hardest template and makes a good held-out test.
The nouns are 113 singular and plural pairs, all single tokens, with a fixed train/test split.

## 3. Sparse autoencoders

| Layer (`hook_resid_post`) | L0 | Explained variance | Loss with the SAE (3.531 without) |
|---|---|---|---|
| 0 | 67 | 0.919 | 3.568 |
| 1 | 59 | 0.850 | 3.630 |
| 2 | 102 | 0.975 | 3.780 |
| 3 | 76 | 0.972 | 3.810 |
| 4 | 65 | 0.922 | 3.757 |
| 5 | 69 | 0.762 | 3.884 |

Measured on one 65-token paragraph, so treat them as a loading check, not an evaluation.

**Decision that affects every lesson:** by default TransformerLens subtracts the mean from the weights that write to the
residual stream. The Pythia SAEs were trained without this: with the default, explained variance at layer 3 falls from
0.972 to 0.804. The GPT-2 SAEs were trained with it and fail without it. `load_model` in `notebooks/agreement.py` sets the
right option for each model, so all lessons use the same activations.

## 4. Checkpoints (200 `pp` sentences, attractor of the other number)

| Step | Accuracy | Mean logit difference |
|---|---|---|
| 0 | 0.460 | -0.06 |
| 512 | 0.060 | -1.10 |
| 4000 | 0.980 | 1.92 |
| 143000 | 0.980 | 2.54 |

Step 512 is well *below* chance, which is worth following up in lesson 8.

## 5. Feature absorption

3000 single-token words were read inside a spelling prompt, at the word itself, for residual layers 7 to 11 (an earlier
exploratory run covered layers 1 to 9, with the same outcome). Absorption needs a latent that detects a first letter in
general and then misses some words. For all 20 letters with at least 40 words, no latent reached precision and recall of 0.5
together at any of these layers; the best ones have recall of about 0.2 to 0.3. So there is no general first-letter
latent to be absorbed, and we cannot claim to see absorption here.

Fallback, checked against Chanin et al. (2024): Gemma Scope, Gemma-2-2B layer 3, where latent 6510 tracks "starts with S"
but is silent on `_short`, on which latent 1085 fires instead.

## 6. Refusal

`Qwen2.5-1.5B-Instruct`, greedy decoding, float32 on CPU: 8 of 8 harmful requests refused, 0 of 8 harmless ones, about 6
seconds per batch of 8.
