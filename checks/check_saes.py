"""Check 3: do the pythia-70m-deduped residual SAEs load in SAELens, and do they reconstruct?"""
import sys
from pathlib import Path

import torch
from sae_lens import SAE
from transformer_lens import HookedTransformer

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "notebooks"))
import agreement as ag

torch.set_grad_enabled(False)
model = ag.load_model()
default = HookedTransformer.from_pretrained(ag.MODEL_NAME, device="cpu")
prose = ("The history of the lighthouse begins in the early nineteenth century, when several ships were lost on the rocks "
         "near the harbour. A local committee raised money for a tower, and the first lamp was lit in the spring. "
         "Since then the building has been repaired many times, but the original staircase is still in use today.")
toks = model.to_tokens(prose)
print(f"loss on a {toks.shape[1]}-token paragraph: {model(toks, return_type='loss').item():.3f}")
saes = {l: SAE.from_pretrained("pythia-70m-deduped-res-sm", f"blocks.{l}.hook_resid_post") for l in range(6)}
for label, m in (("raw activations (used in the course)", model), ("TransformerLens default, mean-centred weights", default)):
    print(label)
    _, cache = m.run_with_cache(toks)
    for l, sae in saes.items():
        name = f"blocks.{l}.hook_resid_post"
        x = cache[name][0, 1:]            # the SAEs are not meant for the beginning-of-sequence token
        f = sae.encode(x)
        r = sae.decode(f)
        ev = 1 - (x - r).pow(2).sum() / (x - x.mean(0)).pow(2).sum()

        def splice(v, hook):
            v[0, 1:] = r
            return v

        spliced = m.run_with_hooks(toks, return_type="loss", fwd_hooks=[(name, splice)]).item()
        print(f"  {name}: d_sae={sae.cfg.d_sae} L0={(f > 0).float().sum(-1).mean():.0f} "
              f"explained variance={ev:.3f} loss with SAE={spliced:.3f}")
