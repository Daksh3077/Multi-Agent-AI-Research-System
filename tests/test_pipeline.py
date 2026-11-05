from types import SimpleNamespace

import pytest

from pipeline import message_text, research_steps, run_research_pipeline


@pytest.mark.parametrize("topic", ["", "  \n", None, 42])
def test_invalid_topics_never_call_provider(topic, agents):
    with pytest.raises(ValueError):
        run_research_pipeline(topic)
    agents.build_search_agent.assert_not_called()


def test_four_stage_contract_and_evidence_flow(agents):
    result = run_research_pipeline("  RAG  ")
    assert list(result) == ["search_results", "scraped_content", "report", "feedback"]
    args = agents.writer_chain.invoke.call_args.args[0]
    assert args["topic"] == "RAG"
    assert result["search_results"] in args["research"]
    assert result["scraped_content"] in args["research"]
    agents.critic_chain.invoke.assert_called_once_with({"report": result["report"]})


def test_reader_receives_urls_beyond_old_800_character_cutoff(agents):
    text = "Evidence " * 200 + "https://example.org/final-source"
    agents.build_search_agent.return_value.invoke.return_value["messages"][-1].content = text
    run_research_pipeline("RAG")
    prompt = agents.build_reader_agent.return_value.invoke.call_args.args[0]["messages"][0][1]
    assert text in prompt


@pytest.mark.parametrize("content,expected", [
    ("text", "text"),
    (["one", {"type": "text", "text": "two"}], "one\ntwo"),
    ([{"type": "image", "url": "image"}, {"text": "evidence"}], "\nevidence"),
])
def test_message_content_formats(content, expected):
    assert message_text({"messages": [SimpleNamespace(content=content)]}) == expected


@pytest.mark.parametrize("content", ["", "  ", [], [{"type": "image"}], None])
def test_empty_agent_output_rejected(content):
    with pytest.raises(ValueError):
        message_text({"messages": [SimpleNamespace(content=content)]})


@pytest.mark.parametrize("stage,completed", [("search", 0), ("reader", 1), ("writer", 2), ("critic", 3)])
def test_failure_preserves_completed_stages(stage, completed, agents):
    component = {
        "search": agents.build_search_agent.return_value,
        "reader": agents.build_reader_agent.return_value,
        "writer": agents.writer_chain,
        "critic": agents.critic_chain,
    }[stage]
    component.invoke.side_effect = RuntimeError("provider unavailable")
    saved = {}
    with pytest.raises(RuntimeError):
        for key, output in research_steps("RAG"):
            saved[key] = output
    assert len(saved) == completed


@pytest.mark.parametrize("stage", ["writer_chain", "critic_chain"])
def test_empty_chain_output_rejected(stage, agents):
    getattr(agents, stage).invoke.return_value = " "
    with pytest.raises(ValueError):
        run_research_pipeline("RAG")
