"""Check 4: do pythia-70m-deduped training checkpoints load, and are they different models?"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "notebooks"))
import agreement as ag

steps = [int(s) for s in sys.argv[1:]] or [0, 512, 4000, 143000]
pairs = ag.make_pairs("pp", 200)
for step in steps:
    t = time.time()
    model = ag.load_model(step=step)
    r = ag.evaluate(model, pairs)
    print(f"step {step:>6}: |W_U|={model.W_U.norm():.1f} PP accuracy={r['accuracy']:.3f} logit diff={r['logit_diff']:.2f} ({time.time() - t:.0f}s)")
