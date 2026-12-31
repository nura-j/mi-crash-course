# Progress

Work through parts 1 to 6 in order. Resume from the first part that is not marked done.

## Part 1. Technical checks, notebooks 00 and 03: done

**Done.** `checks/` (six check scripts, `RESULTS.md`, `check_site.py`), `requirements.txt`, `notebooks/agreement.py` (dataset and metric), `notebooks/plots.py`, `notebooks/grading.py`, notebooks 00 and 03, and lesson 3 with measured results. `build.py` uses `src/lessonN_body.html` when it exists; all other pages were byte-identical after that change. All lesson 9 snippets were run and pass.

**Main results** (Pythia-70M-deduped)
- Agreement accuracy: simple 1.00, prepositional phrase 0.98, within a relative clause 0.995, across a relative clause 0.95 (attractor of the other number, 200 sentences each).
- Patching, 100 pairs: the subject token restores 0.88 or more of the logit difference at every layer; MLP 0 recovers 0.93 and head 5.5 recovers 0.80. The subject result survives a probability metric and Gaussian noise; the preposition and attractor effects do not.

**Different from the outline**
- First-letter absorption is not visible with the GPT-2 small SAEs, so lesson 5 uses the published Gemma Scope example.
- The refusal check ran on CPU, so it is reported rather than marked "needs GPU".
- `load_model` turns off TransformerLens' weight centring for Pythia, because the public SAEs need raw activations.
- Lesson 3's snippets now use the shared module. The planned token swap for the GPT-2 XL part had to be a landmark with the same number of tokens (*The Colosseum*).

**For a human to check**
- The interpretation of MLP 0 and of the path through the preposition in lesson 3 (consistent with the data, not tested further).
- The Colab set-up cell and `requirements-colab.txt`: they could not be tested here.

**Needs a GPU:** GPT-2 XL factual recall in notebook 03. The code was smoke-tested with GPT-2 small only.

## Part 2. Lessons 1 and 2: done

**Main results**
- Lesson 1: with an attractor of the other number, the logit lens prefers the wrong verb until layer 3 and mirrors the matching case, so it reads the nearest noun; the correct preference appears after layer 4. Head 5.5 writes 2.07 of the 2.54 logit difference directly. Rank correlation between direct attribution and zero-ablation effect: −0.08. Greater-than in GPT-2 small: 0.963 of the probability on correct years.
- Lesson 2: subject number is decodable at the subject from the embedding (unseen nouns) and at the last position from layer 2 (0.94). The logistic probe also learns random word labels (0.98), so its selectivity is 0.02. Erasing the direction at the subject takes accuracy to about 0.5. The sentiment direction in GPT-2 small accounts for about half of the behaviour (4.04 to 2.08).

**Different from the outline**
- The attractor's number was planned as information the model ignores. It is not ignored: erasing it improves agreement (2.6 to about 3.1). Lesson 2 reports this.
- Removing MLP 5 raises the logit difference. The notebook shows this comes from the layer norm's divisor (predicted 4.95, measured 4.94).

**For a human to check**
- Two papers cited beyond the outline: Marvin and Linzen (2018) and Tigges et al. (2023), both named in the plan's text; check the bibliographic details.
- The random-direction baseline in lesson 2 uses one random direction, and the text says why it is a weak baseline.

**Needs a GPU:** nothing.

## Part 3. Lessons 4, 5, 7 and 8: done

**Main results**
- Lesson 4: eight components score 0.88 (mean), 0.74 (resample) and −0.22 (zero ablation) on `pp`, and 0.95, 0.80 and 0.09 on `across_rc`. Attribution patching matches real patching (rank correlation 0.91) except for MLP 0 (0.41 against 0.93). IOI: 13 of the top 15 heads are in the published circuit.
- Lesson 5: latent 15769 (after layer 1) separates plural from singular subjects on all templates, but only after words like *the* and *my*; after *Some*, *No* and *Other* it is at chance while probes stay at 0.97 or better. Splicing in the SAE after layer 2 keeps 98% of the variance but lowers the logit difference from 2.50 to 1.66.
- Lesson 7: at strength 1 the number vector flips every held-out sentence (KL 0.37 per token). At strength 0.5: 0.78 (`pp`), 0.67 (`across_rc`), 0.97 (`within_rc`), 0.60 (`simple`). Prompting flips at most 1%. Refusal in Qwen2.5-1.5B-Instruct: 8/8 to 0/8 when the direction is removed, 0/8 to 8/8 on harmless requests when it is added.
- Lesson 8: at step 512 the model agrees with the nearest noun (1.00 with a matching attractor, 0.06 with a differing one) while a probe reads the subject's number at 0.98. Agreement with the subject and induction heads both appear by step 1,000; relative clauses by step 36,000.

