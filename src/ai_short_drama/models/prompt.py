"""Prompt模型"""
from dataclasses import dataclass
from typing import Optional

from pydantic import BaseModel, Field


@dataclass
class PromptMetadata:
    """Prompt元数据"""
    version: str = "v0.1"
    style: str = "cinematic"
    renderer: str = "comfy"


class CompiledPrompt(BaseModel):
    """编译后的Prompt"""
    shot_id: str
    metadata: PromptMetadata = Field(default_factory=PromptMetadata)

    # 主体 Prompt
    main_prompt: str

    # 负向 Prompt
    negative_prompt: str = "low quality, blurry, deformed, extra fingers, bad anatomy, watermark, text, logo, signature"

    # 各部分分解(用于调试)
    character_prompt: str = ""
    environment_prompt: str = ""
    style_prompt: str = ""
    camera_prompt: str = ""

    # 角色锁定 (Patch1)
    gender_lock: Optional[str] = None  # "1girl" or "1boy"
    face_lock: Optional[str] = None    # "detailed face, young woman"
    outfit_lock: Optional[str] = None  # "elegant night dress" or "casual clothing"

    # V1.3.1 Character seed for KSampler (not embedded in prompt text)
    character_seed: Optional[str] = None  # hex string, e.g. "149bc964"

    # 状态
    generated: bool = False
    output_path: Optional[str] = None

    def cache_key(self) -> str:
        """生成缓存key"""
        import hashlib
        content = f"{self.main_prompt}{self.metadata.version}{self.metadata.style}{self.metadata.renderer}"
        return hashlib.md5(content.encode()).hexdigest()
