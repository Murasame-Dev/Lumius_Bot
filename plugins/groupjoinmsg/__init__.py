from nonebot import get_plugin_config
from nonebot.plugin import PluginMetadata

# 发送加群请求信息
from . import __main__ as __main__
# 同意加群请求
from . import ApproveJoin as ApproveJoin
# 拒绝加群请求
from . import RejectJoin as RejectJoin

from .config import Config

__plugin_meta__ = PluginMetadata(
    name="加群请求处理",
    description="处理加群请求，支持同意/拒绝加群申请",
    usage="""
    加群请求处理插件
    ━━━━━━━━━━━━━━━
    功能：
    1. 自动接收并通知加群请求
    2. 同意加群请求（支持回复消息/QQ号/Flag）
    3. 拒绝加群请求（支持回复消息/QQ号/Flag）
    4. 查看待处理请求列表
    5. 1分钟内同一用户重复请求自动合并
    
    命令用法：
    
    【同意加群】
    • 回复加群通知消息：/批准
    • 指定 QQ号：/批准 123456789
    • 指定 Flag：/批准 <Flag>
    • 命令别名：approve / 批准 / 同意加群请求 / 同意请求 / 同意
    
    【拒绝加群】
    • 回复加群通知消息：/拒绝 [理由]
    • 指定 QQ号：/拒绝 123456789 [理由]
    • 指定 Flag：/拒绝 <Flag> [理由]
    • 命令别名：reject / 拒绝 / 拒绝加群请求 / 拒绝请求
    
    【查看待处理】
    • 待处理加群 / 加群请求列表 / 查看加群请求
    
    配置：
    • allowed_announce_groups: 接收通知的群聊列表
    • joinmsg_cooldown_time: 加群请求冷却时间（秒，默认60秒）
    • joinmsg_log: 是否启用详细日志（默认True）
    
    权限：
    • 超级用户、群管理员、群主可以处理加群请求
    """,
    config=Config,
)

config = get_plugin_config(Config)

