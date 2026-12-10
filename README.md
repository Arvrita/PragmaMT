# PragmaMT

A small translation model for the way people really text. It turns Tenglish (Telugu typed in English letters), Hinglish and ten other languages into English, and it runs on your own computer.

By Arvrita. Version 0.1, an early release.

| You type | PragmaMT says |
|---|---|
| nenu repu office ki raalenu, konchem fever ga undi | I can't come to office tomorrow, I have a little fever. |
| nuvvu cheppindi naaku artham kaaledu 😅 | I didn't understand what you said 😅 |
| kal main nahi aa paunga yaar | i can't come tomorrow man |
| Я завтра не приду. | I won't come tomorrow. |

Try it online at [arvrita.com/try](https://arvrita.com/try/). There's nothing to install, and nothing you type is saved.

## Set it up

1. Install [llama.cpp](https://github.com/ggml-org/llama.cpp), the program that runs the model. On a Mac:

   ```bash
   brew install llama.cpp
   ```

2. Download `PragmaMT-4B-v0.1-Q4_K_M.gguf` (2.8 GB) from [our Hugging Face page](https://huggingface.co/ArvritaLabs/PragmaMT-4B-v0.1-GGUF).

3. Start the model and leave it running:

   ```bash
   llama-server -m PragmaMT-4B-v0.1-Q4_K_M.gguf --jinja --ctx-size 2048
   ```

4. In a second terminal window, from this folder:

   ```bash
   python3 pragmamt.py "nenu repu office ki raalenu" --from tenglish
   ```

`--from` takes: telugu, tenglish, hindi, hinglish, arabic, chinese, french, japanese, korean, portuguese, russian, spanish. There's nothing else to install. We've tested it on a Mac with Apple silicon.

From Python:

```python
from pragmamt import translate

english, cut_off = translate("kal main nahi aa paunga yaar", "hinglish")
```

## How good is it?

Scores are COMET-22, an automatic score where higher is better.

| Telugu typed in English letters | PragmaMT | Qwen3.5-4B, the model it's built on |
|---|---|---|
| 100 hand-written chat messages | **83.6** | 74.9 |
| 1,503 everyday sentences (IN22) | **79.1** | 54.9 |

- **The second test favours us.** Its sentences were respelled in English letters by the same tool that made some of our training data.
- **Other languages:** about the same as Qwen3.5-4B, not better (82.5 and 82.4 on WMT24++, averaged over ten languages). We've tested Hinglish less.
- **Big hosted models are still well ahead.** Claude Opus 5.5 scores 92.2 on the 100 messages.

The first row uses the 4-bit file you download for PragmaMT. The other scores are for the full-size models. [bench/](bench) has the scripts to rerun the IN22 test; we'll publish the 100 messages later.

## Optional: convert Tenglish to Telugu script first

[IndicXlit](https://github.com/AI4Bharat/IndicXlit) can rewrite Tenglish in Telugu script before the model reads it. That lifts PragmaMT from 83.6 to 86.4 on the 100 messages. Plain Qwen3.5-4B gains even more (74.9 to 87.2), so with this step the two are about level.

It needs its own Python 3.10 setup. With [uv](https://docs.astral.sh/uv/):

```bash
uv venv --python 3.10 converter
uv pip install --python converter/bin/python --no-deps -r converter-requirements.txt
uv pip install --python converter/bin/python --no-deps --no-build-isolation "git+https://github.com/facebookresearch/fairseq@v0.12.2"
```

```bash
python3 pragmamt.py "nenu repu office ki raalenu" --from tenglish --converter converter/bin/python
```

The first run downloads IndicXlit's model. We've only set this up on one Mac, so the steps may need a tweak on yours.

## Know its limits

- It still gets meaning wrong sometimes: a lost "not", a wrong name, date or number. Don't rely on it for medical, legal or safety messages.
- It only translates into English.
- It's made for messages and short paragraphs. Longer text gets cut off, and the tool tells you when that happens.

## License

The code and the model are Apache-2.0 ([LICENSE](LICENSE)): free to use, change and share, for work too. The data and tools behind the model are listed in [CREDITS.md](CREDITS.md).
