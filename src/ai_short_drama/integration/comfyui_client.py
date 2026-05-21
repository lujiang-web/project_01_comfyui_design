"""ComfyUI API 客户端"""
import json
import time
import uuid
from pathlib import Path
from typing import Optional

import requests

from ..config import get_config
from ..utils.logging import get_logger

logger = get_logger(__name__)


class ComfyUIClient:
    """ComfyUI REST API 客户端"""

    def __init__(self, api_url: Optional[str] = None, timeout: int = 300):
        config = get_config()
        self.api_url = api_url or config.comfyui.api_url
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({"Content-Type": "application/json"})

    def close(self):
        """关闭客户端"""
        self.session.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()

    def get_history(self, prompt_id: str) -> dict:
        """获取历史记录"""
        url = f"{self.api_url}/history/{prompt_id}"
        response = self.session.get(url, timeout=self.timeout)
        response.raise_for_status()
        return response.json()

    def queue_prompt(self, workflow: dict) -> str:
        """提交 prompt 到队列，返回 prompt_id"""
        url = f"{self.api_url}/prompt"
        payload = {"prompt": workflow, "prompt_id": str(uuid.uuid4())}
        response = self.session.post(url, json=payload, timeout=self.timeout)
        response.raise_for_status()
        result = response.json()
        return result["prompt_id"]

    def get_prompt_status(self, prompt_id: str) -> dict:
        """获取 prompt 执行状态"""
        url = f"{self.api_url}/history/{prompt_id}"
        response = self.session.get(url, timeout=self.timeout)
        response.raise_for_status()
        data = response.json()
        return data.get(prompt_id, {"status": "not_found"})

    def get_image_list(self) -> list:
        """获取图像列表"""
        url = f"{self.api_url}/object_info"
        response = self.session.get(url, timeout=self.timeout)
        response.raise_for_status()
        return response.json()

    def download_image(self, filename: str, save_dir: Path) -> Path:
        """下载图像到本地"""
        url = f"{self.api_url}/view"
        params = {"filename": filename, "type": "output"}

        response = self.session.get(url, params=params, timeout=self.timeout)
        response.raise_for_status()

        save_path = save_dir / filename
        with open(save_path, "wb") as f:
            f.write(response.content)

        return save_path

    def load_workflow(self, workflow_path: Path) -> dict:
        """加载工作流 JSON"""
        with open(workflow_path, "r", encoding="utf-8") as f:
            return json.load(f)

    def render_workflow(
        self,
        workflow: dict,
        output_dir: Path,
        poll_interval: float = 1.0
    ) -> list[Path]:
        """
        执行工作流并等待完成，返回图像路径列表
        """
        # 1. 提交工作流
        prompt_id = self.queue_prompt(workflow)
        logger.info("workflow_queued", prompt_id=prompt_id)

        # 2. 轮询等待完成
        while True:
            history = self.get_history(prompt_id)
            prompt_data = history.get(prompt_id, {})

            # 状态可能在 status.status_str 或 status.status
            status_info = prompt_data.get("status", {})
            status_str = status_info.get("status_str") or status_info.get("status", "running")

            if status_str in ("success", "completed"):
                status = prompt_data  # 保存用于获取输出
                break
            elif status_str == "failed":
                raise RuntimeError(f"Workflow failed: {status_info.get('error')}")

            time.sleep(poll_interval)

        # 3. 获取输出图像
        output_images = []
        outputs = status.get("outputs", {})

        for node_id, node_output in outputs.items():
            if "images" in node_output:
                for img in node_output["images"]:
                    filename = img["filename"]
                    img_path = self.download_image(filename, output_dir)
                    output_images.append(img_path)
                    logger.info("image_downloaded", filename=filename, path=str(img_path))

        return output_images

    def test_connection(self) -> bool:
        """测试 API 连通性"""
        try:
            url = f"{self.api_url}/system_stats"
            response = self.session.get(url, timeout=5)
            return response.status_code == 200
        except Exception as e:
            logger.error("connection_test_failed", error=str(e))
            return False


def main():
    """测试连通性"""
    with ComfyUIClient() as client:
        if client.test_connection():
            print("✓ ComfyUI API 连接成功!")
        else:
            print("✗ ComfyUI API 连接失败!")


if __name__ == "__main__":
    main()
