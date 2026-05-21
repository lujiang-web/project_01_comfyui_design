"""项目模型"""
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Optional
from uuid import uuid4

from pydantic import BaseModel, Field


class ProjectStatus(str, Enum):
    PENDING = "pending"
    GENERATING_SCRIPT = "generating_script"
    CREATING_STORYBOARD = "creating_storyboard"
    GENERATING_PROMPTS = "generating_prompts"
    RENDERING = "rendering"
    GENERATING_AUDIO = "generating_audio"
    ASSEMBLING = "assembling"
    COMPLETED = "completed"
    FAILED = "failed"


class Project(BaseModel):
    """项目模型"""

    id: str = Field(default_factory=lambda: str(uuid4()))
    name: str  # 项目名称，如"穿越复仇"
    genre: str = "unknown"  # 题材类型
    status: ProjectStatus = ProjectStatus.PENDING

    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

    # Manifest version for stale output detection
    manifest_version: str = "1.2.2"  # Incremented on pipeline changes

    # 文件路径
    output_dir: Path = Field(default=Path("./outputs"))

    # 阶段结果文件路径
    script_path: Optional[Path] = None
    storyboard_path: Optional[Path] = None
    prompts_path: Optional[Path] = None
    timeline_path: Optional[Path] = None

    # 输出文件
    video_path: Optional[Path] = None
    subtitle_path: Optional[Path] = None

    # 统计数据
    shot_count: int = 0
    duration: float = 0.0  # 秒

    class Config:
        json_encoders = {Path: str, datetime: lambda v: v.isoformat()}
