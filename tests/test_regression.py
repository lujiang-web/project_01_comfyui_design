"""V0 Regression Test Suite"""
import json
import pytest
from pathlib import Path

from ai_short_drama.core.character_registry import (
    detect_gender,
    detect_face,
    get_costume_for_genre,
    ProjectCharacterRegistry,
)
from ai_short_drama.pipeline.timeline_builder import TimelineBuilder, TimelineItem, Timeline


class TestGenderDetection:
    """性别检测回归测试"""

    def test_female_keywords(self):
        """验证女性角色检测"""
        female_chars = ["女主", "女孩", "小姐", "公主", "仙女", "侠女"]
        for char in female_chars:
            assert detect_gender(char) == "1girl", f"Failed for {char}"

    def test_male_keywords(self):
        """验证男性角色检测"""
        male_chars = ["王爷", "男主", "捕快", "冒险者", "嫌疑人", "侦探"]
        for char in male_chars:
            assert detect_gender(char) == "1boy", f"Failed for {char}"

    def test_neutral_fallback(self):
        """验证未知角色返回中性"""
        unknown_chars = ["NPC", "外星人", "机器人"]
        for char in unknown_chars:
            assert detect_gender(char) == "1adult", f"Failed for {char}"

    def test_empty_name(self):
        """验证空名称返回中性"""
        assert detect_gender("") == "1adult"
        assert detect_gender(None) == "1adult"


class TestCostumeThemes:
    """服装主题回归测试"""

    def test_奇幻冒险_female(self):
        """奇幻冒险女性服装"""
        outfit = get_costume_for_genre("奇幻冒险", "1girl")
        assert "leather armor" in outfit or "fantasy" in outfit

    def test_奇幻冒险_male(self):
        """奇幻冒险男性服装"""
        outfit = get_costume_for_genre("奇幻冒险", "1boy")
        assert "armor" in outfit or "fantasy" in outfit

    def test_古装悬疑_female(self):
        """古装悬疑女性服装"""
        outfit = get_costume_for_genre("古装悬疑", "1girl")
        assert "hanfu" in outfit or "ancient chinese" in outfit

    def test_古装悬疑_male(self):
        """古装悬疑男性服装"""
        outfit = get_costume_for_genre("古装悬疑", "1boy")
        assert "hanfu" in outfit or "ancient chinese" in outfit

    def test_穿越复仇_female(self):
        """穿越复仇女性服装"""
        outfit = get_costume_for_genre("穿越复仇", "1girl")
        assert "hanfu" in outfit or "ancient" in outfit

    def test_都市言情_female(self):
        """都市言情女性服装"""
        outfit = get_costume_for_genre("都市言情", "1girl")
        assert "modern" in outfit or "dress" in outfit or "fashion" in outfit

    def test_unknown_genre_fallback(self):
        """未知题材回退到穿越复仇"""
        outfit = get_costume_for_genre("未知题材", "1girl")
        assert "hanfu" in outfit or "ancient" in outfit


class TestFaceDetection:
    """面部描述回归测试"""

    def test_female_face(self):
        """女性面部描述"""
        face = detect_face("1girl", "女主")
        assert "young woman" in face or "woman" in face

    def test_male_face(self):
        """男性面部描述"""
        face = detect_face("1boy", "王爷")
        assert "man" in face or "handsome" in face

    def test_neutral_face(self):
        """中性面部描述"""
        face = detect_face("1adult", "NPC")
        assert "neutral" in face


class TestProjectCharacterRegistry:
    """项目角色注册表回归测试"""

    def test_register_character(self, tmp_path):
        """验证角色注册"""
        registry = ProjectCharacterRegistry("test_project", tmp_path)
        lock = registry.register_character("char1", "女主", "奇幻冒险")

        assert lock.gender == "1girl"
        assert lock.character_name == "女主"
        assert lock.outfit is not None

    def test_character_isolation(self, tmp_path):
        """验证角色隔离 - 不同项目不同角色"""
        registry1 = ProjectCharacterRegistry("proj1", tmp_path / "proj1")
        registry2 = ProjectCharacterRegistry("proj2", tmp_path / "proj2")

        lock1 = registry1.register_character("char1", "女主", "奇幻冒险")
        lock2 = registry2.register_character("char1", "捕快", "古装悬疑")

        # 同一character_id在不同项目应有不同角色
        assert lock1.character_name != lock2.character_name
        assert lock1.gender != lock2.gender

    def test_persist_and_reload(self, tmp_path):
        """验证角色持久化和重新加载"""
        registry1 = ProjectCharacterRegistry("test_proj", tmp_path)
        registry1.register_character("char1", "女主", "奇幻冒险")

        # 重新创建实例应该能加载
        registry2 = ProjectCharacterRegistry("test_proj", tmp_path)
        assert registry2.has_characters()
        loaded = registry2.get_character("char1")
        assert loaded is not None
        assert loaded.character_name == "女主"


