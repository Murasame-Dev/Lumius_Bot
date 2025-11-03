from pydantic import BaseModel


class Config(BaseModel):
    """Plugin Config Here"""
    allowed_groups: list[int] = []