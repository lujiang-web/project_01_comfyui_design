"""Prompt 编译器模块"""
from .base_style import get_style, STYLE_PRESETS
from .camera_style import build_camera_prompt
from .emotion_style import build_emotion_prompt
from .character_injector import build_character_prompt, build_location_prompt
from .genre_styles import get_genre_style, get_all_genre_styles, GENRE_STYLES
from .camera_profiles import get_camera_profile, get_genre_shot_preference, build_genre_camera_prompt
from .compiler import PromptCompiler, create_compiler, build_character_prompt_with_lock
from .emotion_profiles import (
    get_emotion_profile,
    build_emotion_lighting_prompt,
    build_emotion_framing_prompt,
    build_emotion_composition_prompt,
    build_emotion_color_prompt,
    build_full_emotion_prompt,
    EMOTION_PROFILES,
)
from .environment_profiles import (
    get_environment_profile,
    build_environment_prompt,
    build_location_detail_prompt,
)
from .subtitle_formatter import (
    SubtitleFormatter,
    FormattedSubtitle,
    format_subtitle,
    polish_timing,
    format_for_srt,
)
from .bgm_profiles import (
    get_bgm_profile,
    build_bgm_descriptor,
    get_bgm_instrumentation_tags,
)

__all__ = [
    "get_style",
    "STYLE_PRESETS",
    "build_camera_prompt",
    "build_emotion_prompt",
    "build_character_prompt",
    "build_location_prompt",
    "get_genre_style",
    "get_all_genre_styles",
    "GENRE_STYLES",
    "get_camera_profile",
    "get_genre_shot_preference",
    "build_genre_camera_prompt",
    "PromptCompiler",
    "create_compiler",
    "build_character_prompt_with_lock",
    # V1.2 Emotion Profiles
    "get_emotion_profile",
    "build_emotion_lighting_prompt",
    "build_emotion_framing_prompt",
    "build_emotion_composition_prompt",
    "build_emotion_color_prompt",
    "build_full_emotion_prompt",
    "EMOTION_PROFILES",
    # V1.2 Environment Profiles
    "get_environment_profile",
    "build_environment_prompt",
    "build_location_detail_prompt",
    # V1.2 Subtitle Formatter
    "SubtitleFormatter",
    "FormattedSubtitle",
    "format_subtitle",
    "polish_timing",
    "format_for_srt",
    # V1.2 BGM Profiles
    "get_bgm_profile",
    "build_bgm_descriptor",
    "get_bgm_instrumentation_tags",
]
