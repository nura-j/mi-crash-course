"""Ordinary English sentences, for measuring side effects and reconstruction on text unrelated to agreement."""
import random
import re


def wiki_sentences(n: int = 200, seed: int = 0) -> list[str]:
    """``n`` sentences of 8 to 30 words from the WikiText-2 validation split (a small download, CC BY-SA)."""
    from datasets import load_dataset

    data = load_dataset("Salesforce/wikitext", "wikitext-2-raw-v1", split="validation")
    text = " ".join(line.strip() for line in data["text"] if len(line) > 100)
    text = re.sub(r" @(.)@ ", r"\1", text)                                  # "1 @,@ 000" -> "1,000"
    text = re.sub(r" ([.,;:!?)\]'])", r"\1", text).replace("( ", "(").replace(" n't", "n't")
    sentences = [s for s in re.split(r"(?<=[.!?]) (?=[A-Z])", text) if 8 <= len(s.split()) <= 30 and '"' not in s]
    random.Random(seed).shuffle(sentences)
    return sentences[:n]
