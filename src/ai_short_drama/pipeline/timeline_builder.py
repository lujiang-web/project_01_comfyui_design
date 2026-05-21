"""时间轴构建器"""
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Optional

from ..models.storyboard import Shot
from ..config import get_config
from ..utils.logging import get_logger
from ..prompt_compiler.subtitle_formatter import SubtitleFormatter, format_subtitle

logger = get_logger(__name__)


@dataclass
class TimelineItem:
    """时间轴项"""
    shot_id: str
    start_time: float  # 秒
    end_time: float    # 秒
    duration: float     # 秒
    image_path: Optional[str] = None
    audio_path: Optional[str] = None
    subtitle: Optional[str] = None
    transition: str = "cut"  # cut, fade


@dataclass
class Timeline:
    """时间轴"""
    project_id: str
    items: list[TimelineItem]
    total_duration: float
    fps: int = 24
    resolution: tuple = (1080, 1920)

    def to_dict(self) -> dict:
        return {
            "project_id": self.project_id,
            "total_duration": self.total_duration,
            "fps": self.fps,
            "resolution": self.resolution,
            "items": [asdict(item) for item in self.items]
        }


class TimelineBuilder:
    """时间轴构建器"""

    def __init__(self, fps: int = 24, resolution: tuple = (1080, 1920)):
        self.fps = fps
        self.resolution = resolution

    def build(
        self,
        project_id: str,
        shots: list[Shot],
        audio_dir: Path,
        render_dir: Optional[Path] = None,
    ) -> Timeline:
        """
        构建时间轴

        Args:
            project_id: 项目ID
            shots: 分镜列表
            audio_dir: 音频目录
            render_dir: 渲染图片目录 (可选)
        """
        items = []
        current_time = 0.0

        for shot in shots:
            # 获取音频时长
            audio_path = audio_dir / f"{shot.id}.wav"
            audio_duration = self._get_audio_duration(audio_path)

            # 如果没有音频文件，使用预估时长
            if audio_duration <= 0:
                audio_duration = shot.duration_estimate or 5.0

            # 计算时间
            start_time = current_time
            end_time = current_time + audio_duration

            # 构建字幕
            subtitle = self._build_subtitle(shot)

            # 构建图片路径
            image_path = None
            if render_dir:
                # 尝试多种可能的文件名格式
                possible_paths = [
                    render_dir / f"{shot.id}.png",
                    render_dir / f"{shot.id}.jpg",
                    render_dir / f"{shot.id}_0001.png",
                ]
                # ComfyUI naming: shot_001_00001_.png (prefix_counter_.png)
                for p in render_dir.glob(f"{shot.id}_*_.png"):
                    possible_paths.append(p)
                for p in possible_paths:
                    if p.exists():
                        image_path = str(p)
                        break

            item = TimelineItem(
                shot_id=shot.id,
                start_time=start_time,
                end_time=end_time,
                duration=audio_duration,
                image_path=image_path,
                audio_path=str(audio_path) if audio_path.exists() else None,
                subtitle=subtitle,
                transition="cut",
            )

            items.append(item)
            current_time = end_time

        total_duration = current_time

        timeline = Timeline(
            project_id=project_id,
            items=items,
            total_duration=total_duration,
            fps=self.fps,
            resolution=self.resolution,
        )

        logger.info(
            "timeline_built",
            project_id=project_id,
            shot_count=len(items),
            total_duration=total_duration
        )

        return timeline

    def _get_audio_duration(self, audio_path: Path) -> float:
        """获取音频时长"""
        if not audio_path.exists():
            return 0.0

        try:
            import wave
            with wave.open(str(audio_path), 'rb') as wav:
                frames = wav.getnframes()
                rate = wav.getframerate()
                return frames / rate
        except:
            return 0.0

    def _build_subtitle(self, shot: Shot) -> Optional[str]:
        """构建字幕 - V1.2 使用 SubtitleFormatter 进行智能断句和换行"""
        # 构建原始字幕文本
        raw_text = ""

        if shot.character_name:
            raw_text += shot.character_name + " "

        dialogue = shot.dialogue or shot.narration
        if dialogue:
            raw_text += dialogue

        raw_text = raw_text.strip()
        if not raw_text:
            return None

        # V1.2: 使用 SubtitleFormatter 进行格式化
        # 估算时长（如果没音频，用 estimate）
        duration = shot.duration_estimate or 5.0

        try:
            formatter = SubtitleFormatter()
            formatted = formatter.format(
                text=raw_text,
                start_time=0.0,
                duration=duration,
                character_name=shot.character_name,
            )
            # 返回带换行的格式化文本用于显示
            return formatted.display_text
        except Exception:
            # Fallback to simple formatting
            return raw_text


def build_timeline(
    project_id: str,
    shots: list[Shot],
    audio_dir: Path,
    render_dir: Optional[Path] = None,
) -> Timeline:
    """构建时间轴"""
    config = get_config()
    builder = TimelineBuilder(
        fps=config.video.fps,
        resolution=tuple(config.video.resolution),
    )
    return builder.build(project_id, shots, audio_dir, render_dir)
