"""python3 -m unittest discover tests"""
import json
import sys
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import convert_telugu  # noqa: E402
import pragmamt  # noqa: E402


class FakeModel(BaseHTTPRequestHandler):
    def do_POST(self):
        type(self).seen = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        reply = json.dumps({"choices": [{"message": {"content": " Hello. \n"}, "finish_reason": "stop"}]}).encode()
        self.send_response(200)
        self.send_header("Content-Length", str(len(reply)))
        self.end_headers()
        self.wfile.write(reply)

    def log_message(self, *args):
        pass


class FakeConverter:
    def translit_sentence(self, text, language, transliterate_numerals):
        return text.upper()


class Tests(unittest.TestCase):
    def test_translate(self):
        server = HTTPServer(("127.0.0.1", 0), FakeModel)
        threading.Thread(target=server.handle_request).start()
        self.assertEqual(pragmamt.translate("hi", "tenglish", f"http://127.0.0.1:{server.server_port}"), ("Hello.", False))
        server.server_close()
        self.assertEqual(FakeModel.seen["temperature"], 0)
        self.assertEqual(FakeModel.seen["chat_template_kwargs"], {"enable_thinking": False})
        self.assertEqual(FakeModel.seen["messages"], [
            {"role": "system", "content": "Translate Tenglish (Romanized Telugu mixed with English) into English. Preserve "
                                          "meaning, tone, names, numbers, and emoji. Return only the translation."},
            {"role": "user", "content": "hi"}])

    def test_converter_keeps_links_tags_and_spaces(self):
        text = "idi chudu https://example.com/a @ravi #fun 7 pm"
        self.assertEqual(convert_telugu.convert(FakeConverter(), text), "IDI CHUDU https://example.com/a @ravi #fun 7 PM")
        self.assertEqual(convert_telugu.convert(FakeConverter(), "123 🙂"), "123 🙂")


if __name__ == "__main__":
    unittest.main()
