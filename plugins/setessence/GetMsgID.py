from nonebot import get_plugin_config, on_command
from nonebot.params import CommandArg

from nonebot.adapters.onebot.v11 import Bot, GroupMessageEvent
from nonebot.adapters.onebot.v11.message import Message

from nonebot.permission import SUPERUSER
from nonebot.adapters.onebot.v11.permission import GROUP_ADMIN, GROUP_OWNER

from .config import Config

config = get_plugin_config(Config)


get_msgid = on_command("get", aliases={"getmsg"}, priority=5, block=True, permission=GROUP_ADMIN | GROUP_OWNER | SUPERUSER)
@get_msgid.handle()
async def get_msgid_msg(bot: Bot, event: GroupMessageEvent, args: Message = CommandArg()):
    """获取消息ID"""
    # 获取群号
    group_id = event.group_id
    # 检查群聊是否为配置群聊
    if group_id not in config.allowed_groups:
        pass

    try:
        # 检查是否为回复消息
        if hasattr(event, 'reply') and event.reply:
            msg_id = event.reply.message_id
        else:
            return

        result = await bot.send_msg(group_id=group_id, message=f"Msg_id: {msg_id}")

    except Exception as e:
        return