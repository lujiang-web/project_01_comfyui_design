"""AI短剧生成工具 - 主入口"""
import sys
from pathlib import Path

# 添加 src 目录到 Python 路径
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from ai_short_drama.cli.app import app

if __name__ == "__main__":
    app()
