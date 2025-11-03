from pydantic import BaseModel


class Config(BaseModel):
    """Git Pull Plugin Config"""
    # Git仓库路径，默认为当前目录
    gitpull_repo_path: str = "."
