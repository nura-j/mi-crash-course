"""Shared dataset and metric for MI Crash Course.

The running case study is subject-verb agreement in Pythia-70M:

    The key to the cabinets ->  " is"  (good)   rather than  " are" (bad)

Every notebook imports this module, so its behaviour must stay stable. It gives you

* ``load_model``   the model, optionally at a training checkpoint
* ``make_pairs``   minimal pairs built from four templates in the style of Marvin & Linzen (2018)
* ``logit_diff``   the metric: logit of the correct verb minus logit of the wrong verb
* ``evaluate``     accuracy and mean logit difference on a list of pairs

Every noun, preposition and verb form used here is a single token for the Pythia tokeniser, so all
sentences of one template have the same length and the subject is always at the same position.
"""
from __future__ import annotations

import random
from dataclasses import dataclass
from typing import Optional, Sequence

import torch

MODEL_NAME = "pythia-70m-deduped"

# (singular, plural); each form is one token when preceded by a space.
PEOPLE = [(w, w + "s") for w in (
    "farmer parent guard teacher author senator pilot doctor student lawyer officer customer driver "
    "manager worker artist actor friend neighbor boy girl king soldier writer player singer nurse judge "
    "engineer scientist professor assistant reader visitor minister banker consultant chef surgeon critic"
).split()]
THINGS = [(w, w + "s") for w in (
    "key cabinet door letter picture book table chair window car truck boat ship tree flower road house "
    "building school hospital bridge river mountain garden computer phone machine tool report paper article "
    "poem song movie film painting photo idea plan problem question answer law rule test result card ticket "
    "bottle cup plate lamp clock coin ring shirt shoe bag wall roof floor room bed image map star planet toy "
    "ball bell"
).split()] + [("box", "boxes"), ("story", "stories"), ("knife", "knives")]
NOUNS = PEOPLE + THINGS

PREPOSITIONS = ["to", "near", "behind", "with", "from"]
RC_VERBS = [("likes", "like"), ("loves", "love"), ("knows", "know")]  # (singular, plural)
IS_ARE = (" is", " are")  # (singular, plural); the verb pair used throughout the course
VERB_PAIRS = [IS_ARE, (" was", " were"), (" has", " have")]

# {s} is the noun the verb must agree with (the subject); {a} is the attractor.
TEMPLATES = {
    "simple": "The {s}",
    "pp": "The {s} {p} the {a}",
    "across_rc": "The {s} that the {a} {r}",
    "within_rc": "The {a} that the {s}",
}
# Token positions, counting the beginning-of-sequence token as position 0.
SUBJECT_POS = {"simple": 2, "pp": 2, "across_rc": 2, "within_rc": 5}
ATTRACTOR_POS = {"simple": None, "pp": 5, "across_rc": 5, "within_rc": 2}

SG, PL = 0, 1


@dataclass(frozen=True)
class Pair:
    """One minimal pair. ``good`` and ``bad`` are the correct and wrong verb for ``clean``."""

    template: str
    clean: str              # "The key to the cabinets"
    corrupt: str            # every noun changes number: "The keys to the cabinet"
    corrupt_subject: str    # only the subject changes:  "The keys to the cabinets"
    good: str               # " is"
    bad: str                # " are"
    subject: str            # singular form of the subject noun: "key"
    attractor: Optional[str]
    subject_number: int     # 0 singular, 1 plural
    attractor_number: Optional[int]
    subject_pos: int
    attractor_pos: Optional[int]


def _fill(template, s, a, s_num, a_num, p, r):
    a_word = a[a_num] if a is not None else ""
    r_word = r[a_num] if a is not None else ""   # the clause verb agrees with the clause subject
    return TEMPLATES[template].format(s=s[s_num], a=a_word, p=p, r=r_word)


def noun_split(split: str):
    """Fixed split of the nouns: every third noun is held out as "test"; "all" gives both parts."""
    if split == "all":
        return NOUNS
    if split == "train":
        return [n for i, n in enumerate(NOUNS) if i % 3 != 2]
    if split == "test":
        return [n for i, n in enumerate(NOUNS) if i % 3 == 2]
    raise ValueError(f"unknown split {split!r}")


