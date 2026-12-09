"""Translates a test file with the model llama-server is running.

    python3 bench/run.py bench/in22-conv-typed.jsonl bench/pragmamt-typed.jsonl
    python3 bench/run.py bench/in22-conv-typed.jsonl bench/pragmamt-converted.jsonl --converter path/to/converter/bin/python
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pragmamt import URL, to_telugu_script, translate  # noqa: E402

parser = argparse.ArgumentParser()
parser.add_argument("test", type=Path)
parser.add_argument("out", type=Path)
parser.add_argument("--converter", metavar="PYTHON", help="convert to Telugu script first")
parser.add_argument("--limit", type=int, help="only the first N rows")
parser.add_argument("--url", default=URL)
args = parser.parse_args()

rows = [json.loads(line) for line in args.test.open(encoding="utf-8")][:args.limit]
texts, language = [row["typed"] for row in rows], "tenglish"
if args.converter:
    texts, language = to_telugu_script(texts, args.converter), "telugu"
with args.out.open("w", encoding="utf-8") as f:
    for i, (row, text) in enumerate(zip(rows, texts), 1):
        output, cut_off = translate(text, language, args.url)
        f.write(json.dumps({"id": row["id"], "input": text, "output": output, "cut_off": cut_off}, ensure_ascii=False) + "\n")
        if i % 100 == 0 or i == len(rows):
            print(f"{i} of {len(rows)}", flush=True)
