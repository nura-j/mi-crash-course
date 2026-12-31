# Lesson 2: video outlines

## 2.1 One probe per layer (4 min)

Show a cloud of activation vectors at the subject position, coloured by singular and plural, and a line that separates them. That line is the probe. Repeat it after every layer and build the accuracy curve one point at a time. The subject position gives a flat line at 1.00. Then move to the last position: chance at the embedding, 0.94 after layer 2, 0.99 after layer 4. Explain the climb with a picture of attention carrying the number from *key* to *cabinets*. Stress the choices made before training: independent number for the two nouns, and unseen nouns in the test set. Close with the exact wording of the claim: the number is linearly decodable at this layer and position, and nothing more.

## 2.2 The control task (4 min)

Hand out random labels to words on screen: *key* 1, *keys* 0, *door* 0. Ask the viewer whether a probe should be able to learn them. Run the cell and show 0.98. Put the real accuracy, 1.00, next to it: selectivity is 0.02. Explain with geometry that 220 word forms in 512 dimensions can be split almost any way you like. Then show the two remedies. First, unseen nouns, where random labels cannot transfer. Second, a weaker probe: difference of means scores about 0.6 on the random labels and 1.00 on number. End with the habit to take away: never report a probe accuracy without saying what the same probe does on a control.

## 2.4 Erasing a direction (5 min)

Return to the cloud of points and draw the difference-of-means arrow. Collapse the cloud along that arrow so that both colours overlap, and show that a new probe is now at chance. Then run the model with the collapsed activations. At the subject position the logit difference falls from 2.59 to about 0; a random direction changes nothing. Move the erasure to the last position after layer 2: the probe reads 0.94 there, yet the behaviour does not move. Write "decodable" and "used" as two separate columns and place each result in the right one. Finish with the surprise: erase the attractor's number and agreement gets better, from 2.6 to about 3.1. Ask what that says about a model that should ignore the attractor.
