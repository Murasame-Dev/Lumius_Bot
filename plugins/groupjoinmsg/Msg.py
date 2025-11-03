"""构建加群请求消息体"""


def build_request_message(user_id: int, group_id: int, comment: str, flag: str, nickname: str = None) -> str:
    """
    构建加群请求通知消息
    
    Args:
        user_id: 请求人QQ号
        group_id: 目标群号
        comment: 验证信息
        flag: 请求标识
        nickname: 用户昵称（可选）
    
    Returns:
        格式化的消息文本
    """
    if nickname is None:
        nickname = "未知"
    
    msg = (
        f"Ciallo～(∠・ω< )⌒★\n"
        f"[{nickname}] 请求加入大家庭！\n"
        f"QQ: {user_id}\n"
        f"加群原因：\n"
        f"{comment}\n"
        f"Flag：{flag}\n"
        f"\n"
        f"管理员可以回复消息使用以下命令处理请求：\n"
        f"同意加群请求：/批准\n"
        f"拒绝加群请求：/拒绝 原因(可选)"
    )
    return msg


def build_approve_message(user_id: int, group_id: int) -> str:
    """
    构建同意加群的反馈消息
    
    Args:
        user_id: 用户QQ号
        group_id: 群号
    
    Returns:
        格式化的反馈消息
    """
    return (
        f"已同意加群请求\n"
        f"如果没有反应,可能是其他管理员已经处理"
    )


def build_reject_message(user_id: int, group_id: int, reason: str) -> str:
    reason_msg = reason or "没有写"
    """
    构建拒绝加群的反馈消息
    
    Args:
        user_id: 用户QQ号
        group_id: 群号
        reason: 拒绝理由
    
    Returns:
        格式化的反馈消息
    """
    return (
        f"已拒绝加群请求\n"
        f"原因：{reason_msg}"
    )


def build_pending_list_message(pending_requests: dict) -> str:
    """
    构建待处理加群请求列表消息
    
    Args:
        pending_requests: 待处理请求字典
    
    Returns:
        格式化的列表消息
    """
    if not pending_requests:
        return "当前没有待处理的加群请求"
    
    msg = "待处理的加群请求：\n" + "━" * 20 + "\n"
    for idx, (key, info) in enumerate(pending_requests.items(), 1):
        msg += (
            f"{idx}. 用户：{info['user_id']}\n"
            f"   群号：{info['group_id']}\n"
            f"   验证信息：{info['comment']}\n"
            f"   标识：{info['flag']}\n"
            f"━" * 20 + "\n"
        )
    
    return msg.strip()