class TestTimelineBuilder:
    """时间轴构建器回归测试"""

    def test_build_with_shots(self, tmp_path):
        """验证带镜头的时间轴构建"""
        from ai_short_drama.models.storyboard import Shot, ShotType

        shots = [
            Shot(
                id="shot_001",
                scene_id="s1",
                sequence_number=1,
                shot_type=ShotType.CLOSE_UP,
                description="test",
                duration_estimate=5.0,
                dialogue="test",
            )
        ]

        builder = TimelineBuilder()
        timeline = builder.build(
            project_id="test",
            shots=shots,
            audio_dir=tmp_path / "audio",
            render_dir=None,
        )

        assert timeline.total_duration >= 5.0
        assert len(timeline.items) == 1
        assert timeline.items[0].shot_id == "shot_001"

    def test_empty_shots(self, tmp_path):
        """验证空镜头列表"""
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
        """验证Timeline.to_dict()格式"""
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


class TestNegativePrompt:
    """负向Prompt回归测试"""

    def test_has_required_terms(self):
        """验证负向Prompt包含必要词汇"""
        from ai_short_drama.prompt_compiler.compiler import PromptCompiler

        neg = PromptCompiler.NEGATIVE_PROMPT
        required = ["duplicate face", "multiple faces", "extra head", "merged face", "extra body"]
        for term in required:
            assert term in neg, f"Missing: {term}"


class TestCameraStyle:
    """镜头风格回归测试"""

    def test_wide_shot_has_environment(self):
        """验证Wide Shot包含环境描述"""
        from ai_short_drama.prompt_compiler.camera_style import CameraStyle
        from ai_short_drama.models.storyboard import ShotType

        prompt = CameraStyle.get_shot_type_prompt(ShotType.ESTABLISHING)
        assert "full body" in prompt
        assert "wide cinematic framing" in prompt


class TestEmotionStyle:
    """情绪风格回归测试"""

    def test_suspense_no_redundant_shadows(self):
        """验证悬疑灯光无冗余阴影"""
        from ai_short_drama.prompt_compiler.emotion_style import EmotionStyle

        lighting = EmotionStyle.LIGHTING_MAP.get("悬疑", "")
        mood = EmotionStyle.MOOD_MAP.get("悬疑", "")
        # dramatic shadows 应该在 mood 中，不在 lighting 中重复
        if "dramatic shadows" in lighting:
            assert lighting.count("dramatic shadows") <= 1


class TestProjectIsolation:
    """项目隔离回归测试 - 验证不同项目有不同角色和服装"""

    def test_different_genres_different_costumes(self, tmp_path):
        """不同题材应有不同服装"""
        reg_fantasy = ProjectCharacterRegistry("fantasy", tmp_path / "fantasy")
        reg_ancient = ProjectCharacterRegistry("ancient", tmp_path / "ancient")

        lock_fantasy = reg_fantasy.register_character("char1", "女主", "奇幻冒险")
        lock_ancient = reg_ancient.register_character("char1", "女主", "古装悬疑")

        # 同一角色名在不同题材应有不同服装
        assert lock_fantasy.outfit != lock_ancient.outfit
        # 奇幻冒险应该包含 fantasy/armor 相关
        assert any(kw in lock_fantasy.outfit.lower() for kw in ["armor", "fantasy", "cloak"])
        # 古装悬疑应该包含 hanfu 相关
        assert any(kw in lock_ancient.outfit.lower() for kw in ["hanfu", "ancient", "chinese"])

    def test_different_characters_same_project(self, tmp_path):
        """同一项目中不同角色应有不同性别和服装"""
        registry = ProjectCharacterRegistry("test_proj", tmp_path)

        lock1 = registry.register_character("char1", "女主", "奇幻冒险")
        lock2 = registry.register_character("char2", "冒险者", "奇幻冒险")

        # 不同角色应有不同性别
        assert lock1.gender != lock2.gender
        # 或者至少有不同的服装
        assert lock1.outfit != lock2.outfit or lock1.gender != lock2.gender


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
