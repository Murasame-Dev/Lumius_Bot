from nonebot import get_plugin_config
from nonebot.plugin import PluginMetadata

# 不必多说，看模块就知道意思了
from . import SetEssenceMsg as SetEssenceMsg
from . import DelEssenceMsg as DelEssenceMsg
# 此模块负责获取被引用的消息 ID,然后回复被引用的信息,并发送其消息 ID
from . import GetMsgID as GetMsgID

from .config import Config

__plugin_meta__ = PluginMetadata(
    name="SetEssence",
    description="",
    usage="",
    config=Config,
)

config = get_plugin_config(Config)

