"""Builds the IN22 test: 1,503 everyday Telugu sentences, respelled in English letters the way people type.

    python3 bench/build_in22_typed.py IN22_benchmark.tar.gz te.translit.sampled.train.tsv

The first file is IN22 (AI4Bharat, CC-BY-4.0): huggingface.co/datasets/ai4bharat/IN22-Conv. The second is the Telugu
spelling list from Google's Dakshina dataset (CC BY-SA 4.0): github.com/google-research-datasets/dakshina.
Please don't train on the result, or post it where it could end up in training data.
"""
import json
import random
import sys
import tarfile
from pathlib import Path

from romanize_telugu import Romanizer

archive, spellings = sys.argv[1:3]
with tarfile.open(archive) as tar:
    def read(name):
        return tar.extractfile(f"IN22_benchmark/conv/{name}").read().decode("utf-8").splitlines()
    telugu, english = read("test.tel_Telu"), read("test.eng_Latn")
assert len(telugu) == len(english) == 1503
romanizer, rng = Romanizer([spellings]), random.Random(0)
out = Path(__file__).resolve().with_name("in22-conv-typed.jsonl")
with out.open("w", encoding="utf-8") as f:
    for i, (te, en) in enumerate(zip(telugu, english), 1):
        row = {"id": f"in22_conv_te_{i:04d}", "typed": romanizer.sentence(te.strip(), rng), "script": te.strip(),
               "english": en.strip()}
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
print(f"{len(telugu)} sentences -> {out.name}")
