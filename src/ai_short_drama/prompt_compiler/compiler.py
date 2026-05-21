"""Prompt 编译器"""
from pathlib import Path

from ..utils.logging import get_logger
from ..models.storyboard import Shot
from ..models.prompt import CompiledPrompt, PromptMetadata
from .base_style import get_style
from .camera_style import build_camera_prompt
from .emotion_style import build_emotion_prompt
from .character_injector import build_character_prompt, build_location_prompt
from .dialogue_converter import convert_shot
from .genre_styles import get_genre_style
from .camera_profiles import build_genre_camera_prompt, get_genre_shot_preference
from .emotion_profiles import build_full_emotion_prompt, get_emotion_profile
from .environment_profiles import build_environment_prompt, build_location_detail_prompt
from ..core.character_registry import (
    ProjectCharacterRegistry,
    create_project_registry,
    CharacterLock,
    get_costume_for_genre,
)


class PromptCompiler:
    """Prompt 编译器 - 组合各部分生成最终 prompt"""

    # V1.3.4: Expanded neck/body + hand-safe anatomy negatives
    NEGATIVE_PROMPT = (
        "low quality, blurry, deformed, bad anatomy, bad hands, extra fingers, watermark, text, logo, "
        "jpeg artifacts, worst quality, low resolution, duplicate face, multiple faces, extra head, "
        "merged face, extra body, long neck, thin neck, distorted neck, elongated neck, bad proportions, "
        "deformed fingers, malformed hands, poorly drawn hands, fused fingers, missing fingers, extra digits, "
        "twisted fingers, broken fingers, disfigured, mutated limbs, "
        "long torso, short legs, elongated body, disproportionate body, wrong hand shape, "
        "floating lantern, hovering lantern, lantern in midair, lantern floating, "
        "fingers gripping, finger overlap, hand gesture, raised hand, arm raised"
    )

    def __init__(self, style: str = "cinematic", version: str = "v0_keyframe_quality"):
        self.style = style
        self.version = version
        self.base_style = get_style(style)
        self._registry: ProjectCharacterRegistry | None = None
        self._project_id: str | None = None
        self._genre: str = "穿越复仇"

    def set_project(self, project_id: str, output_dir: Path, genre: str = "穿越复仇"):
        """设置项目上下文"""
        self._project_id = project_id
        self._genre = genre
        self._registry = create_project_registry(project_id, output_dir)

    def compile(self, shot: Shot) -> CompiledPrompt:
        """编译单个镜头的 prompt"""
        if not self._registry:
            raise RuntimeError("PromptCompiler.set_project() must be called before compile()")

        # 获取角色锁定 - 每个角色独立注册，不复用主角色
        character_id = shot.character_focus[0] if shot.character_focus else f"char_{shot.sequence_number}"
        char_lock = self._registry.get_or_create_for_shot(
            character_id=character_id,
            character_name=shot.character_name or "",
            genre=self._genre,
        )

        # 1. 角色描述 (不含 seed - seed 用于 KSampler，不进 prompt 文本)
        character_prompt = build_character_prompt_with_lock(char_lock, include_seed=False)

        # 2. V1.2 Environment Profiles - 详细的场景环境
        environment_prompt = build_environment_prompt(self._genre, shot.location, shot.time_of_day)
        location_detail = build_location_detail_prompt(self._genre, shot.location, shot.time_of_day)

        # 3. Genre-specific 镜头语言
        camera_prompt = build_genre_camera_prompt(self._genre, shot.shot_type, shot.camera_movement)

        # 4. Genre-specific 风格
        genre_style = get_genre_style(self._genre)

        # 5. V1.2 Emotion Profiles - 情绪驱动的灯光/色彩/构图
        emotion_prompt = build_full_emotion_prompt(shot.mood)
        emotion_profile = get_emotion_profile(shot.mood)

        # 6. 视觉动作描述 (替换对话)
        visual_desc = convert_shot(shot)

        # 7. V1.3.1 Prompt Conflict Resolution - emotion is authoritative
        genre_style, environment_prompt = resolve_conflicts(
            genre_style, environment_prompt, emotion_profile, shot.time_of_day
        )

        # 8. 组合主 prompt - Genre style first, then environment, character, camera, emotion
        parts = [
            genre_style,
            environment_prompt,
            character_prompt,
            camera_prompt,
            emotion_prompt,
        ]

        if visual_desc:
            parts.append(visual_desc)

        main_prompt = ", ".join(filter(None, parts))

        # V1.3.4: Lantern grounding — if lanterns present, anchor to surfaces
        main_prompt = _ground_lanterns(main_prompt)

        # V1.3.4: Hand-safe — constrain hand gestures to simple neutral placements
        main_prompt = _apply_hand_safe(main_prompt)

        # V1.3.4: Neck/body proportion positive reinforcement
        main_prompt = _apply_proportion_guard(main_prompt)

        # 构建 metadata
        metadata = PromptMetadata(
            version=self.version,
            style=self.style,
            renderer="comfy",
        )

        return CompiledPrompt(
            shot_id=shot.id,
            metadata=metadata,
            main_prompt=main_prompt,
            negative_prompt=self.NEGATIVE_PROMPT,
            character_prompt=character_prompt,
            environment_prompt=environment_prompt,
            style_prompt=genre_style,
            camera_prompt=camera_prompt,
            gender_lock=char_lock.gender,
            face_lock=char_lock.face,
            outfit_lock=char_lock.outfit,
            character_seed=char_lock.seed,
        )

    def compile_batch(self, shots: list[Shot]) -> list[CompiledPrompt]:
        """批量编译"""
        return [self.compile(shot) for shot in shots]


