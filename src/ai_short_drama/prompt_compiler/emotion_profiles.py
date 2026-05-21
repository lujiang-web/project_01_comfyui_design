"""Emotion Profiles - V1.2

Emotion-aware rendering control for:
- lighting
- framing
- composition
- color grading
"""
from typing import Dict, List
from dataclasses import dataclass


@dataclass
class EmotionProfile:
    """Complete emotion rendering profile"""
    name: str

    # Lighting
    primary_lighting: str
    secondary_lighting: str
    lighting_contrast: str
    light_color_temp: str  # warm, cool, neutral

    # Framing
    shot_preference: List[str]  # preferred shot types
    focal_length: str  # wide, normal, telephoto
    depth_of_field: str  # shallow, deep, selective
    focus_point: str  # eyes, face, full body

    # Composition
    rule_of_thirds: bool
    headroom: str  # tight, normal, generous
    looking_space: str  # left, right, center
    framing_style: str  # intimate, heroic, claustrophobic, epic

    # Color
    color_palette: str
    saturation: str  # high, natural, desaturated
    color_grade: str  # teal orange, warm amber, cold blue, etc.

    # Mood/Atmosphere
    atmosphere_keywords: List[str]
    tension_level: str  # low, medium, high

    def build_lighting_prompt(self) -> str:
        parts = [self.primary_lighting]
        if self.secondary_lighting:
            parts.append(self.secondary_lighting)
        parts.append(self.lighting_contrast)
        parts.append(self.light_color_temp)
        return ", ".join(parts)

    def build_framing_prompt(self) -> str:
        parts = []
        for shot in self.shot_preference[:2]:
            parts.append(shot)
        parts.append(self.depth_of_field)
        parts.append(self.focus_point)
        parts.append(self.framing_style)
        return ", ".join(parts)

    def build_composition_prompt(self) -> str:
        parts = []
        if self.rule_of_thirds:
            parts.append("rule of thirds composition")
        parts.append(f"headroom: {self.headroom}")
        parts.append(f"looking space: {self.looking_space}")
        return ", ".join(parts)

    def build_color_prompt(self) -> str:
        parts = [self.color_palette, self.saturation, self.color_grade]
        return ", ".join(parts)

    def build_atmosphere_prompt(self) -> str:
        return ", ".join(self.atmosphere_keywords)


