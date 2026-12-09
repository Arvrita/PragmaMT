"""Telugu typed in English letters -> Telugu script, with IndicXlit (AI4Bharat, MIT licence).

Optional. It needs its own Python 3.10 environment; the README has the steps. The first run downloads IndicXlit's model.

    path/to/converter/bin/python convert_telugu.py "nenu repu office ki raalenu"
"""
import argparse
import contextlib
import json
import re
import sys
import types

# Web links, email addresses, @handles and #tags stay as typed. IndicXlit would spell them out in Telugu letters.
KEEP = re.compile(r"(?:https?://|www\.)\S+|[\w.+-]+@[\w-]+(?:\.[\w-]+)+|[@#]\w+", re.I)
LATIN = re.compile(r"[A-Za-z]")


def pieces(text):
    """Splits the text into (keep, part) pairs."""
    parts, at = [], 0
    for match in KEEP.finditer(text):
        if match.start() > at:
            parts.append((False, text[at:match.start()]))
        parts.append((True, match.group(0)))
        at = match.end()
    if at < len(text):
        parts.append((False, text[at:]))
    return parts


def convert(engine, text):
    out = []
    for keep, part in pieces(text):
        core = part.strip()
        if keep or not LATIN.search(core):
            out.append(part)
            continue
        # IndicXlit trims the spaces around what it gets, so they are put back here.
        before, after = part[:len(part) - len(part.lstrip())], part[len(part.rstrip()):]
        out.append(before + engine.translit_sentence(core, "te", transliterate_numerals=False) + after)
    return "".join(out)


def load():
    def not_available(text):
        raise NotImplementedError("Urdu isn't supported here")
    # IndicXlit imports urduhack, which pulls in TensorFlow, only for Urdu. Telugu never uses it.
    sys.modules.setdefault("urduhack", types.ModuleType("urduhack")).normalize = not_available
    from ai4bharat.transliteration import XlitEngine
    return XlitEngine("te", beam_width=4, rescore=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("text", nargs="?")
    parser.add_argument("--json", action="store_true", help="read a JSON list of texts, write a JSON list back")
    args = parser.parse_args()
    if not args.json and not args.text:
        parser.error("nothing to convert")
    texts = json.load(sys.stdin) if args.json else [args.text]
    with contextlib.redirect_stdout(sys.stderr):  # IndicXlit prints while it loads
        engine = load()
        converted = [convert(engine, text) for text in texts]
    print(json.dumps(converted) if args.json else converted[0])
