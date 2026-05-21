"""ComfyUI 渲染器"""
import time
from pathlib import Path
from typing import Optional

from ..config import get_config
from ..models.prompt import CompiledPrompt, PromptMetadata
from ..utils.logging import get_logger
from .base_renderer import BaseRenderer

logger = get_logger(__name__)


class ComfyRenderer(BaseRenderer):
    """ComfyUI 渲染器"""

    # 质量前缀词
    QUALITY_PREFIX = "cinematic still frame, high quality, detailed face, realistic lighting, film look, dramatic composition"

    # 负向 prompt
    NEGATIVE_PROMPT = (
        "low quality, blurry, deformed, bad anatomy, bad hands, extra fingers, watermark, text, logo, "
        "jpeg artifacts, worst quality, low resolution, duplicate face, multiple faces, extra head, "
        "merged face, extra body, long neck, thin neck, distorted neck, elongated neck, bad proportions, "
        "deformed fingers, malformed hands, poorly drawn hands, fused fingers, missing fingers, extra digits, "
        "twisted fingers, broken fingers, disfigured, mutated limbs, "
        "long torso, short legs, elongated body, disproportionate body, wrong hand shape, "
        "floating lantern, hovering lantern, lantern in midair, lantern floating, "
        "fingers gripping, finger overlap, hand gesture, raised hand, arm raised"
    )

    # 默认分辨率
    PRIMARY_RESOLUTION = (1024, 1536)  # 9:16 竖屏
    FALLBACK_RESOLUTION = (832, 1216)   # 显存不足时 fallback

    # V1.3.1 Render params
    DEFAULT_STEPS = 32
    DEFAULT_CFG = 5.8

    def __init__(self):
        from ..integration.comfyui_client import ComfyUIClient
        from ..integration.workflow_manager import WorkflowManager

        self.client = ComfyUIClient()
        self.workflow_manager = WorkflowManager()

    def close(self):
        self.client.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()

    def test_connection(self) -> bool:
        """测试连接"""
        return self.client.test_connection()

    def render(
        self,
        prompt: CompiledPrompt,
        output_dir: Path,
        width: int = 1024,
        height: int = 1536,
        seed: Optional[int] = None,
    ) -> list[Path]:
        """渲染图像"""
        # 构建完整 prompt (质量前缀 + 用户 prompt)
        full_positive = f"{self.QUALITY_PREFIX}, {prompt.main_prompt}"

        # 更新 metadata
        metadata = PromptMetadata(
            version="v0_keyframe_quality",
            style="cinematic",
            renderer="comfy"
        )

        # V1.3.1 Derive seed from character_seed + shot_index for face consistency
        # character_seed is a hex string (e.g., "149bc964") → 32-bit int
        # XOR with shot_index so each shot gets a unique but character-consistent seed
        render_seed = seed
        if render_seed is None and prompt.character_seed:
            try:
                char_seed_int = int(prompt.character_seed, 16)
                shot_index = int(prompt.shot_id.split("_")[-1]) if "_" in prompt.shot_id else 0
                render_seed = char_seed_int ^ shot_index
            except (ValueError, IndexError):
                render_seed = None

        # 创建编译后的 prompt
        compiled = CompiledPrompt(
            shot_id=prompt.shot_id,
            main_prompt=full_positive,
            negative_prompt=self.NEGATIVE_PROMPT,
            metadata=metadata,
            character_seed=prompt.character_seed,
        )

        # 创建工作流 (V1.3.1: steps=32, cfg=5.8)
        workflow = self.workflow_manager.create_keyframe_workflow(
            prompt=compiled,
            width=width,
            height=height,
            seed=render_seed,
            filename_prefix=prompt.shot_id,
            steps=self.DEFAULT_STEPS,
            cfg=self.DEFAULT_CFG,
        )

        # 执行渲染
        images = self.client.render_workflow(workflow, output_dir)
        return images

    def render_with_fallback(
        self,
        prompt: CompiledPrompt,
        output_dir: Path,
        seed: Optional[int] = None,
    ) -> tuple[list[Path], tuple[int, int]]:
        """渲染图像，显存不足时自动降级"""
        # 优先使用高分辨率
        try:
            images = self.render(
                prompt=prompt,
                output_dir=output_dir,
                width=self.PRIMARY_RESOLUTION[0],
                height=self.PRIMARY_RESOLUTION[1],
                seed=seed,
            )
            return images, self.PRIMARY_RESOLUTION
        except Exception as e:
            logger.warning("render_failed_trying_fallback", error=str(e))
            # fallback 到低分辨率
            images = self.render(
                prompt=prompt,
                output_dir=output_dir,
                width=self.FALLBACK_RESOLUTION[0],
                height=self.FALLBACK_RESOLUTION[1],
                seed=seed,
            )
            return images, self.FALLBACK_RESOLUTION


def create_test_prompt(text: str) -> CompiledPrompt:
    """创建测试用 prompt"""
    return CompiledPrompt(
        shot_id="test_shot",
        main_prompt=text,
        negative_prompt=ComfyRenderer.NEGATIVE_PROMPT,
        metadata=PromptMetadata(version="v0_keyframe_quality"),
    )
