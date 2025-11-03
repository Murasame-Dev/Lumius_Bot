from pydantic import BaseModel


class Config(BaseModel):
    """Plugin Config Here"""
    # 允许发送加群请求通知的群聊列表
    allowed_announce_groups: list[int] = []
    # 加群请求冷却时间（秒），同一用户在此时间内的重复请求不会发送新通知
    joinmsg_cooldown_time: int = 60
    # 是否启用详细日志
    joinmsg_log: bool = True
