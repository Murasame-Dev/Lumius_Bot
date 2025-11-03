"""加群请求处理主模块"""

from nonebot import on_request, get_plugin_config
from nonebot.adapters.onebot.v11 import Bot, GroupRequestEvent
from nonebot.log import logger

from .config import Config
from .Msg import build_request_message

import time
from typing import Dict, Tuple

# 获取配置
config = get_plugin_config(Config)

# 用于存储待处理的加群请求
pending_requests = {}

# 存储 Flag 到 (群号, QQ号) 的映射
# 格式: {flag: (group_id, user_id)}
flag_to_user: Dict[str, Tuple[int, int]] = {}

# 存储 (群号, QQ号) 到 Flag 的反向映射
# 格式: {(group_id, user_id): flag}
user_to_flag: Dict[Tuple[int, int], str] = {}

# 存储 (群号, QQ号) 到最后请求时间的映射
# 格式: {(group_id, user_id): timestamp}
last_request_time: Dict[Tuple[int, int], float] = {}


# 监听加群请求事件
group_request = on_request(priority=5, block=False)


@group_request.handle()
async def handle_group_request(bot: Bot, event: GroupRequestEvent):
    """处理加群请求通知"""
    if event.sub_type != "add":
        return
    
    # 获取请求信息
    user_id = event.user_id
    group_id = event.group_id
    comment = event.comment or "*并没有写呢qwq*"
    flag = event.flag
    
    # 用户标识
    user_key = (group_id, user_id)
    current_time = time.time()
    
    # 更新 Flag 映射（双向）
    flag_to_user[flag] = user_key
    user_to_flag[user_key] = flag
    if config.joinmsg_log:
        logger.info(f"更新 Flag 映射: {flag} -> 群{group_id} 用户{user_id}")
    
    # 检查是否在冷却时间内
    should_send = True
    if user_key in last_request_time:
        time_diff = current_time - last_request_time[user_key]
        if time_diff < config.joinmsg_cooldown_time:
            # 在冷却时间内，只更新映射，不发送消息
            should_send = False
            if config.joinmsg_log:
                logger.info(f"用户 {user_id} 申请加入群 {group_id} 在冷却中 ({time_diff:.1f}秒前发送过)，已更新 Flag 但不重复发送通知")
    
    # 存储请求信息
    request_key = f"{group_id}_{user_id}_{flag}"
    pending_requests[request_key] = {
        "user_id": user_id,
        "group_id": group_id,
        "flag": flag,
        "comment": comment
    }
    
    # 如果在冷却时间内，不发送消息
    if not should_send:
        return
    
    # 更新最后请求时间
    last_request_time[user_key] = current_time
    
    # 获取用户昵称
    try:
        user_info = await bot.get_stranger_info(user_id=user_id)
        nickname = user_info.get("nickname", "未获取到名字")
    except Exception as e:
        logger.warning(f"获取用户 {user_id} 信息失败: {e}")
        nickname = "未获取到名字"
    
    # 构建通知消息
    msg = build_request_message(user_id, group_id, comment, flag, nickname)
    
    # 向配置的群聊发送通知
    for announce_group in config.allowed_announce_groups:
        try:
            await bot.send_group_msg(
                group_id=announce_group,
                message=msg
            )
            if config.joinmsg_log:
                logger.info(f"已向群 {announce_group} 发送加群请求通知")
        except Exception as e:
            logger.error(f"向群 {announce_group} 发送通知失败: {e}")
