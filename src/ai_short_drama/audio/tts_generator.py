"""TTS 语音合成器 - Edge TTS"""
import asyncio
import uuid
from pathlib import Path
from typing import Optional

from ..config import get_config
from ..utils.logging import get_logger

logger = get_logger(__name__)


class TTSGenerator:
    """Edge TTS 语音合成器"""

    def __init__(self, voice: str = "zh-CN-XiaoxiaoNeural"):
        config = get_config()
        self.voice = voice or config.tts.voice
        self.rate = config.tts.rate
        self.volume = config.tts.volume

    async def generate_speech(
        self,
        text: str,
        output_path: Path,
    ) -> tuple[Path, float]:
        """
        生成语音文件

        Returns:
            (output_path, duration_seconds)
        """
        if not text:
            # 空文本生成静音
            return self._generate_silence(output_path, 1.0)

        try:
            import edge_tts

            communicate = edge_tts.Communicate(
                text,
                voice=self.voice,
                rate=self.rate,
                volume=self.volume,
            )

            await communicate.save(str(output_path))

            # 获取时长
            duration = await self._get_duration(output_path)

            logger.info("tts_generated", path=str(output_path), duration=duration)
            return output_path, duration

        except Exception as e:
            logger.warning("tts_failed_using_silence", error=str(e))
            # TTS 失败时生成静音
            return self._generate_silence(output_path, 3.0)

    def _generate_silence(self, output_path: Path, duration: float) -> tuple[Path, float]:
        """生成静音 wav"""
        try:
            import wave

            output_path.parent.mkdir(parents=True, exist_ok=True)

            with wave.open(str(output_path), 'wb') as wav_file:
                wav_file.setnchannels(1)  # mono
                wav_file.setsampwidth(2)  # 16-bit
                wav_file.setframerate(24000)
                # 写入静音数据
                num_frames = int(24000 * duration)
                wav_file.writeframes(b'\x00\x00' * num_frames)

            logger.info("silence_generated", path=str(output_path), duration=duration)
            return output_path, duration

        except Exception as e:
            logger.error("silence_generation_failed", error=str(e))
            return output_path, duration

    async def _get_duration(self, audio_path: Path) -> float:
        """获取音频时长"""
        try:
            import edge_tts
            duration_text = await edge_tts.AudioHelper.get_duration(str(audio_path))
            # 格式: 00:00:03.500
            parts = duration_text.split(':')
            hours = int(parts[0])
            minutes = int(parts[1])
            seconds = float(parts[2])
            return hours * 3600 + minutes * 60 + seconds
        except:
            # 估算: 每字符约0.3秒
            return 3.0


async def generate_tts_for_shot(
    shot_id: str,
    text: str,
    output_dir: Path,
) -> tuple[Path, float]:
    """为单个 shot 生成 TTS"""
    generator = TTSGenerator()

    output_path = output_dir / f"{shot_id}.wav"
    return await generator.generate_speech(text, output_path)


async def main():
    """测试 TTS"""
    import tempfile

    generator = TTSGenerator()

    # 测试正常生成
    with tempfile.TemporaryDirectory() as tmpdir:
        output_path = Path(tmpdir) / "test.wav"
        path, duration = await generator.generate_speech("你好世界", output_path)
        print(f"Generated: {path}, Duration: {duration}s")

    # 测试静音 fallback
    with tempfile.TemporaryDirectory() as tmpdir:
        output_path = Path(tmpdir) / "silence.wav"
        path, duration = await generator.generate_speech("", output_path)
        print(f"Silence: {path}, Duration: {duration}s")


if __name__ == "__main__":
    asyncio.run(main())
