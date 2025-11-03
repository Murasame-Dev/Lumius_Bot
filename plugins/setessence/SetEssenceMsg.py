from nonebot import get_plugin_config, on_command
from nonebot.params import CommandArg

from nonebot.adapters.onebot.v11 import Bot, GroupMessageEvent
from nonebot.adapters.onebot.v11.message import Message

from nonebot.permission import SUPERUSER
from nonebot.adapters.onebot.v11.permission import GROUP_ADMIN, GROUP_OWNER

from .config import Config

config = get_plugin_config(Config)


set_essence = on_command("设精", aliases={"设精华","设置精华"}, priority=5, block=True, permission=GROUP_ADMIN | GROUP_OWNER | SUPERUSER)
@set_essence.handle()
async def set_essence_msg(bot: Bot, event: GroupMessageEvent, args: Message = CommandArg()):
    """设置群聊精华消息"""
    # 获取群号
    group_id = event.group_id
    # 检查群聊是否为配置群聊
    if group_id not in config.allowed_groups:
        pass

    try:
        # 获取群号
        group_id = event.group_id

        # 检查命令参数中是否有msg_id
        if args and str(args).strip():
            arg_text = str(args).strip()
            # 尝试解析为数字（msg_id）
            try:
                msg_id = int(arg_text)
                print(f"使用命令参数中的消息ID: {msg_id}")
                
            except ValueError:
                # 如果不是数字，忽略参数，使用回复消息
                pass

        # 检查是否为回复消息
        elif hasattr(event, 'reply') and event.reply:
            msg_id = event.reply.message_id
        else:
            return

        result = await bot.call_api("set_essence_msg", message_id=msg_id)

    except Exception as e:
        return