# Emotion Profiles
EMOTION_PROFILES: Dict[str, EmotionProfile] = {
    "紧张": EmotionProfile(
        name="tension",
        primary_lighting="hard directional light",
        secondary_lighting="practical light source",
        lighting_contrast="high contrast",
        light_color_temp="cool",
        shot_preference=["close-up shot", "medium shot", "extreme close-up"],
        focal_length="telephoto",
        depth_of_field="shallow",
        focus_point="face, eyes",
        rule_of_thirds=True,
        headroom="tight",
        looking_space="left",
        framing_style="intimate, claustrophobic",
        color_palette="desaturated with red accents",
        saturation="desaturated",
        color_grade="teal orange",
        atmosphere_keywords=["tense atmosphere", "suspenseful", "urgency", "on edge"],
        tension_level="high",
    ),

    "悬疑": EmotionProfile(
        name="mystery",
        primary_lighting="low key lighting",
        secondary_lighting="single light source",
        lighting_contrast="high contrast",
        light_color_temp="cool",
        shot_preference=["close-up shot", "medium shot", "insert"],
        focal_length="normal",
        depth_of_field="selective",
        focus_point="shadowed face",
        rule_of_thirds=True,
        headroom="normal",
        looking_space="right",
        framing_style="intimate, mysterious",
        color_palette="dark blue-grey, muted tones",
        saturation="desaturated",
        color_grade="cold blue grade",
        atmosphere_keywords=["mystery atmosphere", "eerie", "unknown", "dark shadows"],
        tension_level="medium",
    ),

    "浪漫": EmotionProfile(
        name="romance",
        primary_lighting="soft diffused light",
        secondary_lighting="warm fill light",
        lighting_contrast="low contrast",
        light_color_temp="warm",
        shot_preference=["close-up shot", "medium shot", "medium close-up"],
        focal_length="normal to short telephoto",
        depth_of_field="shallow, bokeh",
        focus_point="eyes, face",
        rule_of_thirds=True,
        headroom="generous",
        looking_space="each other",
        framing_style="romantic, soft framing",
        color_palette="warm pink, golden tones",
        saturation="soft, dreamy",
        color_grade="warm amber grade",
        atmosphere_keywords=["romantic atmosphere", "intimate", "emotional connection", "soft mood"],
        tension_level="low",
    ),

    "温馨": EmotionProfile(
        name="warm",
        primary_lighting="warm golden hour light",
        secondary_lighting="soft fill",
        lighting_contrast="soft contrast",
        light_color_temp="warm",
        shot_preference=["medium shot", "medium close-up", "wide shot"],
        focal_length="normal",
        depth_of_field="medium depth",
        focus_point="face, upper body",
        rule_of_thirds=True,
        headroom="normal",
        looking_space="center or left",
        framing_style="cozy, comfortable",
        color_palette="golden hour, warm orange tones",
        saturation="natural to warm",
        color_grade="warm golden grade",
        atmosphere_keywords=["warm atmosphere", "cozy", "comfortable", "homey feeling"],
        tension_level="low",
    ),

    "悲伤": EmotionProfile(
        name="sadness",
        primary_lighting="overcast, flat light",
        secondary_lighting="weak fill",
        lighting_contrast="low contrast",
        light_color_temp="cool",
        shot_preference=["medium shot", "medium close-up", "close-up"],
        focal_length="normal",
        depth_of_field="medium",
        focus_point="eyes, face",
        rule_of_thirds=False,
        headroom="generous",
        looking_space="right, away from camera",
        framing_style="defeated, isolated",
        color_palette="blue-grey, desaturated",
        saturation="desaturated, muted",
        color_grade="cold desaturated grade",
        atmosphere_keywords=["melancholic", "somber", "sorrowful", "heavy atmosphere"],
        tension_level="low",
    ),

    "愤怒": EmotionProfile(
        name="anger",
        primary_lighting="harsh directional light",
        secondary_lighting="practical red accent",
        lighting_contrast="very high contrast",
        light_color_temp="neutral to warm",
        shot_preference=["close-up shot", "extreme close-up", "medium shot"],
        focal_length="wide to normal",
        depth_of_field="shallow to medium",
        focus_point="eyes, face, hands",
        rule_of_thirds=True,
        headroom="tight",
        looking_space="left, toward subject",
        framing_style="confrontational, intense",
        color_palette="red accents, dark shadows",
        saturation="high in highlights",
        color_grade="high contrast orange teal",
        atmosphere_keywords=["angry atmosphere", "confrontational", "intense", "hostile"],
        tension_level="high",
    ),

    "normal": EmotionProfile(
        name="neutral",
        primary_lighting="natural ambient light",
        secondary_lighting="soft fill",
        lighting_contrast="natural contrast",
        light_color_temp="neutral",
        shot_preference=["medium shot", "close-up shot", "medium close-up"],
        focal_length="normal",
        depth_of_field="medium",
        focus_point="face",
        rule_of_thirds=True,
        headroom="normal",
        looking_space="left",
        framing_style="natural, documentary",
        color_palette="natural colors",
        saturation="natural",
        color_grade="neutral grade",
        atmosphere_keywords=["neutral mood", "balanced", "calm atmosphere"],
        tension_level="low",
    ),
}


def get_emotion_profile(emotion: str) -> EmotionProfile:
    """Get emotion profile by name"""
    return EMOTION_PROFILES.get(emotion, EMOTION_PROFILES["normal"])


def build_emotion_lighting_prompt(emotion: str) -> str:
    """Build lighting prompt for emotion"""
    profile = get_emotion_profile(emotion)
    return profile.build_lighting_prompt()


def build_emotion_framing_prompt(emotion: str) -> str:
    """Build framing prompt for emotion"""
    profile = get_emotion_profile(emotion)
    return profile.build_framing_prompt()


def build_emotion_composition_prompt(emotion: str) -> str:
    """Build composition prompt for emotion"""
    profile = get_emotion_profile(emotion)
    return profile.build_composition_prompt()


def build_emotion_color_prompt(emotion: str) -> str:
    """Build color prompt for emotion"""
    profile = get_emotion_profile(emotion)
    return profile.build_color_prompt()


def build_emotion_atmosphere_prompt(emotion: str) -> str:
    """Build atmosphere prompt for emotion"""
    profile = get_emotion_profile(emotion)
    return profile.build_atmosphere_prompt()


def build_full_emotion_prompt(emotion: str) -> str:
    """Build complete emotion prompt (lighting + atmosphere + color)"""
    profile = get_emotion_profile(emotion)
    parts = [
        profile.build_atmosphere_prompt(),
        profile.build_lighting_prompt(),
        profile.build_color_prompt(),
    ]
    return ", ".join(filter(None, parts))
