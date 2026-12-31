"""Check 1: the pinned TransformerLens loads both models used on a laptop, and agrees with transformers."""
import importlib.metadata as md
import platform

import torch
from transformer_lens import HookedTransformer
from transformers import AutoModelForCausalLM

print("python", platform.python_version())
for p in ("torch", "transformer-lens", "sae-lens", "transformers", "huggingface-hub", "datasets", "pyarrow",
          "numpy", "pandas", "scikit-learn", "scipy", "matplotlib"):
    print(p, md.version(p))
for tl, hf in (("pythia-70m-deduped", "EleutherAI/pythia-70m-deduped"), ("gpt2", "gpt2")):
    model = HookedTransformer.from_pretrained(tl, device="cpu")
    ref = AutoModelForCausalLM.from_pretrained(hf, torch_dtype=torch.float32).eval()
    toks = model.to_tokens("The key to the cabinets is on the table")
    with torch.inference_mode():
        a, b = model(toks).log_softmax(-1), ref(toks).logits[..., :model.cfg.d_vocab].log_softmax(-1)
    gap = (a - b).abs().max().item()
    print(f"{tl}: layers={model.cfg.n_layers} d_model={model.cfg.d_model} heads={model.cfg.n_heads} "
          f"max |log-prob gap to transformers| = {gap:.2e} -> {'PASS' if gap < 1e-2 else 'FAIL'}")
