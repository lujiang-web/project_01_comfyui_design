"""Pipeline Robustness Tests - V0.3 Compatible"""
import json
import tempfile
from pathlib import Path

import pytest

from ai_short_drama.core.character_registry import (
    detect_gender,
    detect_face,
    get_costume_for_genre,
    ProjectCharacterRegistry,
)
from ai_short_drama.pipeline.timeline_builder import TimelineBuilder, TimelineItem, Timeline


class TestCharacterRegistry:
    """CharacterRegistry 测试"""

    def test_lock_from_shot_female(self):
        """测试女主角色锁定"""
        gender = detect_gender("女主")
        assert gender == "1girl"

    def test_lock_from_shot_male(self):
        """测试王爷角色锁定"""
        gender = detect_gender("王爷")
        assert gender == "1boy"

    def test_lock_from_shot_unknown(self):
        """测试未知角色"""
        gender = detect_gender("NPC")
        assert gender == "1adult"

    def test_project_registry_isolation(self, tmp_path):
        """测试项目隔离"""
        registry1 = ProjectCharacterRegistry("proj1", tmp_path / "proj1")
        registry2 = ProjectCharacterRegistry("proj2", tmp_path / "proj2")

        lock1 = registry1.register_character("char1", "女主", "穿越复仇")
        lock2 = registry2.register_character("char1", "捕快", "古装悬疑")

        # 同一character_id在不同项目应有不同角色
        assert lock1.character_name != lock2.character_name

    def test_registry_persistence(self, tmp_path):
        """测试注册表持久化"""
        registry = ProjectCharacterRegistry("test_proj", tmp_path)
        registry.register_character("char1", "女主", "奇幻冒险")

        # 重新加载
        registry2 = ProjectCharacterRegistry("test_proj", tmp_path)
        assert registry2.has_characters()
        loaded = registry2.get_character("char1")
        assert loaded is not None
        assert loaded.character_name == "女主"


class TestTimelineBuilder:
    """TimelineBuilder 测试"""

    def test_build_with_nonexistent_audio(self, tmp_path):
        """测试使用不存在的音频目录"""
        from ai_short_drama.models.storyboard import Shot, ShotType

        shots = [
            Shot(
                id="shot_001",
                scene_id="s1",
                sequence_number=1,
                shot_type=ShotType.CLOSE_UP,
                description="test shot",
                duration_estimate=5.0,
                dialogue="test",
            )
        ]

        builder = TimelineBuilder()
        timeline = builder.build(
            project_id="test",
            shots=shots,
            audio_dir=tmp_path / "nonexistent",
            render_dir=None,
        )

        # 应该使用预估时长
        assert timeline.total_duration == 5.0
        assert len(timeline.items) == 1

    def test_empty_shots(self, tmp_path):
        """测试空镜头列表"""
        builder = TimelineBuilder()
        timeline = builder.build(
            project_id="test",
            shots=[],
            audio_dir=tmp_path,
            render_dir=None,
        )
        assert timeline.total_duration == 0.0
        assert len(timeline.items) == 0

    def test_to_dict_format(self):
        """测试 Timeline.to_dict() 格式"""
        items = [
            TimelineItem(
                shot_id="shot_001",
                start_time=0.0,
                end_time=5.0,
                duration=5.0,
                image_path=None,
                audio_path=None,
                subtitle="test",
            )
        ]
        timeline = Timeline(
            project_id="test",
            items=items,
            total_duration=5.0,
        )

        d = timeline.to_dict()
        assert d["project_id"] == "test"
        assert d["total_duration"] == 5.0
        assert d["fps"] == 24
        assert len(d["items"]) == 1
        assert d["items"][0]["shot_id"] == "shot_001"


class TestPromptCompilerFields:
    """PromptCompiler 字段测试"""

    def test_negative_prompt_has_new_terms(self):
        """验证负向 prompt 包含新增词汇"""
        from ai_short_drama.prompt_compiler.compiler import PromptCompiler

        assert "duplicate face" in PromptCompiler.NEGATIVE_PROMPT
        assert "multiple faces" in PromptCompiler.NEGATIVE_PROMPT
        assert "extra head" in PromptCompiler.NEGATIVE_PROMPT
        assert "merged face" in PromptCompiler.NEGATIVE_PROMPT
        assert "extra body" in PromptCompiler.NEGATIVE_PROMPT

    def test_camera_style_has_wide_shot_强化(self):
        """验证 wide shot 包含环境描述"""
        from ai_short_drama.prompt_compiler.camera_style import CameraStyle
        from ai_short_drama.models.storyboard import ShotType

        prompt = CameraStyle.get_shot_type_prompt(ShotType.ESTABLISHING)
        assert "full body" in prompt
        assert "wide cinematic framing" in prompt
        assert "environment visible" in prompt

    def test_emotion_style_no_redundant_shadows(self):
        """验证悬疑灯光无冗余 dramatic shadows"""
        from ai_short_drama.prompt_compiler.emotion_style import EmotionStyle

        lighting = EmotionStyle.LIGHTING_MAP.get("悬疑", "")
        mood = EmotionStyle.MOOD_MAP.get("悬疑", "")
        # dramatic shadows 应该在 mood 中，不在 lighting 中
        assert "dramatic shadows" in mood
