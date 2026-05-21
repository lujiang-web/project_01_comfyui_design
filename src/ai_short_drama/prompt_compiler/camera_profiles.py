"""Genre-specific Camera Profiles

Each genre has its own camera language profile that defines:
- Preferred shot types
- Movement patterns
- Framing tendencies
- Dramatic emphasis
"""

from typing import Dict, List

from ..models.storyboard import ShotType, CameraMovement


class CameraProfile:
    """Genre-specific camera language profiles"""

    def __init__(
        self,
        name: str,
        primary_shots: List[ShotType],
        dramatic_shots: List[ShotType],
        preferred_movements: List[CameraMovement],
        framing_tendency: str,
        emphasis: str,
    ):
        self.name = name
        self.primary_shots = primary_shots
        self.dramatic_shots = dramatic_shots
        self.preferred_movements = preferred_movements
        self.framing_tendency = framing_tendency
        self.emphasis = emphasis


# 奇幻冒险 - Fantasy Adventure
# Emphasis: Epic scale, dynamic movement, magical atmosphere
FANTASY_ADVENTURE_PROFILE = CameraProfile(
    name="fantasy_adventure",
    primary_shots=[ShotType.MEDIUM, ShotType.LONG, ShotType.CLOSE_UP],
    dramatic_shots=[ShotType.EXTREME_CLOSE_UP, ShotType.ESTABLISHING],
    preferred_movements=[
        CameraMovement.TRACKING,
        CameraMovement.DOLLY,
        CameraMovement.ZOOM_IN,
    ],
    framing_tendency="wide cinematic framing with character focus",
    emphasis="epic scale, magical atmosphere, dynamic movement",
)


# 古装悬疑 - Ancient Mystery
# Emphasis: Atmospheric tension, subtle movement, intimate reveals
ANCIENT_MYSTERY_PROFILE = CameraProfile(
    name="ancient_mystery",
    primary_shots=[ShotType.CLOSE_UP, ShotType.MEDIUM, ShotType.INSERT],
    dramatic_shots=[ShotType.EXTREME_CLOSE_UP, ShotType.POV],
    preferred_movements=[
        CameraMovement.PAN,
        CameraMovement.TILT,
        CameraMovement.STATIC,
    ],
    framing_tendency="intimate framing with atmospheric depth",
    emphasis="mystery atmosphere, subtle tension, dramatic reveal",
)


# 都市言情 - Modern Romance
# Emphasis: Soft, intimate, warm, lifestyle feel
MODERN_ROMANCE_PROFILE = CameraProfile(
    name="modern_romance",
    primary_shots=[ShotType.CLOSE_UP, ShotType.MEDIUM, ShotType.LONG],
    dramatic_shots=[ShotType.EXTREME_CLOSE_UP, ShotType.POV],
    preferred_movements=[
        CameraMovement.STATIC,
        CameraMovement.DOLLY,
        CameraMovement.ZOOM_IN,
    ],
    framing_tendency="romantic soft framing with bokeh",
    emphasis="intimate moments, warm atmosphere, emotional connection",
)


# 穿越复仇 - Time Travel Revenge
# Emphasis: Dramatic tension, high contrast, emotional intensity
TIME_TRAVEL_REVENGE_PROFILE = CameraProfile(
    name="time_travel_revenge",
    primary_shots=[ShotType.CLOSE_UP, ShotType.MEDIUM, ShotType.EXTREME_CLOSE_UP],
    dramatic_shots=[ShotType.EXTREME_CLOSE_UP, ShotType.LONG],
    preferred_movements=[
        CameraMovement.ZOOM_IN,
        CameraMovement.PAN,
        CameraMovement.STATIC,
    ],
    framing_tendency="dramatic framing with high contrast",
    emphasis="emotional intensity, dramatic tension, character depth",
)


# Genre to camera profile mapping
CAMERA_PROFILES: Dict[str, CameraProfile] = {
    "奇幻冒险": FANTASY_ADVENTURE_PROFILE,
    "古装悬疑": ANCIENT_MYSTERY_PROFILE,
    "都市言情": MODERN_ROMANCE_PROFILE,
    "穿越复仇": TIME_TRAVEL_REVENGE_PROFILE,
    "unknown": TIME_TRAVEL_REVENGE_PROFILE,  # fallback
}


def get_camera_profile(genre: str) -> CameraProfile:
    """Get the camera profile for a genre"""
    return CAMERA_PROFILES.get(genre, TIME_TRAVEL_REVENGE_PROFILE)


def get_genre_shot_preference(genre: str) -> str:
    """Get shot preference description for a genre"""
    profile = get_camera_profile(genre)
    return f"{profile.framing_tendency}, {profile.emphasis}"


def build_genre_camera_prompt(genre: str, shot_type: ShotType, movement: CameraMovement) -> str:
    """Build camera prompt tailored to genre conventions"""
    profile = get_camera_profile(genre)

    # Determine movement based on genre preference
    if movement == CameraMovement.STATIC and profile.preferred_movements[0] != CameraMovement.STATIC:
        # Override static with genre-preferred movement for more dynamism
        movement = profile.preferred_movements[0]

    from .camera_style import CameraStyle
    base_prompt = CameraStyle.build_camera_prompt(shot_type, movement)

    # Add genre-specific camera emphasis
    emphasis_parts = [base_prompt]
    if profile.emphasis:
        emphasis_parts.append(profile.emphasis)

    return ", ".join(emphasis_parts)
