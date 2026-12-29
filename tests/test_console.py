from datetime import datetime, timezone
from unittest.mock import patch

import pytest
from nonebot import get_adapter
from nonebot.adapters.console import Adapter, Bot, Message, MessageEvent, MessageSegment
from nonebug.app import App
from nonechat.model import DIRECT, Channel, Robot, User

from .utils import check_record


async def test_record_recv_msg(app: App):
    from nonebot_plugin_uninfo import Scene, SceneType, Session
    from nonebot_plugin_uninfo import User as UninfoUser

    from nonebot_plugin_chatrecorder.adapters.console import record_recv_msg
    from nonebot_plugin_chatrecorder.message import serialize_message

    event = MessageEvent(
        time=datetime.fromtimestamp(1000000, timezone.utc),
        self_id="Bot",
        user=User(id="User"),
        channel=DIRECT,
        message_id="received-1",
        message=Message("test_record_recv_msg"),
    )
    session = Session(
        self_id="Bot",
        adapter="Console",
        scope="Console",
        scene=Scene(id="private:User", type=SceneType.PRIVATE),
        user=UninfoUser(id="User"),
    )

    await record_recv_msg(event, session)
    await check_record(
        session,
        event.time,
        "message",
        event.message_id,
        serialize_message("Console", event.message),
        event.get_plaintext(),
    )


@pytest.mark.parametrize("channel_id", ["private:User", "Channel", DIRECT.id])
async def test_record_send_msg(app: App, channel_id: str):
    from nonebot_plugin_uninfo import Scene, SceneType, Session
    from nonebot_plugin_uninfo import User as UninfoUser

    from nonebot_plugin_chatrecorder import get_message_records
    from nonebot_plugin_chatrecorder.adapters.console import record_send_msg
    from nonebot_plugin_chatrecorder.message import serialize_message

    channel = Channel(id=channel_id, name="User")
    message = Message("test_record_send_msg") + MessageSegment.emoji("smile")
    bot = Bot(get_adapter(Adapter), Robot(id="Bot"))
    data = {"content": message.to_console_message()}
    with patch.object(bot, "get_current_channel", return_value=DIRECT) as current:
        if channel_id != DIRECT.id:
            data = {**data, "channel": channel}
        await record_send_msg(bot, None, "send_msg", data, "sent-1")
        if channel_id == DIRECT.id:
            current.assert_awaited_once()
        else:
            current.assert_not_awaited()

    scene_type = SceneType.GROUP if channel_id == "Channel" else SceneType.PRIVATE
    session = Session(
        self_id="Bot",
        adapter="Console",
        scope="Console",
        scene=Scene(id=channel_id, type=scene_type),
        user=UninfoUser(id="Bot"),
    )
    await check_record(
        session,
        None,
        "message_sent",
        "sent-1",
        serialize_message(bot, message),
        message.extract_plain_text(),
    )
    assert len(await get_message_records(session=session)) == 1
