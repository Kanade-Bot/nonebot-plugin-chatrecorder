import json

import pytest
from nonebot.adapters.dodo import message as dodo
from nonebot.adapters.kaiheila import message as kook
from nonebot.adapters.telegram import message as telegram
from nonebot.adapters.telegram.model import User


@pytest.mark.parametrize(
    ("adapter", "message"),
    [
        (
            "DoDo",
            dodo.Message("你好<@!12><@&34><@all><#56>")
            + dodo.MessageSegment.picture("https://example.org/test.png", 64, 32)
            + dodo.MessageSegment.reference("789"),
        ),
        (
            "Kaiheila",
            kook.Message(
                [
                    kook.MessageSegment.KMarkdown("**你好**", "你好"),
                    kook.MessageSegment.image("file_key"),
                ]
            ),
        ),
        (
            "Telegram",
            telegram.Entity.bold("🌟")
            + telegram.Entity.text_mention(
                "小明", User(id=42, first_name="小明", is_bot=False)
            )
            + telegram.File.photo("file_id"),
        ),
    ],
)
def test_message_round_trip(adapter, message):
    from nonebot_plugin_chatrecorder.message import (
        deserialize_message,
        serialize_message,
    )

    stored = json.loads(json.dumps(serialize_message(adapter, message)))
    restored = deserialize_message(adapter, stored)

    assert restored == message
    assert restored.extract_plain_text() == message.extract_plain_text()
    assert str(restored) == str(message)
    assert serialize_message(adapter, restored) == stored
