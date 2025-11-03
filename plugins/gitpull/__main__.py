import os
import subprocess
from nonebot import on_command, get_driver
from nonebot.adapters.onebot.v11 import Bot, MessageEvent
from nonebot.permission import SUPERUSER
from nonebot.log import logger
from nonebot import get_plugin_config
from .config import Config

config = get_plugin_config(Config)

# 注册更新命令，仅SUPERUSER可用
update = on_command("Lumius更新", priority=5, block=True, permission=SUPERUSER)


@update.handle()
async def handle_update(bot: Bot, event: MessageEvent):
    """处理更新命令"""
    try:
        # 发送开始更新的消息
        await update.send("开始拉取更新...")
        
        # 获取仓库路径
        repo_path = config.gitpull_repo_path
        if repo_path == ".":
            repo_path = os.getcwd()
        
        # 检查是否是git仓库
        if not os.path.exists(os.path.join(repo_path, ".git")):
            await update.finish("当前目录不是Git仓库！")
            return
        
        # 获取更新前的commit hash
        old_commit = get_current_commit(repo_path)
        if not old_commit:
            await update.finish("获取当前版本信息失败！")
            return
        
        # 执行git pull
        result = await git_pull(repo_path)
        
        if result["success"]:
            # 获取更新后的commit hash
            new_commit = get_current_commit(repo_path)
            
            # 如果有更新，获取更新日志
            if old_commit != new_commit:
                changelog = get_changelog(repo_path, old_commit, new_commit)
                
                # 构建消息内容
                msg_content = [
                    "更新成功！",
                    "",
                    "更新日志：",
                    changelog,
                ]
                
                # 使用合并转发发送消息
                await send_forward_msg(bot, event, msg_content)
                
                # 延迟后关闭Nonebot实例
                import asyncio
                import sys
                await asyncio.sleep(3)
                
                # 发送关闭提示
                await bot.send(event, "正在重启Bot,请稍候...")
                await asyncio.sleep(1)
                
                logger.info("执行更新重启...")
                # 强制退出进程
                sys.exit(0)
                
            else:
                await update.finish("✅ 已是最新版本，无需更新！")
        else:
            error_msg = f"更新失败！\n\n错误信息：\n{result['error']}"
            await update.finish(error_msg)
            
    except Exception as e:
        return


async def git_pull(repo_path: str) -> dict:
    """执行git pull命令"""
    try:
        # 执行git pull
        process = subprocess.run(
            ["git", "pull"],
            cwd=repo_path,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=60
        )
        
        if process.returncode == 0:
            return {
                "success": True,
                "output": process.stdout
            }
        else:
            return {
                "success": False,
                "error": process.stderr or process.stdout
            }
            
    except subprocess.TimeoutExpired:
        return {
            "success": False,
            "error": "Git pull 操作超时"
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


def get_current_commit(repo_path: str) -> str:
    """获取当前commit hash"""
    try:
        process = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=repo_path,
            capture_output=True,
            text=True,
            encoding="utf-8"
        )
        if process.returncode == 0:
            return process.stdout.strip()
        return
    except Exception as e:
        logger.error(f"获取commit hash失败: {e}")
        return


def get_changelog(repo_path: str, old_commit: str, new_commit: str) -> str:
    """获取两个commit之间的更新日志"""
    try:
        process = subprocess.run(
            ["git", "log", f"{old_commit}..{new_commit}", "--oneline", "--decorate"],
            cwd=repo_path,
            capture_output=True,
            text=True,
            encoding="utf-8"
        )
        
        if process.returncode == 0 and process.stdout.strip():
            lines = process.stdout.strip().split("\n")
            # 限制显示最多10条记录
            if len(lines) > 10:
                changelog = "\n".join(lines[:10])
                changelog += f"\n... 还有 {len(lines) - 10} 条更新"
            else:
                changelog = "\n".join(lines)
            return changelog
        else:
            return "无详细日志"
            
    except Exception as e:
        return


async def send_forward_msg(bot: Bot, event: MessageEvent, content_lines: list):
    """使用合并转发发送消息"""
    try:
        # 获取Bot信息
        bot_info = await bot.get_login_info()
        bot_qq = str(bot_info["user_id"])
        bot_name = bot_info.get("nickname", "Lumius Bot")
        
        # 构建合并转发消息节点
        forward_nodes = []
        
        # 将内容按段落分组
        current_group = []
        for line in content_lines:
            if line == "" and current_group:
                # 遇到空行且有内容时，创建一个节点
                forward_nodes.append({
                    "type": "node",
                    "data": {
                        "name": bot_name,
                        "uin": bot_qq,
                        "content": "\n".join(current_group)
                    }
                })
                current_group = []
            elif line != "":
                current_group.append(line)
        
        # 添加最后一组
        if current_group:
            forward_nodes.append({
                "type": "node",
                "data": {
                    "name": bot_name,
                    "uin": bot_qq,
                    "content": "\n".join(current_group)
                }
            })
        
        # 无论多少条消息都使用合并转发
        if event.message_type == "group":
            await bot.send_group_forward_msg(
                group_id=event.group_id,
                messages=forward_nodes
            )
        else:
            # 私聊也尝试发送合并转发
            await bot.send_private_forward_msg(
                user_id=event.user_id,
                messages=forward_nodes
            )
            
    except Exception as e:
        return