# Conflict detection for Prompt Consistency Audit (Task 3)
_logger = get_logger(__name__)

WARM_TERMS = {"warm", "golden", "amber", "sunlight", "sunbeams", "candlelight", "firelight", "warm golden", "warm glow", "warm bokeh", "candles", "lantern glow", "warm interior"}
COOL_TERMS = {"cool", "cold", "blue", "moonlight", "ethereal", "cold moonlight", "cold blue", "teal", "ice", "frost", "lantern glow"}
BRIGHT_TERMS = {"bright", "daylight", "sunny", "harsh daylight", "golden hour", "dappled light", "soft light", "natural light", "bokeh", "volumetric sunbeams", "daytime"}
DARK_TERMS = {"dark", "shadow", "night", "dim", "chiaroscuro", "deep shadow", "strong shadows", "harsh contrast", "clear shadows", "moonlight", "night scene"}


def _strip_conflicting_terms(text: str, remove_terms: set[str]) -> tuple[str, list[str]]:
    """Remove specific terms from text. Returns (cleaned_text, removed_terms)."""
    text_lower = text.lower()
    removed = []
    cleaned_parts = []
    for part in text.split(","):
        part_stripped = part.strip().lower()
        # Check if this part contains any term to remove
        term_found = False
        for term in remove_terms:
            if term in part_stripped:
                removed.append(part.strip())
                term_found = True
                break
        if not term_found:
            cleaned_parts.append(part)
    return ", ".join(cleaned_parts), removed


def resolve_conflicts(
    genre_style: str,
    environment_prompt: str,
    emotion_profile: "EmotionProfile",  # noqa: F821
    time_of_day: str,
) -> tuple[str, str]:
    """Resolve warm/cool and brightness conflicts between genre_style and environment.

    Emotion profile light_color_temp is authoritative.
    Emotion profile saturation is authoritative for brightness conflicts.
    Time-of-day from environment is authoritative.
    """
    emotion_temp = emotion_profile.light_color_temp.lower() if emotion_profile.light_color_temp else "neutral"
    emotion_saturation = emotion_profile.saturation.lower() if emotion_profile.saturation else "natural"

    removed_gs, removed_env = [], []

    # 1. Lighting temperature: emotion is authoritative
    if emotion_temp == "cool":
        # Remove warm terms from both genre_style and environment
        gs_clean, r_gs = _strip_conflicting_terms(genre_style, WARM_TERMS)
        env_clean, r_env = _strip_conflicting_terms(environment_prompt, WARM_TERMS)
        removed_gs.extend(r_gs)
        removed_env.extend(r_env)
        genre_style = gs_clean
        environment_prompt = env_clean
    elif emotion_temp == "warm":
        # Remove cool terms from both genre_style and environment
        gs_clean, r_gs = _strip_conflicting_terms(genre_style, COOL_TERMS)
        env_clean, r_env = _strip_conflicting_terms(environment_prompt, COOL_TERMS)
        removed_gs.extend(r_gs)
        removed_env.extend(r_env)
        genre_style = gs_clean
        environment_prompt = env_clean

    # 2. Brightness: emotion saturation is authoritative for conflicting brightness terms
    if emotion_saturation in ("desaturated", "muted"):
        # Remove bright terms from both
        gs_clean, r_gs = _strip_conflicting_terms(genre_style, BRIGHT_TERMS)
        env_clean, r_env = _strip_conflicting_terms(environment_prompt, BRIGHT_TERMS)
        removed_gs.extend(r_gs)
        removed_env.extend(r_env)
        genre_style = gs_clean
        environment_prompt = env_clean
    elif emotion_saturation in ("high", "vibrant"):
        # Remove dark terms from both
        gs_clean, r_gs = _strip_conflicting_terms(genre_style, DARK_TERMS)
        env_clean, r_env = _strip_conflicting_terms(environment_prompt, DARK_TERMS)
        removed_gs.extend(r_gs)
        removed_env.extend(r_env)
        genre_style = gs_clean
        environment_prompt = env_clean

    # 3. Time-of-day conflicts: if night/moonlight present, remove daytime terms
    env_lower = environment_prompt.lower()
    has_night = any(t in env_lower for t in ["night", "moonlight", "evening"])
    has_day = any(t in env_lower for t in ["daylight", "daytime", "sunny", "bright daylight"])
    if has_night and has_day:
        gs_clean, r_gs = _strip_conflicting_terms(genre_style, BRIGHT_TERMS)
        env_clean, r_env = _strip_conflicting_terms(environment_prompt, BRIGHT_TERMS)
        removed_gs.extend(r_gs)
        removed_env.extend(r_env)
        genre_style = gs_clean
        environment_prompt = env_clean

    # 4. Night scene + warm conflict: moonlight presence strips warm lighting terms
    # (environment profiles may have warm+cool mixed; night overrides neutral emotion)
    env_lower = environment_prompt.lower()
    if has_night and emotion_temp == "neutral":
        # Night scene with neutral emotion: moonlight dominates, strip warm
        gs_clean, r_gs = _strip_conflicting_terms(genre_style, WARM_TERMS)
        env_clean, r_env = _strip_conflicting_terms(environment_prompt, WARM_TERMS)
        removed_gs.extend(r_gs)
        removed_env.extend(r_env)
        genre_style = gs_clean
        environment_prompt = env_clean

    if removed_gs or removed_env:
        _logger.info(
            "prompt_conflicts_resolved",
            removed_genre_style=removed_gs,
            removed_environment=removed_env,
        )

    return genre_style, environment_prompt


