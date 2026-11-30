"""실제 API 호출·모델 다운로드·DB 변경 없이 화면 흐름을 확인합니다."""
import unittest

from streamlit.testing.v1 import AppTest


APP = '''
import os
from types import SimpleNamespace
from unittest.mock import patch, MagicMock
import chromaDB_RAG_streamlit as app

docs = [{"id": "rule:1", "content": "휴학 신청 규정", "metadata": {"source_file": "학칙.jsonl"}, "distance": 0.1}]
client = MagicMock()
client.__enter__.return_value = client
client.chat.completions.create.return_value = SimpleNamespace(
    choices=[SimpleNamespace(message=SimpleNamespace(content="휴학은 신청 후 승인이 필요합니다."))],
    usage=SimpleNamespace(prompt_tokens=10, completion_tokens=5, total_tokens=15),
)
with patch.dict(os.environ, {"OPENAI_API_KEY": API_KEY}), \
     patch.object(app, "load_resources", return_value=(None, None, None, None), side_effect=FAILURE), \
     patch.object(app, "retrieve", return_value=DOCS), \
     patch("openai.OpenAI", return_value=client):
    app.main()
'''


def make_app(key="test-key", failure="None", docs="docs"):
    setup = f"API_KEY = {key!r}\nFAILURE = {failure}\n"
    return AppTest.from_string(setup + APP.replace("return_value=DOCS", f"return_value={docs}"))


class ChatTests(unittest.TestCase):
    def test_chat_history_sources_and_clear(self):
        app = make_app().run(timeout=30)
        self.assertEqual(len(app.exception), 0)
        self.assertEqual(len(app.chat_input), 1)
        app.chat_input[0].set_value("휴학 절차는?").run(timeout=30)
        self.assertEqual(len(app.exception), 0)
        self.assertEqual(len(app.chat_message), 2)
        self.assertEqual(len(app.expander), 1)
        self.assertIn("휴학 신청 규정", app.text[0].value)
        self.assertEqual(len(app.session_state["messages"]), 2)
        app.run(timeout=30)
        self.assertEqual(len(app.chat_message), 2)
        app.button[0].click().run(timeout=30)
        self.assertEqual(app.session_state["messages"], [])
        self.assertEqual(len(app.chat_message), 0)

    def test_missing_key(self):
        app = make_app(key="").run(timeout=30)
        app.chat_input[0].set_value("휴학 절차는?").run(timeout=30)
        self.assertEqual(len(app.warning), 1)
        self.assertEqual(app.session_state["messages"], [])
        self.assertEqual(len(app.exception), 0)

    def test_failure_is_redacted_without_saving_history(self):
        app = make_app(failure="RuntimeError('private-service-detail')").run(timeout=30)
        app.chat_input[0].set_value("휴학 절차는?").run(timeout=30)
        self.assertEqual(len(app.error), 1)
        self.assertNotIn("private-service-detail", app.error[0].value)
        self.assertEqual(app.session_state["messages"], [])
        self.assertEqual(len(app.exception), 0)

    def test_empty_search(self):
        app = make_app(docs="[]").run(timeout=30)
        app.chat_input[0].set_value("휴학 절차는?").run(timeout=30)
        self.assertEqual(len(app.warning), 1)
        self.assertEqual(app.session_state["messages"], [])
        self.assertEqual(len(app.exception), 0)


if __name__ == "__main__":
    unittest.main()
