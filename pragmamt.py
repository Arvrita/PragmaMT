"""Translate into English with PragmaMT, on your own computer.

Start the model in one terminal window (README.md says where to get it):

    llama-server -m PragmaMT-4B-v0.1-Q4_K_M.gguf --jinja --ctx-size 2048

Then translate in another:

    python3 pragmamt.py "nenu repu office ki raalenu" --from tenglish
"""
import argparse
import json
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

URL = "http://127.0.0.1:8080"
LANGUAGES = {
    "telugu": "Telugu",
    "tenglish": "Tenglish (Romanized Telugu mixed with English)",
    "hindi": "Hindi",
    "hinglish": "Hinglish (Romanized Hindi mixed with English)",
    "arabic": "Arabic",
    "chinese": "Mandarin Chinese",
    "french": "French",
    "japanese": "Japanese",
    "korean": "Korean",
    "portuguese": "Portuguese",
    "russian": "Russian",
    "spanish": "Spanish",
}


def messages(text, language):
    """The wording the model was trained on. Changing it makes translations worse."""
    return [
        {"role": "system", "content": f"Translate {LANGUAGES[language]} into English. Preserve meaning, tone, names, "
                                      "numbers, and emoji. Return only the translation."},
        {"role": "user", "content": text},
    ]


def translate(text, language, url=URL):
    """Returns (translation, cut_off). cut_off is True if the text was too long to finish."""
    body = {"messages": messages(text, language), "temperature": 0, "max_tokens": 256,
            "chat_template_kwargs": {"enable_thinking": False}}
    request = urllib.request.Request(url + "/v1/chat/completions", data=json.dumps(body).encode(),
                                     headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=300) as response:
        choice = json.load(response)["choices"][0]
    return choice["message"]["content"].strip(), choice["finish_reason"] == "length"


def to_telugu_script(texts, python):
    """Telugu typed in English letters -> Telugu script. `python` is the converter's own Python (see the README)."""
    script = Path(__file__).resolve().with_name("convert_telugu.py")
    done = subprocess.run([python, str(script), "--json"], input=json.dumps(texts), capture_output=True, text=True)
    if done.returncode:
        raise SystemExit("The converter failed:\n" + done.stderr[-2000:])
    return json.loads(done.stdout)


def main():
    parser = argparse.ArgumentParser(description="Translate into English with PragmaMT.")
    parser.add_argument("text", nargs="?", help="what to translate; leave it out to read from standard input")
    parser.add_argument("--from", dest="language", required=True, choices=LANGUAGES)
    parser.add_argument("--converter", metavar="PYTHON", help="for tenglish: convert to Telugu script first")
    parser.add_argument("--url", default=URL, help=f"where llama-server is running (default {URL})")
    args = parser.parse_args()
    text, language = (args.text or sys.stdin.read()).strip(), args.language
    if not text:
        parser.error("nothing to translate")
    if args.converter:
        if language != "tenglish":
            parser.error("--converter only works with --from tenglish")
        text, language = to_telugu_script([text], args.converter)[0], "telugu"
    try:
        translation, cut_off = translate(text, language, args.url)
    except urllib.error.HTTPError as error:
        raise SystemExit(f"The model refused the text ({error.code}). It may be too long: try a shorter piece.")
    except urllib.error.URLError:
        raise SystemExit(f"No model is running at {args.url}. Start llama-server first (see the top of this file).")
    print(translation)
    if cut_off:
        print("The text was too long, so the translation is cut off. Try it in smaller pieces.", file=sys.stderr)


if __name__ == "__main__":
    main()
