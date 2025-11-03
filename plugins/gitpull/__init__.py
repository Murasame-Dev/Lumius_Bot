from nonebot import get_plugin_config
from nonebot.plugin import PluginMetadata

from . import __main__ as __main__

from .config import Config

__plugin_meta__ = PluginMetadata(
    name="gitpull",
    description="Git更新插件 - 拉取最新代码并自动重启",
    usage="命令：/Lumius更新\n功能：拉取Git仓库最新代码，显示更新日志，并自动重启Bot\n权限：仅SUPERUSER可用",
    config=Config,
)

config = get_plugin_config(Config)

