"""Compatibility tests for the Windows msgpack fallback used by LangGraph."""

import backend  # noqa: F401
from langchain_core.messages import HumanMessage
from langgraph.checkpoint.serde.jsonplus import JsonPlusSerializer


def test_langgraph_serializer_round_trips_messages():
    message = HumanMessage(content="Assistant is available.")
    serializer = JsonPlusSerializer()

    encoded = serializer.dumps_typed(message)

    assert serializer.loads_typed(encoded) == message
