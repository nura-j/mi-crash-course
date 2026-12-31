# Lesson 1: video outlines

## 1.2 The logit lens (4 min)

Open with the residual stream drawn as a line through six layers, with the unembedding at the end. Slide the unembedding to the left, so that it reads the stream after layer 4, then layer 3, and so on. Run the notebook cell on *The key to the cabinets* and read out the top words: unrelated words early on, *is* only after layer 5. Then show the averaged curve and pause at −8. Ask why the model would prefer the wrong verb so strongly. Add the second curve, with a singular attractor, and point out the mirror image: early on, the lens reads the nearest noun. End with the limits. The lens looks at one position and expects the output format. Mention in one sentence what the tuned lens changes: a trained translation for each layer.

## 1.3 Direct logit attribution (4 min)

Start from the sum: embedding plus every head plus every MLP equals the final residual stream. Draw the direction from *are* to *is* and project each term on it, one at a time, as arrows that add up to 2.54. Explain the layer norm as a common divisor that we hold fixed. Switch to the heatmap from the notebook and read the three largest cells: head 5.5 (2.07), MLP 0 (−0.72) and head 4.0 (0.70). Show the check that the parts add up to the model's own logit difference. Finish with the question the method cannot answer. Draw a path from MLP 0 to head 5.5 to the output and ask who gets the credit. Then show the scatter plot against removal effects, with MLP 0 and MLP 5 far off any rising line.
