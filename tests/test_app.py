from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parents[1] / "app.py")


def test_initial_ui_loads_without_credentials():
    app = AppTest.from_file(APP).run()
    assert not app.exception
    assert app.title[0].value == "From a question to a sourced report"
    assert any("Waiting" in m.value for m in app.markdown)


def test_blank_topic_warns_without_calling_provider(agents):
    app = AppTest.from_file(APP).run()
    app.button[0].click().run()
    assert app.warning[0].value == "Enter a research topic"
    agents.build_search_agent.assert_not_called()


def test_complete_run_and_rerun_keeps_report(agents):
    app = AppTest.from_file(APP).run()
    app.text_input[0].set_value("RAG")
    app.button[0].click().run()
    assert not app.exception
    assert len(app.session_state.results) == 4
    assert app.session_state.results["report"].startswith("# Report")
    app.run()
    agents.writer_chain.invoke.assert_called_once()
    assert any("not verified factual accuracy" in c.value for c in app.caption)


def test_failure_keeps_report_and_retry_succeeds(agents):
    agents.critic_chain.invoke.side_effect = RuntimeError("secret-provider-detail")
    app = AppTest.from_file(APP).run()
    app.text_input[0].set_value("RAG")
    app.button[0].click().run()
    assert not app.exception
    assert "report" in app.session_state.results
    assert app.session_state.failed_stage == "feedback"
    assert "secret-provider-detail" not in app.error[0].value
    agents.critic_chain.invoke.side_effect = None
    app.button[0].click().run()
    assert len(app.session_state.results) == 4
    assert not app.error


def test_untrusted_search_output_uses_plain_text(agents):
    payload = '<img src=x onerror="alert(1)">'
    agents.build_search_agent.return_value.invoke.return_value["messages"][-1].content = payload
    app = AppTest.from_file(APP).run()
    app.text_input[0].set_value("RAG")
    app.button[0].click().run()
    assert payload in [t.value for t in app.text]
    assert all(payload not in m.value for m in app.markdown)
