"""Check 5: is first-letter feature absorption visible with the gpt2-small-res-jb SAEs?

Absorption needs a latent that fires on most words with a given first letter (a general "starts with S"
latent) and stays silent on some of them. So the first question is whether such a latent exists. Words are
read inside a spelling prompt, as in Chanin et al. (2024), at the token of the word itself.
"""
import random
import sys

import torch
from sae_lens import SAE
from transformer_lens import HookedTransformer

torch.set_grad_enabled(False)
layers = [int(x) for x in sys.argv[1:]] or [7, 8, 9, 10, 11]
model = HookedTransformer.from_pretrained("gpt2", device="cpu")
strs = model.to_str_tokens(torch.arange(model.cfg.d_vocab))
ids = [i for i, s in enumerate(strs) if i < 30000 and len(s) >= 5 and s[0] == " " and s[1:].isalpha() and s[1:].isascii()
       and s[1:].islower()]
random.Random(0).shuffle(ids)
ids = ids[:3000]
first = [strs[i][1] for i in ids]
letters = [c for c in "abcdefghijklmnopqrstuvwxyz" if first.count(c) >= 40]
prompt = model.to_tokens(" tartan has the first letter: t\n mirth has the first letter: m\n")[0]
toks = torch.stack([torch.cat([prompt, torch.tensor([i])]) for i in ids])
names = [f"blocks.{l}.hook_resid_pre" for l in layers]
acts = {n: [] for n in names}
for batch in toks.split(500):
    _, cache = model.run_with_cache(batch, names_filter=lambda n: n in names)
    for n in names:
        acts[n].append(cache[n][:, -1].clone())
print(f"{len(ids)} words, {len(letters)} letters with at least 40 words. Best latent per letter by F1:")
for n in names:
    sae = SAE.from_pretrained("gpt2-small-res-jb", n)
    fires = torch.cat([(sae.encode(x) > 0).float() for x in acts[n]])
    rows = []
    for c in letters:
        y = torch.tensor([f == c for f in first]).float()
        tp = y @ fires
        prec, rec = tp / fires.sum(0).clamp(min=1), tp / y.sum()
        f1 = 2 * prec * rec / (prec + rec + 1e-9)
        i = int(f1.argmax())
        rows.append((c, i, prec[i].item(), rec[i].item()))
    general = [r for r in rows if r[2] >= 0.5 and r[3] >= 0.5]
    print(f"{n}: letters whose best latent has precision and recall >= 0.5: {len(general)} of {len(letters)}")
    for c, i, p, r in sorted(rows, key=lambda r: -min(r[2], r[3]))[:4]:
        print(f"    {c}: latent {i}, precision {p:.2f}, recall {r:.2f}")
