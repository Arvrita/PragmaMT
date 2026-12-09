import re, unicodedata
from collections import Counter, defaultdict
from pathlib import Path

# Casual romanization of Telugu script, the way people type Tenglish. Rules give the best single guess
# (66% of words match a human's spelling on Dakshina dev; the lexicon's top spelling matches less, because
# people spell the same word differently). For training data, sampling mixes rule variants (th/t, ee/i, w/v)
# with spellings attested in the human lexicons (Dakshina, Aksharantar), so one word appears several ways.
VERSION = "romanize-te-0.1"
LEXICON_SHARE = 0.5  # when sampling, how often a word covered by the lexicon takes an attested spelling

VOWELS = {"అ": ["a"], "ఆ": ["aa", "a"], "ఇ": ["i"], "ఈ": ["ee", "i"], "ఉ": ["u"], "ఊ": ["oo", "u"], "ఋ": ["ru", "ri"],
          "ఎ": ["e"], "ఏ": ["e", "ee"], "ఐ": ["ai"], "ఒ": ["o"], "ఓ": ["o", "oo"], "ఔ": ["au", "ow"]}
SIGNS = {"ా": ["aa", "a"], "ి": ["i"], "ీ": ["ee", "i"], "ు": ["u"], "ూ": ["oo", "u"], "ృ": ["ru", "ri"],
         "ె": ["e"], "ే": ["e", "ee"], "ై": ["ai"], "ొ": ["o"], "ో": ["o", "oo"], "ౌ": ["au", "ow"]}
CONSONANTS = {"క": ["k"], "ఖ": ["kh", "k"], "గ": ["g"], "ఘ": ["gh", "g"], "ఙ": ["n"], "చ": ["ch", "c"], "ఛ": ["ch", "chh"],
              "జ": ["j"], "ఝ": ["jh", "j"], "ఞ": ["n"], "ట": ["t"], "ఠ": ["t", "th"], "డ": ["d"], "ఢ": ["d", "dh"], "ణ": ["n"],
              "త": ["t", "th"], "థ": ["th"], "ద": ["d"], "ధ": ["dh", "d"], "న": ["n"], "ప": ["p"], "ఫ": ["ph", "f"], "బ": ["b"],
              "భ": ["bh", "b"], "మ": ["m"], "య": ["y"], "ర": ["r"], "ఱ": ["r"], "ల": ["l"], "ళ": ["l"], "వ": ["v", "w"],
              "శ": ["s", "sh"], "ష": ["sh", "s"], "స": ["s"], "హ": ["h"]}
CLUSTERS = {"చ్చ": ["chch", "cch", "ch"], "జ్ఞ": ["gn", "jn"], "క్ష": ["ksh", "x"]}  # common casual spellings
VIRAMA, ANUSVARA, VISARGA, CANDRABINDU = "్", "ం", "ః", "ఁ"
TELUGU = re.compile(r"[ఀ-౿]+")
FIRST_VARIANT_WEIGHT = 0.7  # rules: how often the most common spelling wins


def _pick(options, rng):
    if rng is None or len(options) == 1:
        return options[0]
    return options[0] if rng.random() < FIRST_VARIANT_WEIGHT else rng.choice(options[1:])


def rule_romanize(word, rng=None):
    out, i = [], 0
    while i < len(word):
        cluster = next((c for c in CLUSTERS if word.startswith(c, i)), None)
        ch = word[i]
        if cluster or ch in CONSONANTS:
            out.append(_pick(CLUSTERS[cluster], rng) if cluster else _pick(CONSONANTS[ch], rng))
            i += len(cluster) if cluster else 1
            nxt = word[i] if i < len(word) else ""
            if nxt == VIRAMA:
                i += 1
            elif nxt in SIGNS:
                out.append(_pick(SIGNS[nxt], rng))
                i += 1
            else:
                out.append("a")
        elif ch in VOWELS:
            out.append(_pick(VOWELS[ch], rng)); i += 1
        elif ch == ANUSVARA:
            nxt = word[i + 1] if i + 1 < len(word) else ""
            out.append("m" if not nxt or nxt in "పఫబభమ" else "n"); i += 1
        elif ch == VISARGA:
            out.append("h"); i += 1
        elif ch == CANDRABINDU:
            i += 1
        elif "౦" <= ch <= "౯":
            out.append(str(ord(ch) - 0x0C66)); i += 1
        else:
            out.append(ch); i += 1
    return "".join(out)


class Romanizer:
    def __init__(self, lexicon_files=(), min_count=1):
        self.lexicon = defaultdict(Counter)
        for path in lexicon_files:
            for line in Path(path).open(encoding="utf-8"):
                parts = line.rstrip("\n").split("\t")
                if len(parts) >= 2 and parts[0] and parts[1]:
                    count = int(parts[2]) if len(parts) > 2 and parts[2].isdigit() else 1
                    if count >= min_count:
                        self.lexicon[unicodedata.normalize("NFC", parts[0])][parts[1].lower()] += count

    def word(self, word, rng=None):
        """Without rng: the rule spelling (best single guess). With rng: a sampled realistic spelling."""
        spellings = self.lexicon.get(word)
        if rng is None or not spellings or rng.random() >= LEXICON_SHARE:
            return rule_romanize(word, rng)
        forms, counts = zip(*spellings.items())
        return rng.choices(forms, weights=counts)[0]

    def sentence(self, text, rng=None):
        text = unicodedata.normalize("NFC", text).replace("‌", "").replace("‍", "")  # zero-width (non-)joiners
        return TELUGU.sub(lambda m: self.word(m.group(0), rng), text)

    def coverage(self, text):
        words = TELUGU.findall(unicodedata.normalize("NFC", text))
        return sum(w in self.lexicon for w in words), len(words)