def _make(template, s, a, s_num, a_num, p, r, verbs):
    if template == "simple":
        a, a_num = None, None
    flipped_a = None if a_num is None else 1 - a_num
    return Pair(
        template=template,
        clean=_fill(template, s, a, s_num, a_num, p, r),
        corrupt=_fill(template, s, a, 1 - s_num, flipped_a, p, r),
        corrupt_subject=_fill(template, s, a, 1 - s_num, a_num, p, r),
        good=verbs[s_num], bad=verbs[1 - s_num],
        subject=s[0], attractor=None if a is None else a[0],
        subject_number=s_num, attractor_number=a_num,
        subject_pos=SUBJECT_POS[template], attractor_pos=ATTRACTOR_POS[template],
    )


def make_pairs(template: str = "pp", n: int = 64, attractor: str = "mismatch",
               nouns: str = "all", verbs=IS_ARE, seed: int = 0) -> list[Pair]:
    """Build ``n`` minimal pairs, half with a singular and half with a plural subject.

    attractor: "mismatch" (attractor and subject differ in number, the hard case), "match", or
               "both" (all four number combinations, in equal shares). Ignored for "simple".
    nouns:     "all", "train" or "test"; the train and test nouns never overlap.
    """
    if attractor not in ("mismatch", "match", "both"):
        raise ValueError(f"unknown attractor setting {attractor!r}")
    rng = random.Random(seed)
    pool = noun_split(nouns)
    people = [x for x in pool if x in PEOPLE]
    # The clause subject has to be able to like, love or know something.
    s_pool = people if template == "within_rc" else pool
    a_pool = people if template == "across_rc" else pool
    pairs, seen = [], set()
    for _ in range(1000 * n):
        if len(pairs) == n:
            break
        i = len(pairs)
        s_num = i % 2
        if attractor == "both":
            a_num = (i // 2) % 2
        else:
            a_num = 1 - s_num if attractor == "mismatch" else s_num
        s, a = rng.choice(s_pool), rng.choice(a_pool)
        if s == a:
            continue
        pair = _make(template, s, a, s_num, a_num, rng.choice(PREPOSITIONS), rng.choice(RC_VERBS), verbs)
        if pair.clean not in seen:
            seen.add(pair.clean)
            pairs.append(pair)
    if len(pairs) < n:
        raise ValueError(f"only {len(pairs)} distinct sentences available for {template!r}")
    return pairs


#: The sentence pair used for worked examples throughout the course.
ANCHOR = _make("pp", ("key", "keys"), ("cabinet", "cabinets"), SG, PL, "to", RC_VERBS[0], IS_ARE)


def load_model(name: str = MODEL_NAME, step: Optional[int] = None, device: str = "cpu"):
    """Load a HookedTransformer. ``step`` picks a training checkpoint of a Pythia model.

    TransformerLens can subtract the mean from every weight that writes to the residual stream. This
    never changes the predictions, but it shifts the activations. The public sparse autoencoders for
    Pythia-70M were trained without the shift and those for GPT-2 small with it (lesson 5), so the
    setting is fixed here and every lesson works on the same activations.
    """
    from transformer_lens import HookedTransformer

    extra = {} if step is None else {"checkpoint_value": step}
    return HookedTransformer.from_pretrained(
        name, device=device, center_writing_weights=name.startswith("gpt2"), **extra)


def to_tokens(model, pairs: Sequence[Pair], field: str = "clean") -> torch.Tensor:
    """Tokenise one field of every pair: [n_pairs, n_positions], beginning-of-sequence included."""
    return model.to_tokens([getattr(p, field) for p in pairs])


def answer_ids(model, pairs: Sequence[Pair]) -> tuple[torch.Tensor, torch.Tensor]:
    """Token ids of the correct and the wrong verb for every pair."""
    ids = {v: model.to_single_token(v) for p in pairs for v in (p.good, p.bad)}
    device = model.cfg.device
    return (torch.tensor([ids[p.good] for p in pairs], device=device),
            torch.tensor([ids[p.bad] for p in pairs], device=device))


def logit_diff(logits: torch.Tensor, good: torch.Tensor, bad: torch.Tensor) -> torch.Tensor:
    """Correct minus wrong verb at the last position, one value per sentence: [n_pairs]."""
    last = logits[:, -1]
    rows = torch.arange(len(last), device=last.device)
    return last[rows, good] - last[rows, bad]


def evaluate(model, pairs: Sequence[Pair], field: str = "clean") -> dict:
    """Accuracy (share of positive logit differences) and mean logit difference."""
    with torch.inference_mode():
        ld = logit_diff(model(to_tokens(model, pairs, field)), *answer_ids(model, pairs))
    return {"accuracy": (ld > 0).float().mean().item(), "logit_diff": ld.mean().item(), "per_item": ld.cpu()}
