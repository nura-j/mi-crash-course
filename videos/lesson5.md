# Lesson 5: video outlines

## 5.2 What a sparse autoencoder learns (4 min)

Start with one activation vector from the word *cabinets*: 512 numbers, none of which means anything alone. Show the SAE as a wide hidden layer with 32,768 units, nearly all dark and 84 lit. Rebuild the vector by adding up the decoder directions of the lit units, and show the remaining gap: 38% of the length. Explain the two training goals as two dials pulling against each other: turn sparsity up and the error grows, turn it down and hundreds of latents light up. Say clearly that neither goal mentions meaning. Close with the phrase used in the text, "candidate features", and what it would take to drop the word "candidate".

## 5.3 Reading a feature (4 min)

Screen capture of Neuronpedia, on the page for latent 15769 after layer 1. Read the automatic label aloud, then cover it and scroll through the top examples: *the documents*, *the conferences*, *the canals*. Ask the viewer to write their own label. Compare with the notebook's list from Wikipedia: *the ports*, *the pits*, *the churches*. Show the effect on the output, which favours *are* over *is* by 1.40. Then ask what every example shares apart from the plural, and leave the question open, since the Break it section answers it. The point to land: a label is a hypothesis about the examples, and the examples are a sample of one corpus.

## 5.5 Splitting, absorption and the plain probe (4 min)

Draw "plural noun" as one region and show how an SAE may cover it with several latents, one per context. That is splitting. Then draw absorption: a general latent with a hole in it, and a specific latent sitting in the hole. Use the published example from Gemma-2-2B, where the "starts with S" latent is silent on *short*. Say that we looked for this in GPT-2 small and found no general first-letter latent at all. Then set up the contest from the notebook: one latent against two probes. Show equal scores on three templates, then *Some keys*, *No keys* and *Other keys*, where the latent falls to about 0.5 and the probes stay at 0.97 or more.
