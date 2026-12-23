from pathlib import Path

from streamlit.testing.v1 import AppTest

from rag5g import cli
from rag5g.config import DEFAULT_LLM
from rag5g.llm import TransformersLocal, get_llm


def test_ask_uses_local_qwen_unless_overridden(monkeypatch):
    selected = []
    monkeypatch.setattr(cli, "cmd_ask", lambda args: selected.append(args.llm))
    cli.main(["ask", "What is T3510?"])
    cli.main(["ask", "What is T3510?", "--llm", "codex"])
    assert selected == ["transformers:Qwen/Qwen2.5-1.5B-Instruct", "codex"]
    assert isinstance(get_llm(selected[0]), TransformersLocal)


def test_app_starts_with_local_qwen_and_allows_explicit_codex():
    app_path = Path(__file__).resolve().parents[1] / "app" / "app.py"
    app = AppTest.from_file(str(app_path), default_timeout=60).run()
    assert not app.exception
    model = next(box for box in app.selectbox if box.label == "Answer model")
    assert model.value == DEFAULT_LLM
    model.select("codex").run()
    assert not app.exception
    assert next(box for box in app.selectbox if box.label == "Answer model").value == "codex"
