"""BGM Profiles - V1.2 (Optional)

Genre-aware background music selection.
Provides mood-appropriate music descriptors for prompt enhancement.
"""
from typing import Dict, List, Optional
from dataclasses import dataclass


@dataclass
class BGMProfile:
    """BGM mood and style profile"""
    genre: str
    mood: str

    # Music style descriptors
    instrumentation: List[str]  # orchestral, electronic, acoustic, etc.
    tempo: str  # slow, medium, fast, variable
    key_musical_elements: List[str]  # strings, piano, drums, etc.

    # Mood descriptors
    emotional_tone: List[str]
    scene_tags: List[str]  # how this music is described in prompts

    # Intensity levels
    intensity_curve: str  # builds, steady, climactic, fades
    dynamic_range: str  # quiet to loud, constant medium, etc.

    def build_music_descriptor(self) -> str:
        """Build a music description for prompt injection"""
        parts = []
        parts.append(f"{self.tempo} tempo")
        parts.extend(self.instrumentation[:2])
        parts.extend(self.emotional_tone[:2])
        return ", ".join(parts)


# BGM Profiles by genre and mood
BGM_PROFILES: Dict[str, Dict[str, BGMProfile]] = {
    "奇幻冒险": {
        "normal": BGMProfile(
            genre="奇幻冒险",
            mood="normal",
            instrumentation=["orchestral", "strings", "horns"],
            tempo="medium to fast",
            key_musical_elements=["epic choir", "timpani", "strings section"],
            emotional_tone=["adventurous", "inspiring", "epic scale"],
            scene_tags=["fantasy adventure", "heroic journey", "epic orchestral"],
            intensity_curve="builds to climax",
            dynamic_range="quiet opening to powerful crescendo",
        ),
        "紧张": BGMProfile(
            genre="奇幻冒险",
            mood="紧张",
            instrumentation=["orchestral", "low strings", "piano"],
            tempo="medium, steady heartbeat",
            key_musical_elements=["suspenseful strings", "low brass", "pulse"],
            emotional_tone=["tense", "urgent", "danger approaching"],
            scene_tags=["action sequence", "danger scene", "chase moment"],
            intensity_curve="constant tension, builds",
            dynamic_range="medium, slight crescendo",
        ),
        "悬疑": BGMProfile(
            genre="奇幻冒险",
            mood="悬疑",
            instrumentation=["strings", "piano", "synth"],
            tempo="slow, deliberate",
            key_musical_elements=["pizzicato strings", "sparse piano", "low drone"],
            emotional_tone=["mysterious", "unknown", "eerie"],
            scene_tags=["mystery scene", "discovery moment", "secret revealed"],
            intensity_curve="slow build, sudden release",
            dynamic_range="very quiet to sudden loud",
        ),
    },

    "古装悬疑": {
        "normal": BGMProfile(
            genre="古装悬疑",
            mood="normal",
            instrumentation=["erhu", "pipa", "guzheng", "woodwinds"],
            tempo="slow, measured",
            key_musical_elements=["chinese strings", "bamboo flute", "soft percussion"],
            emotional_tone=["traditional", "atmospheric", "historical"],
            scene_tags=["ancient china", "traditional instruments", "cultured atmosphere"],
            intensity_curve="steady, subtle variations",
            dynamic_range="quiet to medium",
        ),
        "紧张": BGMProfile(
            genre="古装悬疑",
            mood="紧张",
            instrumentation=["drums", "strings", "pipa"],
            tempo="slow building tension",
            key_musical_elements=["taiko drums", "distressed strings", "pipa plucks"],
            emotional_tone=["danger", "confrontation", "oppressive"],
            scene_tags=["confrontation scene", "tense interrogation", "suspense"],
            intensity_curve="slow build to climax",
            dynamic_range="quiet to intense crescendo",
        ),
        "悬疑": BGMProfile(
            genre="古装悬疑",
            mood="悬疑",
            instrumentation=["guzheng", "bamboo flute", "strings"],
            tempo="very slow, sparse",
            key_musical_elements=["minimalist guzheng", "distant flute", "silence between notes"],
            emotional_tone=["mysterious", "unknown", "chilling"],
            scene_tags=["crime scene", "night investigation", "secret scheme"],
            intensity_curve="almost silent, sudden accents",
            dynamic_range="barely audible to startling",
        ),
    },

    "都市言情": {
        "normal": BGMProfile(
            genre="都市言情",
            mood="normal",
            instrumentation=["piano", "strings", "light guitar"],
            tempo="medium, relaxed",
            key_musical_elements=["soft piano melody", "gentle strings", "acoustic guitar"],
            emotional_tone=["warm", "comfortable", "lifestyle"],
            scene_tags=["daily life", "casual scene", "romantic everyday"],
            intensity_curve="steady, pleasant",
            dynamic_range="medium, consistent warmth",
        ),
        "浪漫": BGMProfile(
            genre="都市言情",
            mood="浪漫",
            instrumentation=["piano", "strings", "harp"],
            tempo="slow, expressive",
            key_musical_elements=["romantic piano", "swooning strings", "soft cello"],
            emotional_tone=["loving", "tender", "emotional connection"],
            scene_tags=["love scene", "romantic moment", "intimate scene"],
            intensity_curve="builds emotionally",
            dynamic_range="soft to emotionally powerful",
        ),
        "紧张": BGMProfile(
            genre="都市言情",
            mood="紧张",
            instrumentation=["piano", "electronic", "strings"],
            tempo="medium, anxious",
            key_musical_elements=["piano with reverb", "subtle synth pad", "pulse strings"],
            emotional_tone=["anxious", "worried", "conflict approaching"],
            scene_tags=["relationship tension", "confrontation", "emotional conflict"],
            intensity_curve="building anxiety",
            dynamic_range="medium, growing unease",
        ),
    },

    "穿越复仇": {
        "normal": BGMProfile(
            genre="穿越复仇",
            mood="normal",
            instrumentation=["erhu", "drums", "strings"],
            tempo="medium, dignified",
            key_musical_elements=["traditional chinese", " solemn drums", "powerful strings"],
            emotional_tone=["historical", "dramatic", "fateful"],
            scene_tags=["palace intrigue", "fate determined", "dramatic tension"],
            intensity_curve="steady dramatic build",
            dynamic_range="medium to loud",
        ),
        "紧张": BGMProfile(
            genre="穿越复仇",
            mood="紧张",
            instrumentation=["drums", "strings", "pipa"],
            tempo="fast, intense",
            key_musical_elements=["urgent drums", "aggressive strings", "dramatic pipa"],
            emotional_tone=["life or death", "confrontation", "vengeance"],
            scene_tags=["final confrontation", "revenge moment", "crimax scene"],
            intensity_curve="full intensity from start",
            dynamic_range="loud throughout",
        ),
        "悲伤": BGMProfile(
            genre="穿越复仇",
            mood="悲伤",
            instrumentation=["pipa", "erhu", "solo strings"],
            tempo="slow, mournful",
            key_musical_elements=["lamenting erhu", "slow pipa", "sparse cello"],
            emotional_tone=["sorrowful", "tragic", "heartbreak"],
            scene_tags=["loss scene", "betrayal moment", "failed revenge"],
            intensity_curve="sustained melancholy",
            dynamic_range="quiet and sorrowful",
        ),
    },
}


def get_bgm_profile(genre: str, mood: str) -> Optional[BGMProfile]:
    """Get BGM profile for genre and mood"""
    if genre not in BGM_PROFILES:
        genre = "都市言情"  # fallback

    genre_profiles = BGM_PROFILES[genre]
    if mood not in genre_profiles:
        mood = "normal"

    return genre_profiles[mood]


def build_bgm_descriptor(genre: str, mood: str) -> str:
    """Build BGM descriptor string for a genre + mood combination"""
    profile = get_bgm_profile(genre, mood)
    if profile:
        return profile.build_music_descriptor()
    return ""


def get_bgm_instrumentation_tags(genre: str) -> List[str]:
    """Get instrumentation tags for genre"""
    profile = get_bgm_profile(genre, "normal")
    if profile:
        return profile.instrumentation
    return []
