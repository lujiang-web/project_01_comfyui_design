"""项目存储管理器"""
import json
from datetime import datetime
from pathlib import Path
from typing import Optional

from ..models.project import Project, ProjectStatus
from ..models.script import Script
from ..models.storyboard import Storyboard
from ..config import get_config


class ProjectStore:
    """项目存储管理器 - 所有中间结果落盘"""

    def __init__(self, output_dir: Optional[Path] = None):
        config = get_config()
        self.output_dir = Path(output_dir or config.output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def _project_dir(self, project_id: str) -> Path:
        """获取项目目录"""
        project_dir = self.output_dir / project_id
        project_dir.mkdir(parents=True, exist_ok=True)
        return project_dir

    def create_project(self, name: str, genre: str = "unknown") -> Project:
        """创建新项目"""
        # 先创建临时project获取id
        temp_project = Project(name=name, genre=genre)
        project_dir = self._project_dir(temp_project.id)

        project = Project(
            id=temp_project.id,
            name=name,
            genre=genre,
            status=ProjectStatus.PENDING,
            output_dir=project_dir,
        )
        self.save_project(project)
        return project

    def save_project(self, project: Project):
        """保存项目状态"""
        project.updated_at = datetime.now()
        project_dir = self._project_dir(project.id)
        project_path = project_dir / "project_state.json"

        with open(project_path, "w", encoding="utf-8") as f:
            json.dump(project.model_dump(), f, indent=2, default=str, ensure_ascii=False)

    def load_project(self, project_id: str) -> Optional[Project]:
        """加载项目"""
        # 先尝试在输出目录查找
        for project_dir in self.output_dir.glob("*"):
            if project_dir.is_dir():
                project_path = project_dir / "project_state.json"
                if project_path.exists():
                    with open(project_path, "r", encoding="utf-8") as f:
                        data = json.load(f)
                        if data.get("id") == project_id or data.get("name") == project_id:
                            return Project(**data)

        # 尝试直接用名称查找
        project_dir = self.output_dir / project_id
        project_path = project_dir / "project_state.json"
        if project_path.exists():
            with open(project_path, "r", encoding="utf-8") as f:
                return Project(**json.load(f))

        return None

    def list_projects(self) -> list[Project]:
        """列出所有项目"""
        projects = []
        for project_dir in self.output_dir.glob("*"):
            if project_dir.is_dir():
                project_path = project_dir / "project_state.json"
                if project_path.exists():
                    with open(project_path, "r", encoding="utf-8") as f:
                        projects.append(Project(**json.load(f)))
        return sorted(projects, key=lambda p: p.created_at, reverse=True)

    def save_script(self, project: Project, script: Script):
        """保存剧本"""
        project_dir = self._project_dir(project.id)
        script_path = project_dir / "script.json"

        with open(script_path, "w", encoding="utf-8") as f:
            json.dump(script.model_dump(), f, indent=2, default=str, ensure_ascii=False)

        project.script_path = script_path
        self.save_project(project)

    def load_script(self, project: Project) -> Optional[Script]:
        """加载剧本"""
        if project.script_path and Path(project.script_path).exists():
            with open(project.script_path, "r", encoding="utf-8") as f:
                return Script(**json.load(f))
        return None

    def save_storyboard(self, project: Project, storyboard: Storyboard):
        """保存分镜表"""
        project_dir = self._project_dir(project.id)
        storyboard_path = project_dir / "storyboard.json"

        with open(storyboard_path, "w", encoding="utf-8") as f:
            json.dump(storyboard.model_dump(), f, indent=2, default=str, ensure_ascii=False)

        project.storyboard_path = storyboard_path
        self.save_project(project)

    def load_storyboard(self, project: Project) -> Optional[Storyboard]:
        """加载分镜表"""
        if project.storyboard_path and Path(project.storyboard_path).exists():
            with open(project.storyboard_path, "r", encoding="utf-8") as f:
                return Storyboard(**json.load(f))
        return None

    def save_prompts(self, project: Project, prompts: list):
        """保存Prompts"""
        project_dir = self._project_dir(project.id)
        prompts_path = project_dir / "prompts.json"

        with open(prompts_path, "w", encoding="utf-8") as f:
            json.dump([p.model_dump() if hasattr(p, 'model_dump') else p for p in prompts], f, indent=2, default=str, ensure_ascii=False)

        project.prompts_path = prompts_path
        self.save_project(project)

    def get_renders_dir(self, project: Project) -> Path:
        """获取渲染输出目录"""
        project_dir = self._project_dir(project.id)
        renders_dir = project_dir / "renders"
        renders_dir.mkdir(parents=True, exist_ok=True)
        return renders_dir

    def get_audio_dir(self, project: Project) -> Path:
        """获取音频输出目录"""
        project_dir = self._project_dir(project.id)
        audio_dir = project_dir / "audio"
        audio_dir.mkdir(parents=True, exist_ok=True)
        return audio_dir

    def save_timeline(self, project: Project, timeline):
        """保存时间轴"""
        project_dir = self._project_dir(project.id)
        timeline_path = project_dir / "timeline.json"

        # Timeline 对象转 dict
        timeline_data = timeline.to_dict() if hasattr(timeline, 'to_dict') else timeline

        with open(timeline_path, "w", encoding="utf-8") as f:
            json.dump(timeline_data, f, indent=2, ensure_ascii=False)

        project.timeline_path = timeline_path
        self.save_project(project)

    def finalize_output(self, project: Project, video_path: Path, subtitle_path: Path):
        """最终输出"""
        project.video_path = video_path
        project.subtitle_path = subtitle_path
        project.status = ProjectStatus.COMPLETED
        self.save_project(project)


# 全局项目存储实例
_project_store: ProjectStore | None = None


def get_project_store() -> ProjectStore:
    """获取项目存储单例"""
    global _project_store
    if _project_store is None:
        _project_store = ProjectStore()
    return _project_store
