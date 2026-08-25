import asyncio

from connectors.mock_connector import MockConnector


def test_mock_connector_contract() -> None:
    async def scenario() -> None:
        connector = MockConnector()
        conversations = await connector.discover_conversations()
        messages = [message async for message in connector.stream_messages()]
        assert await connector.healthcheck() is True
        assert connector.read_only is True
        assert not hasattr(connector, "send_message")
        assert len(conversations) == 1
        assert len(messages) == 1
        assert messages[0].conversation_external_id == conversations[0].external_id

    asyncio.run(scenario())
