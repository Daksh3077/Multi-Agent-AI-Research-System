import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


@pytest.fixture
def agents(monkeypatch):
    search = Mock()
    search.invoke.return_value = {"messages": [SimpleNamespace(content="Source https://example.org/paper")]}
    reader = Mock()
    reader.invoke.return_value = {"messages": [SimpleNamespace(content="Evidence from the paper")]}
    module = SimpleNamespace(
        build_search_agent=Mock(return_value=search),
        build_reader_agent=Mock(return_value=reader),
        writer_chain=Mock(),
        critic_chain=Mock(),
    )
    module.writer_chain.invoke.return_value = "# Report\nSupported finding [source](https://example.org/paper)"
    module.critic_chain.invoke.return_value = "Score: 7/10"
    monkeypatch.setitem(sys.modules, "agents", module)
    return module
