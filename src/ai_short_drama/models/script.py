"""剧本模型"""
from typing import List, Optional
from pydantic import BaseModel, Field


class Dialogue(BaseModel):
    """对话"""
    character_id: str
    character_name: str
    text: str
    emotion: str = "neutral"  # happy, sad, angry, neutral


class Scene(BaseModel):
    """场景"""
    id: str
    title: str
    location: str  # 室内/室外, 具体地点
    time_of_day: str  # 白天, 夜晚, 黎明, 黄昏
    dialogues: List[Dialogue] = Field(default_factory=list)
    narration: Optional[str] = None  # 旁白


class Act(BaseModel):
    """幕"""
    id: int
    title: str
    scenes: List[Scene] = Field(default_factory=list)


class Script(BaseModel):
    """剧本"""
    title: str
    logline: str  # 一句话简介
    genre: str  # 题材类型
    acts: List[Act] = Field(default_factory=list)
    duration_estimate: float = 0.0  # 秒

    # V0 固定规格
    target_shots: int = 6  # 目标镜头数
    target_duration: int = 30  # 目标时长(秒)
