"""Genre-specific Style System

Each genre has its own cinematic style profile that defines:
- Visual aesthetic
- Color grading
- Mood atmosphere
- Lighting quality
- Texture emphasis
"""

from typing import Dict


class GenreStyle:
    """Genre-specific visual style presets"""

    # 奇幻冒险 - Fantasy Adventure
    FANTASY_ADVENTURE = (
        "cinematic still frame, epic fantasy aesthetic, magical atmosphere, "
        "rich textures, volumetric lighting, god rays, particle effects, "
        "mystical fog, dramatic fantasy lighting, warm golden highlights, "
        "cool shadow tones, high contrast, detailed costume textures"
    )

    # 古装悬疑 - Ancient Mystery
    ANCIENT_MYSTERY = (
        "cinematic still frame, ancient chinese aesthetic, traditional beauty, "
        "ink wash painting influence, elegant minimalism, atmospheric depth, "
        "subtle mist, lantern lighting, dramatic shadows, cool moonlight tones, "
        "desaturated palette, historical texture, refined composition"
    )

    # 都市言情 - Modern Romance
    MODERN_ROMANCE = (
        "cinematic still frame, modern aesthetic, soft natural lighting, "
        "warm tones, bokeh background, shallow depth of field, "
        "clean composition, contemporary fashion, lifestyle feeling, "
        "sunset golden hour, cozy atmosphere, romantic color grading"
    )

    # 穿越复仇 - Time Travel Revenge
    TIME_TRAVEL_REVENGE = (
        "cinematic still frame, dramatic period drama aesthetic, "
        "high contrast chiaroscuro lighting, emotional depth, "
        "rich costume details, palace atmosphere, tension and drama, "
        "cold vs warm lighting contrast, intense mood, "
        "cinematic color grading, storytelling composition"
    )


# Genre to style mapping
GENRE_STYLES: Dict[str, str] = {
    "奇幻冒险": GenreStyle.FANTASY_ADVENTURE,
    "古装悬疑": GenreStyle.ANCIENT_MYSTERY,
    "都市言情": GenreStyle.MODERN_ROMANCE,
    "穿越复仇": GenreStyle.TIME_TRAVEL_REVENGE,
    "unknown": GenreStyle.TIME_TRAVEL_REVENGE,  # fallback
}


def get_genre_style(genre: str) -> str:
    """Get the cinematic style for a genre"""
    return GENRE_STYLES.get(genre, GenreStyle.TIME_TRAVEL_REVENGE)


def get_all_genre_styles() -> Dict[str, str]:
    """Get all available genre styles"""
    return GENRE_STYLES.copy()
