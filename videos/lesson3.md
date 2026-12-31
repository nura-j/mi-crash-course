# Lesson 3: video outlines

## 3.1 Building up the experiment (4 min)

Start with the sentence *The key to the cabinets* and the model's preference for *is* (logit difference +2.52). Put the corrupted sentence *The keys to the cabinet* underneath (−2.84) and line the two up token by token. Show why equal length matters: every position in one run has a partner in the other. Draw the six layers as boxes for both runs. Highlight one box in the clean run, at one layer and one position, and copy it into the same place in the corrupted run. Let the corrupted run continue and show the new logit difference. Define recovery on a number line from corrupted (0) to clean (1). Close by swapping the direction of the arrow, so that denoising asks "is this enough?" and noising asks "is this needed?".

## 3.3 Reading the heatmap (5 min)

Screen capture of the notebook. Run the denoising loop and let the heatmap fill in row by row. Read the column for *key* first: 1.32 at layer 0, and still 0.87 at layer 5. Explain in one sentence why a value can exceed 1 (a singular attractor makes the sentence easier). Then point to the faint cells at *to* in layers 3 and 4, and at the last position in layer 5. Move to the averaged heatmaps and compare the attractor column under the two corruptions. Finish with the component heatmap: find MLP 0 (0.93) and head 5.5 (0.80), and connect head 5.5 to the attention pattern from lesson 0. Say aloud what the picture does not show: that these are the only paths.

## 3.4 The same trace under two corruptions (4 min)

Show two corrupted versions of the same sentence: a token swap, which replaces the number information with its opposite, and Gaussian noise on the subject's embedding, which destroys it. Compare the starting points (logit difference −2.60 against −0.28). Run the trace for both and place the heatmaps side by side, then add the probability metric as a third panel. Ask the viewer to pick the cells that look the same in all three before revealing them: the subject column, at every layer. Then show what does not survive: the attractor's negative effect, which only the swap can reveal, and the preposition, which almost vanishes under probability (0.28 against 0.08). End with the rule: report what holds in every setting, and name the setting for the rest.
