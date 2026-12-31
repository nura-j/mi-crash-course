# Lesson 6: video outlines

## 6.1 Attribution patching on features (4 min)

Open with the component heatmap from lesson 3 and zoom into one cell. Inside it are thousands of latents, most of them dark. Recall the tangent-line picture from lesson 4 and apply it to a single latent: its change between the clean and the corrupted sentence, times the slope along its decoder direction. Run the notebook cell and read the list aloud. Point out a latent the viewer knows, 15769 after layer 1, and place each entry on a small map of the sentence: subject on the left, last position on the right. Compare the best latent (0.20) with head 5.5 (0.80), and say what is gained and lost by going finer. End by drawing the leftover arrow that belongs to no latent, and give it its name, the error node.

## 6.5 Attribution graphs and replacement models (5 min)

Draw a transformer block and swap its MLP for a transcoder built from readable features. The output is close but not equal, so add a grey box for the difference: the error node. Then copy the attention pattern from the original model, in a different colour, to show that it is taken and not explained. Now open the Dallas graph on Neuronpedia. Start at *Austin* and walk backwards, first to *Texas*, then to *Dallas*. Pause on the direct edge from *Dallas* to *Austin*, and on the error nodes, which give the largest direct input. Finish with the authors' own test on Claude 3.5 Haiku: swap *Texas* for *California* and the answer becomes *Sacramento*. Repeat the three questions: what was computed, what was copied, what was left out.