**Different from the outline**
- The circuit was expected to lose faithfulness on relative clauses. It does not.
- Absorption was not found in GPT-2 small; the lesson says so and points to the published example.
- Steering generalises perfectly at strength 1, so the lesson also tests strength 0.5.
- The KL measurement and the refusal experiment ran on CPU. The refusal cell is off by default (`RUN_REFUSAL`).

**For a human to check**
- Lesson 5 quotes the automatic Neuronpedia label of latent 15769 as it was when we looked; labels can change.
- Lesson 7: refusal counts rest on 8 harmful and 8 harmless prompts and on how the reply opens. The prompts are printed in the notebook; the replies are not.
- (Resolved in part 4: the summaries of Wu et al. (2025) and Kantamneni et al. (2025) were checked against the papers.)
- Lesson 8 says Pythia has no public checkpoint between steps 512 and 1,000.

**Needs a GPU:** nothing. Colab is recommended for the refusal cell.

## Part 4. Lesson 6: done

**Main results**
- After layer 5 at the last position, the SAE error alone recovers 0.56 of the logit difference and all latents together 0.43. At the subject the latents recover 0.70 to 1.10.
- Feature circuits with error nodes: about 0.6 at 300 latents and 0.7 at 1,000. Without error nodes: never above 0.24, and −0.07 when every latent is kept. Eight latents score 0.01, against 0.74 to 0.88 for the eight components of lesson 4.
- Public Gemma-2-2B graph for the Dallas prompt: largest direct inputs to *Austin* are error nodes (11.6), *Texas* features (6.6) and the word *Dallas* (4.7).

**Different from the outline**
- The contrast stays in the text; it did not run long.
- The notebook downloads the published graph as data (3 MB) so that the questions can be checked automatically.
- The authors' interventions were done on Claude 3.5 Haiku and the public graph is for Gemma-2-2B. The lesson says which is which.
- Statements about Marks et al., Lindsey et al., Wu et al., Kantamneni et al. and Tigges et al. were checked against the papers. This corrected one sentence in lesson 8.

**For a human to check**
- Grouped edge weights in the Dallas graph depend on the group names stored with it on Neuronpedia, which its author can change.
- Statements about Ameisen et al. (methods paper) were checked only through the companion paper by Lindsey et al.; that the layer-norm divisors are also copied comes from knowledge of the paper.

**Needs a GPU:** nothing.

## Part 5. Lesson 0: done

**Main results**
- Head 5.5 gives weight 1.00 to the subject from the last position. Zeroing it lowers the logit difference from 2.52 to 1.42 on the anchor sentence without changing the answer; on 200 `pp` sentences the average drop is 2.05 and 44% become wrong.
- GPT-2 small head 4.11 is a previous-token head (average attention 1.00). Zeroing it changes the loss on one text from 3.438 to 3.452.

**Different from the outline**
- Lesson 0 has a "Break it" section (one sentence against many), because every lesson was meant to end with one.
- The example prompt stops before the verb (*The key to the cabinets*), so that the model's prediction *is* the verb.

**For a human to check**
- The self-check: ten questions with a suggested pass mark of nine.

**Needs a GPU:** nothing.

## Part 6. Lesson 9 and the final test: done

**Main results**
- All ten notebooks pass in a clean environment built from `requirements.txt`, in 0.3 to 2.5 minutes each, and reproduce the saved numbers exactly (`checks/FINAL_TEST.md`).
- Lesson 9: head 5.5's recovery of 0.80 beats random changes of the same size (0.00) and holds on `across_rc` (0.75), but is only 0.37 on `simple` and 0.52 on `within_rc`.

**Different from the outline**
- Lesson 9 moved from `LESSON9_BODY` in `build.py` to `src/lesson9_body.html`, like the other lessons, and gained outputs, two questions and a summary.
- Video lengths on the pages were shortened to fit the syllabus (3 to 6 minutes each, 83 minutes in all). The section budgets in the outline would have added up to 111.

**For a human to check**
- Colab: links work only after a merge to `main`; the set-up cell is untested there.
- Links to ARENA, Learn MI and nnsight, and the ARENA section numbers.
- Whether `PROGRESS.md` should stay in the public repository.

**Needs a GPU:** GPT-2 XL factual recall (notebook 03).

**Videos to record:** all 20. Lesson 1 (2), 2 (3), 3 (3), 4 (3), 5 (3), 6 (2), 7 (2), 8 (2). Outlines are in `videos/`.
