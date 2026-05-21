"""分镜管理器 - 剧本转分镜"""
from typing import List

from ..models.script import Script, Scene, Dialogue
from ..models.storyboard import Storyboard, Shot, ShotType, CameraMovement
from ..config import get_config
from ..utils.logging import get_logger

logger = get_logger(__name__)


class StoryboardManager:
    """分镜管理器"""

    def __init__(self):
        config = get_config()
        self.target_shots = config.video.shots  # 默认6个镜头
        self.target_duration = config.video.duration  # 默认30秒

    def create_storyboard(self, script: Script) -> Storyboard:
        """从剧本创建分镜表"""
        logger.info("creating_storyboard", script_title=script.title)

        shots: List[Shot] = []
        shot_id = 1

        # 收集所有场景
        for act in script.acts:
            for scene in act.scenes:
                scene_shots = self._scene_to_shots(scene, shot_id, act.id)
                shots.extend(scene_shots)
                shot_id += len(scene_shots)

        # 如果镜头数不足，补充镜头
        while len(shots) < self.target_shots:
            last_shot = shots[-1] if shots else None
            if last_shot:
                # 复制最后一个镜头作为延续
                new_shot = Shot(
                    id=f"shot_{shot_id:03d}",
                    scene_id=last_shot.scene_id,
                    sequence_number=shot_id,
                    shot_type=ShotType.CLOSE_UP,
                    camera_movement=CameraMovement.STATIC,
                    description=f"延续镜头: {last_shot.description}",
                    duration_estimate=5.0,
                    character_focus=last_shot.character_focus,
                    character_name=last_shot.character_name,
                    location=last_shot.location,
                    time_of_day=last_shot.time_of_day,
                    mood=last_shot.mood,
                    lighting=last_shot.lighting,
                )
                shots.append(new_shot)
                shot_id += 1
            else:
                break

        # 如果镜头数超过目标，合并一些镜头
        while len(shots) > self.target_shots and len(shots) > 1:
            # 合并最后两个镜头
            last = shots.pop()
            prev = shots[-1]
            prev.duration_estimate += last.duration_estimate
            prev.description = f"{prev.description}, {last.description}"

        # Patch2: 基于全局位置分配镜头类型
        total = len(shots)
        for i, shot in enumerate(shots):
            shots[i].shot_type = self._guess_shot_type(i + 1, total)

        # 计算总时长
        total_duration = sum(s.duration_estimate for s in shots)

        storyboard = Storyboard(
            project_id="",
            shots=shots,
            total_duration=total_duration,
            shot_count=len(shots),
        )

        logger.info(
            "storyboard_created",
            shot_count=len(shots),
            total_duration=total_duration
        )

        return storyboard

    def _scene_to_shots(self, scene: Scene, start_id: int, act_id: int) -> List[Shot]:
        """将场景转换为镜头列表"""
        shots: List[Shot] = []
        shot_id = start_id

        for dialogue in scene.dialogues:
            camera = self._guess_camera_movement(dialogue.emotion)
            mood = self._emotion_to_mood(dialogue.emotion)

            shot = Shot(
                id=f"shot_{shot_id:03d}",
                scene_id=scene.id,
                sequence_number=shot_id,
                shot_type=ShotType.MEDIUM,  # 临时值，会在 create_storyboard 中被覆盖
                camera_movement=camera,
                description=self._build_description(scene, dialogue),
                duration_estimate=5.0,
                character_focus=[dialogue.character_id],
                character_name=dialogue.character_name,
                location=scene.location,
                time_of_day=scene.time_of_day,
                mood=mood,
                lighting=self._time_to_lighting(scene.time_of_day),
                dialogue=dialogue.text,
            )
            shots.append(shot)
            shot_id += 1

        # 如果场景有旁白，添加旁白镜头
        if scene.narration:
            narration_shot = Shot(
                id=f"shot_{shot_id:03d}",
                scene_id=scene.id,
                sequence_number=shot_id,
                shot_type=ShotType.MEDIUM,
                camera_movement=CameraMovement.STATIC,
                description=f"旁白: {scene.narration}",
                duration_estimate=4.0,
                character_focus=[],
                location=scene.location,
                time_of_day=scene.time_of_day,
                mood="normal",
                lighting=self._time_to_lighting(scene.time_of_day),
                narration=scene.narration,
            )
            shots.append(narration_shot)
            shot_id += 1

        return shots

    def _guess_shot_type(self, index: int, total: int) -> ShotType:
        """猜测镜头类型 - Patch2: 固定配比 2 closeup, 2 medium, 1 wide, 1 reaction"""
        if total == 1:
            return ShotType.CLOSE_UP

        # Patch2: 固定配比 (index is 1-based: 1=first, total=last)
        # 分配: [closeup, medium, closeup, medium, wide, reaction]
        # 即: 2 closeup, 2 medium, 1 wide(establishing), 1 reaction(EXTREME_CLOSE_UP at end)
        shot_distribution = {
            6: [ShotType.CLOSE_UP, ShotType.MEDIUM, ShotType.CLOSE_UP, ShotType.MEDIUM, ShotType.ESTABLISHING, ShotType.EXTREME_CLOSE_UP],
            5: [ShotType.CLOSE_UP, ShotType.MEDIUM, ShotType.CLOSE_UP, ShotType.MEDIUM, ShotType.EXTREME_CLOSE_UP],
            4: [ShotType.CLOSE_UP, ShotType.MEDIUM, ShotType.MEDIUM, ShotType.CLOSE_UP],
            3: [ShotType.CLOSE_UP, ShotType.MEDIUM, ShotType.CLOSE_UP],
            2: [ShotType.CLOSE_UP, ShotType.MEDIUM],
        }

        if total <= 6:
            # Convert 1-based index to 0-based
            return shot_distribution.get(total, [ShotType.MEDIUM] * total)[index - 1]

        # 超过6个镜头时的回退方案 (1-based index)
        if index == 1:
            return ShotType.ESTABLISHING
        elif index == total:
            return ShotType.EXTREME_CLOSE_UP
        elif index % 3 == 2:
            return ShotType.MEDIUM
        else:
            return ShotType.CLOSE_UP

    def _guess_camera_movement(self, emotion: str) -> CameraMovement:
        """根据情绪猜测镜头运动"""
        emotion_lower = emotion.lower()
        if "angry" in emotion_lower or "determined" in emotion_lower:
            return CameraMovement.ZOOM_IN
        elif "sad" in emotion_lower or "melancholic" in emotion_lower:
            return CameraMovement.ZOOM_OUT
        elif "confused" in emotion_lower or "shocked" in emotion_lower:
            return CameraMovement.PAN
        else:
            return CameraMovement.STATIC

    def _emotion_to_mood(self, emotion: str) -> str:
        """情绪转氛围"""
        emotion_lower = emotion.lower()
        if "angry" in emotion_lower:
            return "紧张"
        elif "sad" in emotion_lower or "melancholic" in emotion_lower:
            return "悲伤"
        elif "happy" in emotion_lower or "joy" in emotion_lower:
            return "温馨"
        elif "confused" in emotion_lower or "shocked" in emotion_lower:
            return "悬疑"
        elif "determined" in emotion_lower:
            return "紧张"
        elif "curious" in emotion_lower:
            return "悬疑"
        else:
            return "normal"

    def _time_to_lighting(self, time_of_day: str) -> str:
        """时间转灯光"""
        if "夜" in time_of_day or "晚" in time_of_day:
            return "冷光"
        elif "黎明" in time_of_day or "黄昏" in time_of_day:
            return "暖光"
        else:
            return "自然光"

    def _build_description(self, scene: Scene, dialogue: Dialogue) -> str:
        """构建镜头描述"""
        return f"{scene.title} - {dialogue.character_name}: {dialogue.text[:20]}..."


def create_storyboard_manager() -> StoryboardManager:
    """创建分镜管理器"""
    return StoryboardManager()
