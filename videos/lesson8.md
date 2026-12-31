# Lesson 8: video outlines

## 8.2 Three curves on one time axis (4 min)

Draw an empty plot with training steps along the bottom. Add the first curve, accuracy when subject and attractor match, which reaches 1.00 by step 512. Ask whether agreement has been learned. Add the second curve, with a differing attractor: 0.06 at the same step. Let the viewer work out the rule that explains both, which is agreement with the nearest noun. Add the probe curve, already at 0.98 at step 512, and mark the gap: the model carries the subject's number and does not use it. Move on to step 1,000, where the second curve jumps to 0.87, and to relative clauses, which wait until step 36,000. Close with the restated claim: decodable first, used later, and on some constructions much later.

## 8.3 Induction heads and phase changes (4 min)

Show a row of random tokens, then the same row again. Ask how a model could predict the second copy. Draw the two steps of an induction head: find the previous occurrence of the current token, then look at what came after it. Show the attention pattern of head 3.6 at step 1,000 as a clean diagonal stripe. Then plot the loss benefit over training: zero through step 512, 9.8 at step 1,000. Overlay the induction score, which jumps in the same interval. Bring back the agreement curve, which jumps there too, and resist the conclusion. Two things that appear together need an intervention before anyone may say that one needs the other. Name the experiment that would test it.