# V1.3.4: Prompt stabilization helpers

def _ground_lanterns(prompt: str) -> str:
    """If lanterns appear in prompt, add grounding constraints to prevent floating."""
    lantern_terms = {"lantern", "lantern-lit", "lantern lighting", "red lanterns", "hanging lantern"}
    if any(term in prompt.lower() for term in lantern_terms):
        # Anchor lanterns to surfaces — do NOT say "floating" or "hovering"
        grounding = "lantern mounted on wall, lantern hanging from beam, lantern on stone post, lantern grounded"
        prompt = f"{prompt}, {grounding}"
    return prompt


def _apply_hand_safe(prompt: str) -> str:
    """Replace complex hand gesture descriptions with safe neutral hand placements.

    Prevents: raised hands, gripping, holding objects, finger details.
    Uses: hands at sides, hands clasped loosely in front (no grip).
    """
    prompt_lower = prompt.lower()

    # Complex hand gestures that risk畸形
    complex_hand_terms = [
        "hand raised", "hand forward", "arm raised", "arms raised",
        "holding ", "gripping", "clutching", "grasping",
        "fingers spread", "finger pointing", "reaching hand",
        "hand to", "hands clasped", "cupped hands",
        "holding lantern", "holding scroll", "holding sword",
        "single hand", "one hand",
    ]
    has_complex = any(term in prompt_lower for term in complex_hand_terms)

    if has_complex:
        # Replace with safe neutral: hands loosely at sides or loosely clasped
        safe_hand = "hands loosely at sides, arms relaxed, neutral hand placement, fingers relaxed, normal hand shape, natural hand posture"
        prompt = f"{prompt}, {safe_hand}"
    else:
        # Add gentle reinforcement for already-simple hand placement
        reinforcement = "natural hand placement, normal hand anatomy, relaxed arms"
        prompt = f"{prompt}, {reinforcement}"

    return prompt


def _apply_proportion_guard(prompt: str) -> str:
    """Add positive proportion guards to resist long-neck / bad-proportion artifacts."""
    guards = [
        "proper neck length",
        "normal neck proportions",
        "correct head-to-body ratio",
        "natural body proportions",
        "balanced figure",
    ]
    return f"{prompt}, {', '.join(guards)}"


def build_character_prompt_with_lock(char_lock: CharacterLock, include_seed: bool = False) -> str:
    """使用锁定的角色信息构建角色 prompt

    Args:
        char_lock: 角色锁定数据
        include_seed: 是否包含 character_seed (用于面部一致性)
    """
    parts = []

    if char_lock:
        parts.append(char_lock.gender)
        parts.append(char_lock.outfit)
        if char_lock.hair:
            parts.append(char_lock.hair)
        # Include character seed for face consistency across shots
        if include_seed and char_lock.seed:
            parts.append(f"seed: {char_lock.seed}")
    else:
        parts.append("1adult")

    return ", ".join(parts)


def create_compiler(style: str = "cinematic") -> PromptCompiler:
    """创建编译器"""
    return PromptCompiler(style=style)
