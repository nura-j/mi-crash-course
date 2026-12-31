# Lesson 7: video outlines

## 7.1 Adding a direction (4 min)

Recall the two clouds from lesson 2, singular and plural subjects, and the arrow between their means. In lesson 2 we collapsed the clouds along this arrow. Now we keep the arrow and add it. Animate one singular point moving into the plural cloud at strength 1, half-way at 0.5, and far beyond it at 3. Run the notebook cell on *The key to the cabinets*: the logit difference goes from +2.52 to −1.98 and the top word changes from *is* to *are*, with the input unchanged. Then show why place matters, using the table by layer: steering the subject works until layer 4 and does nothing after layer 5, because nothing is left to read it. End on the question of what else the arrow changed.

## 7.3 Three measurements (4 min)

Set up three empty gauges: target effect, side effects, generalisation. Fill the first with the flip rate of 1.00 at strength 1. Explain KL divergence in one sentence, as the distance between the normal and the steered prediction, and fill the second gauge from 200 Wikipedia sentences: 0.37 per token. Slide the strength up to 3 and watch only the side effects move. Add the random vector to the plot and pause at strength 3, where it flips 47% of the sentences by brute force. Then turn to generalisation. At strength 1 every construction reads 1.00. Lower the strength to 0.5 and the differences appear: 0.78, 0.67, 0.97 and 0.60. Finish with the design lesson: test where the result can fail.
