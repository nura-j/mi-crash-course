"""Check 2: agreement accuracy and mean logit difference on the four templates."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "notebooks"))
import agreement as ag

model = ag.load_model()
words = {w for n in ag.NOUNS for w in n} | set(ag.PREPOSITIONS) | {w for v in ag.RC_VERBS for w in v} | {"that", "the"}
multi = [w for w in words if model.to_tokens(" " + w, prepend_bos=False).shape[1] != 1]
assert not multi, multi
print(f"{len(ag.NOUNS)} nouns, all single tokens")
print("verbs  template    attractor    n  accuracy  mean_logit_diff")
for verbs in ag.VERB_PAIRS:
    for t in ag.TEMPLATES:
        for att in (["-"] if t == "simple" else ["match", "mismatch"]):
            ps = ag.make_pairs(t, 200, attractor="mismatch" if att == "-" else att, verbs=verbs)
            toks = ag.to_tokens(model, ps)
            assert toks.shape == ag.to_tokens(model, ps, "corrupt").shape == ag.to_tokens(model, ps, "corrupt_subject").shape
            subject = model.to_str_tokens(toks[0])[ps[0].subject_pos].strip()
            assert subject == dict((n[0], n) for n in ag.NOUNS)[ps[0].subject][ps[0].subject_number]
            r = ag.evaluate(model, ps)
            print(f"{verbs[0]:5s}  {t:10s}  {att:9s}  {len(ps)}  {r['accuracy']:.3f}     {r['logit_diff']:.2f}", end="")
            if att == "mismatch":
                sg, pl = r["per_item"][0::2], r["per_item"][1::2]
                print(f"   (singular subject {(sg > 0).float().mean():.2f}, plural subject {(pl > 0).float().mean():.2f})", end="")
            print()
