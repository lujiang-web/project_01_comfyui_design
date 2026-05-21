"""ComfyUI 工作流管理器"""
import json
import random
from pathlib import Path
from typing import Optional

from ..config import get_config
from ..models.prompt import CompiledPrompt
from ..utils.logging import get_logger

logger = get_logger(__name__)


class WorkflowManager:
    """ComfyUI 工作流管理器"""

    def __init__(self, workflow_dir: Optional[Path] = None):
        config = get_config()
        self.workflow_dir = Path(workflow_dir or config.comfyui.workflow_dir)
        self.workflows: dict[str, dict] = {}
        self._load_workflows()

    def _load_workflows(self):
        """加载所有预定义工作流"""
        if not self.workflow_dir.exists():
            self.workflow_dir.mkdir(parents=True, exist_ok=True)
            logger.info("workflow_dir_created", path=str(self.workflow_dir))
            return

        for wf_file in self.workflow_dir.glob("*.json"):
            try:
                self.workflows[wf_file.stem] = json.loads(wf_file.read_text(encoding="utf-8"))
                logger.info("workflow_loaded", name=wf_file.stem, version=self.workflows[wf_file.stem].get("version", "unknown"))
            except Exception as e:
                logger.warning("workflow_load_failed", name=wf_file.stem, error=str(e))

    def get_workflow(self, name: str) -> Optional[dict]:
        """获取工作流"""
        return self.workflows.get(name)

    def list_workflows(self) -> list[str]:
        """列出所有工作流"""
        return list(self.workflows.keys())

    def render_workflow(
        self,
        workflow_name: str,
        context: dict
    ) -> dict:
        """
        渲染带参数的工作流

        context 包含:
        - prompt: str (主 prompt)
        - negative_prompt: str
        - width: int
        - height: int
        - seed: int (可选)
        """
        workflow = self.workflows.get(workflow_name)
        if not workflow:
            raise ValueError(f"Workflow not found: {workflow_name}")

        # 获取 nodes
        nodes = workflow.get("nodes", workflow)
        if not nodes:
            nodes = workflow

        # 深拷贝避免修改原工作流
        import copy
        rendered = copy.deepcopy(nodes)

        # 替换占位符
        def replace_placeholders(obj):
            if isinstance(obj, str):
                for key, value in context.items():
                    placeholder = f"${{{key}}}"
                    if placeholder in obj:
                        obj = obj.replace(placeholder, str(value))
                return obj
            elif isinstance(obj, dict):
                return {k: replace_placeholders(v) for k, v in obj.items()}
            elif isinstance(obj, list):
                return [replace_placeholders(item) for item in obj]
            return obj

        return replace_placeholders(rendered)

    def create_keyframe_workflow(
        self,
        prompt: CompiledPrompt,
        width: int = 1024,
        height: int = 1536,
        seed: Optional[int] = None,
        filename_prefix: Optional[str] = None,
        steps: int = 32,
        cfg: float = 5.8,
    ) -> dict:
        """创建关键帧生成工作流"""
        workflow = self.get_workflow("base_keyframe")
        if not workflow:
            return self._create_simple_workflow(prompt, width, height, seed, filename_prefix, steps, cfg)

        # 渲染工作流
        rendered = self.render_workflow("base_keyframe", {
            "positive_prompt": prompt.main_prompt,
            "negative_prompt": prompt.negative_prompt,
            "width": width,
            "height": height,
            "seed": seed if seed is not None else random.randint(0, 2**32 - 1),
            "steps": steps,
            "cfg": cfg,
        })

        # 如果指定了 filename_prefix，更新 SaveImage 节点的 filename_prefix
        if filename_prefix:
            for node in rendered.values():
                if isinstance(node, dict) and node.get("class_type") == "SaveImage":
                    node["inputs"]["filename_prefix"] = filename_prefix

        return rendered

    def _create_simple_workflow(
        self,
        prompt: CompiledPrompt,
        width: int,
        height: int,
        seed: Optional[int],
        filename_prefix: Optional[str] = None,
        steps: int = 32,
        cfg: float = 5.8,
    ) -> dict:
        """创建简单工作流 (用于没有预定义工作流时)"""
        import random as rnd
        actual_seed = seed if seed is not None else rnd.randint(0, 2**32 - 1)
        prefix = filename_prefix or "shot"

        return {
            "1": {
                "inputs": {
                    "ckpt_name": "RealVisXL_V5.0_fp16.safetensors"
                },
                "class_type": "CheckpointLoaderSimple"
            },
            "2": {
                "inputs": {
                    "text": prompt.main_prompt,
                    "clip": ["1", 1]
                },
                "class_type": "CLIPTextEncode"
            },
            "3": {
                "inputs": {
                    "text": prompt.negative_prompt,
                    "clip": ["1", 1]
                },
                "class_type": "CLIPTextEncode"
            },
            "4": {
                "inputs": {
                    "width": width,
                    "height": height,
                    "batch_size": 1
                },
                "class_type": "EmptyLatentImage"
            },
            "5": {
                "inputs": {
                    "seed": actual_seed,
                    "steps": steps,
                    "cfg": cfg,
                    "sampler_name": "dpmpp_2m",
                    "scheduler": "karras",
                    "positive": ["2", 0],
                    "negative": ["3", 0],
                    "latent_image": ["4", 0],
                    "model": ["1", 0],
                    "denoise": 1.0
                },
                "class_type": "KSampler"
            },
            "6": {
                "inputs": {
                    "samples": ["5", 0],
                    "vae": ["1", 2]
                },
                "class_type": "VAEDecode"
            },
            "7": {
                "inputs": {
                    "filename_prefix": prefix,
                    "images": ["6", 0]
                },
                "class_type": "SaveImage"
            }
        }


def main():
    """测试工作流加载"""
    manager = WorkflowManager()
    print(f"Loaded workflows: {manager.list_workflows()}")


if __name__ == "__main__":
    main()
