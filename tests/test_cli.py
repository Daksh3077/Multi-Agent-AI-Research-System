import builtins
import runpy
from pathlib import Path


def test_cli_prints_completed_report(monkeypatch, capsys, agents):
    monkeypatch.setattr(builtins, "input", lambda prompt: "RAG")
    runpy.run_path(str(Path(__file__).resolve().parents[1] / "pipeline.py"), run_name="__main__")
    output = capsys.readouterr().out
    assert "# Report" in output
    assert "Score: 7/10" in output
