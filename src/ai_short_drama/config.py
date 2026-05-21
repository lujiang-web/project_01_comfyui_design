"""配置管理"""
import os
from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, Field


class VideoConfig(BaseModel):
    resolution: tuple = (1080, 1920)
    fps: int = 24
    duration: int = 30
    shots: int = 6
    protagonist: int = 1


class ComfyUIConfig(BaseModel):
    api_url: str = "http://127.0.0.1:8188"
    timeout: int = 300
    max_concurrent: int = 2
    workflow_dir: str = "./workflows"


class LLMConfig(BaseModel):
    provider: str = "openai"
    model: str = "gpt-4o"
    api_key_env: str = "OPENAI_API_KEY"
    max_retries: int = 3


class TTSConfig(BaseModel):
    provider: str = "edge"
    voice: str = "zh-CN-XiaoxiaoNeural"
    rate: str = "+0%"
    volume: str = "+0%"


class FFmpegConfig(BaseModel):
    path: str = "ffmpeg"
    threads: int = 8


class CacheSubdirs(BaseModel):
    scripts: str = "./cache/scripts"
    storyboards: str = "./cache/storyboards"
    prompts: str = "./cache/prompts"
    renders: str = "./cache/renders"
    audio: str = "./cache/audio"


class CacheConfig(BaseModel):
    enabled: bool = True
    cache_dir: str = "./cache"
    subdirs: CacheSubdirs = Field(default_factory=CacheSubdirs)


class PromptConfig(BaseModel):
    version: str = "v0.1"
    style: str = "cinematic"
    renderer: str = "comfy"


class LoggingConfig(BaseModel):
    level: str = "INFO"
    format: str = "json"


class Config(BaseModel):
    project_name: str = "ai_short_drama"
    version: str = "0.1.0"
    output_dir: str = "./outputs"

    video: VideoConfig = Field(default_factory=VideoConfig)
    comfyui: ComfyUIConfig = Field(default_factory=ComfyUIConfig)
    llm: LLMConfig = Field(default_factory=LLMConfig)
    tts: TTSConfig = Field(default_factory=TTSConfig)
    ffmpeg: FFmpegConfig = Field(default_factory=FFmpegConfig)
    cache: CacheConfig = Field(default_factory=CacheConfig)
    prompt: PromptConfig = Field(default_factory=PromptConfig)
    logging: LoggingConfig = Field(default_factory=LoggingConfig)


def load_config(config_path: str = "config.yaml") -> Config:
    """加载配置文件"""
    config_file = Path(config_path)

    if config_file.exists():
        with open(config_file, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
            return Config(**data)

    return Config()


# 全局配置实例
_config: Config | None = None


def get_config() -> Config:
    """获取配置单例"""
    global _config
    if _config is None:
        _config = load_config()
    return _config
