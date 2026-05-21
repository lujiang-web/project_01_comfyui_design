"""FFmpeg 视频合成器"""
import subprocess
from pathlib import Path
from typing import Optional

from ..utils.logging import get_logger

logger = get_logger(__name__)


def _get_ffmpeg_path() -> str:
    """获取 FFmpeg 路径"""
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:
        return "ffmpeg"


class FFmpegBuilder:
    """FFmpeg 视频合成器"""

    def __init__(self, ffmpeg_path: Optional[str] = None):
        self.ffmpeg_path = ffmpeg_path or _get_ffmpeg_path()

    def build(
        self,
        timeline_data: dict,
        renders_dir: Path,
        audio_dir: Path,
        output_path: Path,
    ) -> bool:
        """
        合成视频

        Args:
            timeline_data: timeline.json 内容
            renders_dir: 渲染图片目录
            audio_dir: 音频目录
            output_path: 输出 MP4 路径
        """
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        # 创建临时目录
        temp_dir = output_path.parent / ".temp_synth"
        temp_dir.mkdir(parents=True, exist_ok=True)

        try:
            # 为每个镜头创建视频片段
            clip_paths = []
            for i, item in enumerate(timeline_data["items"]):
                clip_path = temp_dir / f"clip_{i:03d}.mp4"
                success = self._create_clip(
                    item=item,
                    renders_dir=renders_dir,
                    audio_dir=audio_dir,
                    output_path=clip_path,
                )
                if not success:
                    logger.error("clip_creation_failed", shot_id=item.get("shot_id"))
                    return False
                clip_paths.append(clip_path)

            # 合并所有片段 - 使用相对路径
            concat_list = temp_dir / "concat.txt"
            with open(concat_list, "w", encoding="utf-8") as f:
                for clip_path in clip_paths:
                    # 使用相对路径
                    rel_path = clip_path.relative_to(temp_dir)
                    f.write(f"file '{rel_path}'\n")

            # 最终合并
            return self._merge_clips(concat_list, output_path, temp_dir)

        finally:
            # 清理临时文件
            import shutil
            if temp_dir.exists():
                shutil.rmtree(temp_dir, ignore_errors=True)

    def _create_clip(
        self,
        item: dict,
        renders_dir: Path,
        audio_dir: Path,
        output_path: Path,
    ) -> bool:
        """为单个镜头创建视频片段"""
        shot_id = item["shot_id"]
        duration = item["duration"]
        image_path = item.get("image_path")
        audio_path = item.get("audio_path")

        # 检查图片
        if not image_path or not Path(image_path).exists():
            logger.warning("image_not_found_skipping_clip", shot_id=shot_id)
            return False
        else:
            image_path = str(Path(image_path).resolve())

        # 计算帧数
        fps = 24
        frames = int(duration * fps)

        # 构建 FFmpeg 命令 - 简化版
        cmd = [
            self.ffmpeg_path,
            "-y",
            "-loop", "1",
            "-i", image_path,
            "-i", audio_path if audio_path and Path(audio_path).exists() else "null",
            "-filter_complex",
            f"[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps={fps}[v];[1:a]aresample=48000[a]",
            "-map", "[v]",
            "-map", "[a]",
            "-c:v", "libx264",
            "-c:a", "aac",
            "-b:a", "128k",
            "-pix_fmt", "yuv420p",
            "-t", str(duration),
            "-r", str(fps),
            str(output_path),
        ]

        # 如果没有音频
        if not audio_path or not Path(audio_path).exists():
            cmd = [
                self.ffmpeg_path,
                "-y",
                "-loop", "1",
                "-i", image_path,
                "-f", "lavfi",
                "-i", "anullsrc=r=48000:cl=stereo",
                "-filter_complex",
                f"[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps={fps}[v];[1:a]aresample=48000[a]",
                "-map", "[v]",
                "-map", "[a]",
                "-c:v", "libx264",
                "-c:a", "aac",
                "-t", str(duration),
                "-r", str(fps),
                str(output_path),
            ]

        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
            )
            if result.returncode != 0:
                logger.error("ffmpeg_error", shot_id=shot_id, error=result.stderr)
                return False
            return True
        except Exception as e:
            logger.error("ffmpeg_exception", shot_id=shot_id, error=str(e))
            return False

    def _create_placeholder_image(self, temp_dir: Path) -> str:
        """创建纯色占位图片"""
        placeholder = temp_dir / "placeholder.png"
        cmd = [
            self.ffmpeg_path,
            "-y",
            "-f", "lavfi",
            "-i", "color=c=gray:s=1080x1920:d=1",
            "-frames:v", "1",
            str(placeholder),
        ]
        try:
            subprocess.run(cmd, capture_output=True, check=True)
        except:
            pass
        return str(placeholder)

    def _merge_clips(self, concat_list: Path, output_path: Path, cwd: Path) -> bool:
        """合并所有视频片段"""
        cmd = [
            self.ffmpeg_path,
            "-y",
            "-f", "concat",
            "-safe", "0",
            "-i", str(concat_list.name),
            "-c", "copy",
            str(output_path.resolve()),
        ]

        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                cwd=str(cwd),
            )
            if result.returncode != 0:
                logger.error("merge_error", error=result.stderr)
                return False
            return True
        except Exception as e:
            logger.error("merge_exception", error=str(e))
            return False

    def add_subtitles(self, video_path: Path, subtitle_path: Path, output_path: Path) -> bool:
        """烧录字幕到视频"""
        cmd = [
            self.ffmpeg_path,
            "-y",
            "-i", str(video_path),
            "-vf", f"subtitles='{subtitle_path}'",
            str(output_path),
        ]

        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
            )
            return result.returncode == 0
        except Exception as e:
            logger.error("subtitle_burn_error", error=str(e))
            return False
