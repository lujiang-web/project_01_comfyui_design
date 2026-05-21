"""缓存管理器 - 最小版"""
import json
import hashlib
from pathlib import Path
from typing import Optional, Any

from ..config import get_config


class CacheManager:
    """缓存管理器 - 基于hash去重"""

    def __init__(self, cache_dir: Optional[Path] = None):
        config = get_config()
        self.cache_dir = Path(cache_dir or config.cache.cache_dir)
        self.enabled = config.cache.enabled

        # 确保缓存目录存在
        for subdir in ["scripts", "storyboards", "prompts", "renders", "audio"]:
            (self.cache_dir / subdir).mkdir(parents=True, exist_ok=True)

        self._index_file = self.cache_dir / "cache_index.json"
        self._index = self._load_index()

    def _load_index(self) -> dict:
        """加载缓存索引"""
        if self._index_file.exists():
            with open(self._index_file, "r", encoding="utf-8") as f:
                return json.load(f)
        return {}

    def _save_index(self):
        """保存缓存索引"""
        with open(self._index_file, "w", encoding="utf-8") as f:
            json.dump(self._index, f, indent=2, ensure_ascii=False)

    def _hash_content(self, content: str) -> str:
        """计算内容hash"""
        return hashlib.md5(content.encode()).hexdigest()

    def get(self, category: str, key: str) -> Optional[Any]:
        """获取缓存"""
        if not self.enabled:
            return None

        cache_key = f"{category}:{key}"
        if cache_key in self._index:
            cache_file = Path(self._index[cache_key]["path"])
            if cache_file.exists():
                with open(cache_file, "r", encoding="utf-8") as f:
                    return json.load(f)
        return None

    def set(self, category: str, key: str, value: Any, file_suffix: str = ".json") -> str:
        """设置缓存"""
        if not self.enabled:
            return ""

        cache_key = f"{category}:{key}"
        content = json.dumps(value, indent=2, ensure_ascii=False)
        content_hash = self._hash_content(content)

        cache_file = self.cache_dir / category / f"{content_hash}{file_suffix}"
        with open(cache_file, "w", encoding="utf-8") as f:
            f.write(content)

        self._index[cache_key] = {
            "path": str(cache_file),
            "hash": content_hash,
            "category": category,
        }
        self._save_index()

        return str(cache_file)

    def get_file(self, category: str, content_hash: str, file_suffix: str = ".png") -> Optional[Path]:
        """获取缓存文件(用于renders等二进制)"""
        if not self.enabled:
            return None

        cache_file = self.cache_dir / category / f"{content_hash}{file_suffix}"
        if cache_file.exists():
            return cache_file
        return None

    def save_file(self, category: str, content_hash: str, source_path: Path, file_suffix: str = ".png") -> Path:
        """保存缓存文件"""
        if not self.enabled:
            return source_path

        cache_file = self.cache_dir / category / f"{content_hash}{file_suffix}"
        if not cache_file.exists():
            import shutil
            shutil.copy(source_path, cache_file)

        return cache_file

    def exists(self, category: str, key: str) -> bool:
        """检查缓存是否存在"""
        cache_key = f"{category}:{key}"
        if cache_key in self._index:
            cache_file = Path(self._index[cache_key]["path"])
            return cache_file.exists()
        return False

    def clear(self, category: Optional[str] = None):
        """清除缓存"""
        if category:
            cache_dir = self.cache_dir / category
            if cache_dir.exists():
                for f in cache_dir.glob("*"):
                    f.unlink()
                # 清理索引
                self._index = {k: v for k, v in self._index.items() if v["category"] != category}
                self._save_index()
        else:
            for subdir in ["scripts", "storyboards", "prompts", "renders", "audio"]:
                cache_dir = self.cache_dir / subdir
                if cache_dir.exists():
                    for f in cache_dir.glob("*"):
                        f.unlink()
            self._index = {}
            self._save_index()


# 全局缓存管理器实例
_cache_manager: CacheManager | None = None


def get_cache_manager() -> CacheManager:
    """获取缓存管理器单例"""
    global _cache_manager
    if _cache_manager is None:
        _cache_manager = CacheManager()
    return _cache_manager
