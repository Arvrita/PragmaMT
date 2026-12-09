"""Scores translations with COMET-22 (the main score) and chrF++.

    pip install unbabel-comet==2.2.7 "setuptools<81"
    python3 bench/score.py bench/in22-conv-typed.jsonl bench/pragmamt-typed.jsonl

COMET reads the original Telugu-script sentence as the source, so every way of feeding the model is judged the same way.
"""
import json
import sys

from comet import download_model, load_from_checkpoint
from sacrebleu.metrics import CHRF


def read(path):
    return {row["id"]: row for row in map(json.loads, open(path, encoding="utf-8"))}


if __name__ == "__main__":
    test, outputs = read(sys.argv[1]), read(sys.argv[2])
    ids = [i for i in test if i in outputs]
    assert len(ids) == len(outputs), "these translations are for a different test file"
    chrf = CHRF(word_order=2).corpus_score([outputs[i]["output"] for i in ids], [[test[i]["english"] for i in ids]]).score
    model = load_from_checkpoint(download_model("Unbabel/wmt22-comet-da"))
    data = [{"src": test[i]["script"], "mt": outputs[i]["output"], "ref": test[i]["english"]} for i in ids]
    comet = model.predict(data, batch_size=16, gpus=0, num_workers=1).system_score
    print(f"{len(ids)} of {len(test)} sentences: COMET {100 * comet:.1f}, chrF++ {chrf:.1f}")
