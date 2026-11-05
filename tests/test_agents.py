import importlib


def test_real_agent_factories_and_prompt_chains_construct(monkeypatch):
    # Placeholder keys allow construction only; this test makes no provider calls.
    monkeypatch.setenv("MISTRAL_API_KEY", "test-placeholder")
    monkeypatch.setenv("TAVILY_API_KEY", "test-placeholder")
    agents = importlib.import_module("agents")
    assert callable(agents.build_search_agent().invoke)
    assert callable(agents.build_reader_agent().invoke)
    assert callable(agents.writer_chain.invoke)
    assert callable(agents.critic_chain.invoke)
