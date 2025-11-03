"""同意加群请求"""

from nonebot import on_command, get_plugin_config
from nonebot.adapters.onebot.v11 import Bot, Message, MessageEvent, GROUP_ADMIN, GROUP_OWNER, GroupMessageEvent
from nonebot.permission import SUPERUSER
from nonebot.params import CommandArg, EventMessage
from nonebot.log import logger

from .config import Config
from .__main__ import pending_requests, flag_to_user, user_to_flag
from .Msg import build_approve_message

# 获取配置
config = get_plugin_config(Config)


# 同意加群请求命令
# 权限：超级用户 | 群管理员 | 群主
approve_request = on_command(
    "approve",
    aliases={"批准", "同意加群请求", "同意请求", "同意"},
    priority=5,
    block=True,
    permission=SUPERUSER | GROUP_ADMIN | GROUP_OWNER
)


@approve_request.handle()
async def handle_approve(bot: Bot, event: MessageEvent, args: Message = CommandArg()):
    """同意加群请求"""
    # 获取当前群号
    if not isinstance(event, GroupMessageEvent):
        await approve_request.finish("此命令只能在群聊中使用")
    
    group_id = event.group_id
    
    # 获取参数
    arg_text = args.extract_plain_text().strip()
    
    # 检查是否是回复消息
    reply = event.reply
    flag = None
    user_id = None
    
    if reply:
        # 从回复消息中提取QQ号
        # 检查消息中是否包含 at 标签
        for seg in reply.message:
            if seg.type == "at":
                user_id = int(seg.data["qq"])
                break
        
        # 如果没有 at，尝试从文本中提取QQ号
        if not user_id:
            reply_text = reply.message.extract_plain_text()
            # 尝试匹配多种格式
            import re
            # 匹配 "QQ: 123456789" 格式
            match = re.search(r'QQ[:\s]+(\d+)', reply_text, re.IGNORECASE)
            if not match:
                # 匹配 "[昵称(QQ号)]" 格式
                match = re.search(r'\((\d+)\)', reply_text)
            if not match:
                # 匹配纯数字（至少5位）
                match = re.search(r'\b(\d{5,})\b', reply_text)
            
            if match:
                user_id = int(match.group(1))
                if config.joinmsg_log:
                    logger.info(f"从回复消息中提取到 QQ号: {user_id}")
        
        if user_id:
            # 通过 QQ号 查找对应的 Flag
            user_key = (group_id, user_id)
            if user_key in user_to_flag:
                flag = user_to_flag[user_key]
                if config.joinmsg_log:
                    logger.info(f"通过回复消息找到 Flag: QQ{user_id} -> {flag}")
            else:
                await approve_request.finish(f"未找到 QQ {user_id} 在群 {group_id} 的加群请求")
        else:
            if config.joinmsg_log:
                logger.warning(f"无法从回复消息中提取 QQ号，消息内容: {reply.message.extract_plain_text()[:100]}")
    
    # 如果没有通过回复找到，检查参数
    if not flag and arg_text:
        # 尝试判断参数是 Flag 还是 QQ号
        if arg_text.isdigit() and len(arg_text) >= 5:
            # 可能是 QQ号，先尝试作为 QQ号
            potential_user_id = int(arg_text)
            user_key = (group_id, potential_user_id)
            if user_key in user_to_flag:
                flag = user_to_flag[user_key]
                user_id = potential_user_id
                if config.joinmsg_log:
                    logger.info(f"通过 QQ号 找到 Flag: QQ{user_id} -> {flag}")
            else:
                # 尝试作为 Flag
                if arg_text in flag_to_user:
                    flag = arg_text
                    group_id, user_id = flag_to_user[flag]
                    if config.joinmsg_log:
                        logger.info(f"使用 Flag: {flag}")
                else:
                    await approve_request.finish(f"未找到 QQ {potential_user_id} 或 Flag {arg_text} 的加群请求")
        else:
            # 作为 Flag 处理
            if arg_text in flag_to_user:
                flag = arg_text
                group_id, user_id = flag_to_user[flag]
                if config.joinmsg_log:
                    logger.info(f"使用 Flag: {flag}")
            else:
                await approve_request.finish(f"未找到 Flag {arg_text} 的加群请求")
    
    if not flag:
        return
    
    try:
        # 同意加群请求
        await bot.set_group_add_request(
            flag=flag,
            sub_type="add",
            approve=True
        )
        
        # 从映射中移除
        if flag in flag_to_user:
            del flag_to_user[flag]
        user_key = (group_id, user_id)
        if user_key in user_to_flag:
            del user_to_flag[user_key]
        
        # 从待处理列表中移除所有该用户的请求
        keys_to_remove = [key for key, info in pending_requests.items() 
                         if info["user_id"] == user_id and info["group_id"] == group_id]
        for key in keys_to_remove:
            del pending_requests[key]
        
        # 构建并发送反馈消息
        msg = build_approve_message(user_id, group_id)
        await approve_request.finish(msg)
        
        if config.joinmsg_log:
            logger.info(f"已同意用户 {user_id} 加入群 {group_id} (Flag: {flag})")
        
    except Exception as e:
        return
