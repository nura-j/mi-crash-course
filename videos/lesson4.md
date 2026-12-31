# Lesson 4: video outlines

## 4.2 Attribution patching (4 min)

Begin with the cost of lesson 3: one forward pass per component, 54 passes for this model. Ask what happens with a hundred thousand components. Draw the metric as a curve over one activation, with the corrupted and the clean value marked on the axis. Real patching reads the curve at the clean value. Attribution patching draws the tangent at the corrupted value and reads the line instead. Show that one backward pass gives every tangent at once. Then run the notebook cell and compare the estimates with the real patches: head 5.5 on the diagonal (0.80 and 0.80), MLP 0 far below it (0.41 against 0.93). Return to the curve and bend it to explain MLP 0. End with the rule: estimate to choose, patch to report.

## 4.4 Keeping a circuit and ablating the rest (4 min)

Show all 54 components as tiles, sorted by the estimate. Colour the first eight and grey out the rest. Explain that greyed tiles must still output something, and show the three fillings: zeros, the average over many sentences, and the output from the corrupted sentence. Fix the scale: everything ablated is 0, the full model is 1. Add tiles one at a time and let the faithfulness curve grow. Then test the reverse, greying the eight and keeping the other 46, to define completeness. Remove members one at a time to define minimality. Point at the values above 1 and explain that some ablated components argue against the right verb. Close with the reminder that all three words describe a circuit together with an ablation.

## 4.5 One circuit, six scores (4 min)

Put a single sentence on screen: "Our circuit of eight components is faithful." Ask the viewer for a number. Reveal the scores one by one: 0.88 under mean ablation, 0.74 under resample ablation, −0.22 under zero ablation. Explain the negative score with the layer norm from lesson 1: silencing most of the network changes the scale of everything that is left. Then switch to relative clauses, 0.95, 0.80 and 0.09. Say that we expected the circuit to fail there and it did not. Finish by rewriting the opening sentence so that it can be checked by someone else, with size, ablation, metric and dataset filled in.
