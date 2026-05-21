"""分镜模型"""
from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field


class ShotType(str, Enum):
    EXTREME_CLOSE_UP = "特写"
    CLOSE_UP = "近景"
    MEDIUM = "中景"
    LONG = "全景"
    ESTABLISHING = "场景镜头"
    POV = "主观镜头"
    INSERT = "插入镜头"


class CameraMovement(str, Enum):
    STATIC = "固定"
    PAN = "平移"
    TILT = "倾斜"
    DOLLY = "推拉"
    TRACKING = "跟拍"
    ZOOM_IN = " zoom_in"
    ZOOM_OUT = "zoom_out"


class Shot(BaseModel):
    """镜头"""
    id: str
    scene_id: str
    sequence_number: int  # 在整个剧本中的顺序

    shot_type: ShotType = ShotType.MEDIUM
    camera_movement: CameraMovement = CameraMovement.STATIC

    description: str  # 镜头描述
    duration_estimate: float = 5.0  # 秒

    # 角色和环境
    character_focus: List[str] = Field(default_factory=list)  # 出现的角色ID
    character_name: Optional[str] = None  # 角色名称(用于字幕)
    location: str = "室内"
    time_of_day: str = "白天"

    # 氛围
    mood: str = "normal"  # 紧张, 温馨, 悬疑, 浪漫, 悲伤, normal
    lighting: str = "natural"  # 自然光, 暖光, 冷光, 背光

    # 对话/字幕
    dialogue: Optional[str] = None
    narration: Optional[str] = None

    # 渲染状态
    rendered: bool = False
    rendered_path: Optional[str] = None


class Storyboard(BaseModel):
    """分镜表"""
    project_id: str
    shots: List[Shot] = Field(default_factory=list)

    total_duration: float = 0.0
    shot_count: int = 0

    # V0 固定规格
    resolution: tuple = (1080, 1920)  # 9:16 竖屏
    fps: int = 24
