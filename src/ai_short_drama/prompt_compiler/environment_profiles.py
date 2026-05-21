"""Environment Profiles - V1.2.1 (Ultra Compressed)
Scene-aware environment system by genre. Target <=250 chars per full prompt.
"""
from typing import Dict, List, Optional
from dataclasses import dataclass


@dataclass
class EnvironmentProfile:
    name: str
    genre: str
    setting_type: str
    architecture: str
    period: str
    atmosphere_keywords: List[str]
    ambient_conditions: List[str]
    environmental_lighting: str
    practical_lights: List[str]
    light_qualities: List[str]
    foreground_elements: List[str]
    background_elements: List[str]

    def build_setting_prompt(self) -> str:
        return f"{self.setting_type}, {self.architecture}, {self.period}"

    def build_atmosphere_prompt(self) -> str:
        parts = self.atmosphere_keywords[:2] + self.ambient_conditions[:1]
        return ", ".join(parts)

    def build_lighting_prompt(self) -> str:
        parts = [self.environmental_lighting] + self.practical_lights[:1] + self.light_qualities[:1]
        return ", ".join(parts)

    def build_background_prompt(self) -> str:
        parts = self.background_elements[:1] + self.foreground_elements[:1]
        return ", ".join(parts)

    def build_full_environment_prompt(self, time_of_day: str = "night") -> str:
        parts = []
        parts.append(self.build_setting_prompt())
        if time_of_day in ["night", "evening"]:
            parts.append("night, moonlight")
        elif time_of_day == "dawn":
            parts.append("dawn, early light")
        elif time_of_day == "dusk":
            parts.append("dusk, golden hour")
        else:
            parts.append("daylight, natural light")
        parts.append(self.build_atmosphere_prompt())
        parts.append(self.build_lighting_prompt())
        parts.append(self.build_background_prompt())
        return ", ".join(filter(None, parts))


ENVIRONMENT_PROFILES: Dict[str, EnvironmentProfile] = {
    # 奇幻冒险 - Fantasy Adventure
    "奇幻冒险_室内_夜": EnvironmentProfile(
        name="fantasy_indoor_night",
        genre="奇幻冒险",
        setting_type="fantasy interior",
        architecture="ancient stone castle",
        period="medieval fantasy",
        atmosphere_keywords=["mystical fog", "magic atmosphere"],
        ambient_conditions=["flickering shadows"],
        environmental_lighting="torchlight",
        practical_lights=["wall torches"],
        light_qualities=["volumetric rays"],
        foreground_elements=["stone pillars"],
        background_elements=["vaulted ceilings"],
    ),

    "奇幻冒险_室内_日": EnvironmentProfile(
        name="fantasy_indoor_day",
        genre="奇幻冒险",
        setting_type="fantasy interior",
        architecture="great hall",
        period="medieval fantasy",
        atmosphere_keywords=["bright hall", "sunbeams"],
        ambient_conditions=["dust motes"],
        environmental_lighting="natural window light",
        practical_lights=["hanging chandeliers"],
        light_qualities=["volumetric sunbeams"],
        foreground_elements=["long wooden table"],
        background_elements=["high ceilings"],
    ),

    "奇幻冒险_室外_夜": EnvironmentProfile(
        name="fantasy_outdoor_night",
        genre="奇幻冒险",
        setting_type="fantasy outdoor",
        architecture="ruins landscape",
        period="medieval fantasy",
        atmosphere_keywords=["starfield sky", "magical mist"],
        ambient_conditions=["thick fog"],
        environmental_lighting="moonlight and starlight",
        practical_lights=["glowing runes"],
        light_qualities=["ethereal glow"],
        foreground_elements=["ancient ruins"],
        background_elements=["distant mountains"],
    ),

    "奇幻冒险_室外_日": EnvironmentProfile(
        name="fantasy_outdoor_day",
        genre="奇幻冒险",
        setting_type="fantasy outdoor",
        architecture="epic forest",
        period="medieval fantasy",
        atmosphere_keywords=["vast landscape", "majestic mountains"],
        ambient_conditions=["birds in forest"],
        environmental_lighting="bright daylight",
        practical_lights=["sunlight through canopy"],
        light_qualities=["dappled light"],
        foreground_elements=["forest path"],
        background_elements=["distant castle"],
    ),

    # 古装悬疑 - Ancient Mystery
    "古装悬疑_室内_夜": EnvironmentProfile(
        name="ancient_mystery_indoor_night",
        genre="古装悬疑",
        setting_type="ancient chinese interior",
        architecture="han dynasty style",
        period="ancient china",
        atmosphere_keywords=["atmospheric tension", "ink wash mood"],
        ambient_conditions=["flickering candlelight"],
        environmental_lighting="cold moonlight",
        practical_lights=["oil lamps"],
        light_qualities=["chiaroscuro"],
        foreground_elements=["wooden desk"],
        background_elements=["carved screens"],
    ),

    "古装悬疑_室外_夜": EnvironmentProfile(
        name="ancient_mystery_outdoor_night",
        genre="古装悬疑",
        setting_type="ancient chinese street",
        architecture="traditional streets",
        period="ancient china",
        atmosphere_keywords=["lantern-lit streets", "wet pavement"],
        ambient_conditions=["light fog"],
        environmental_lighting="lantern glow, moonlight",
        practical_lights=["red lanterns"],
        light_qualities=["warm glow contrast"],
        foreground_elements=["stone bridge"],
        background_elements=["courtyard walls"],
    ),

    "古装悬疑_室内_日": EnvironmentProfile(
        name="ancient_mystery_indoor_day",
        genre="古装悬疑",
        setting_type="ancient chinese interior",
        architecture="yamen office",
        period="ancient china",
        atmosphere_keywords=["official interior", "dust in sunlight"],
        ambient_conditions=["harsh daylight"],
        environmental_lighting="hard daylight",
        practical_lights=["incense burner"],
        light_qualities=["harsh contrast"],
        foreground_elements=["wooden desk"],
        background_elements=["wooden screens"],
    ),

    # 都市言情 - Modern Romance
    "都市言情_室内_日": EnvironmentProfile(
        name="modern_romance_indoor_day",
        genre="都市言情",
        setting_type="modern interior",
        architecture="contemporary apartment",
        period="contemporary",
        atmosphere_keywords=["bright and airy", "cozy"],
        ambient_conditions=["soft light"],
        environmental_lighting="soft daylight",
        practical_lights=["floor lamp"],
        light_qualities=["soft bokeh"],
        foreground_elements=["comfy sofa"],
        background_elements=["large windows"],
    ),

    "都市言情_室内_夜": EnvironmentProfile(
        name="modern_romance_indoor_night",
        genre="都市言情",
        setting_type="modern interior evening",
        architecture="romantic apartment",
        period="contemporary",
        atmosphere_keywords=["romantic evening", "candlelight"],
        ambient_conditions=["city lights"],
        environmental_lighting="warm interior",
        practical_lights=["candles"],
        light_qualities=["warm bokeh"],
        foreground_elements=["dining table"],
        background_elements=["window view"],
    ),

    "都市言情_室外_日": EnvironmentProfile(
        name="modern_romance_outdoor_day",
        genre="都市言情",
        setting_type="modern outdoor",
        architecture="urban locations",
        period="contemporary",
        atmosphere_keywords=["lifestyle feeling", "cafe vibe"],
        ambient_conditions=["gentle breeze"],
        environmental_lighting="golden hour",
        practical_lights=["cafe string lights"],
        light_qualities=["golden warmth"],
        foreground_elements=["cafe table"],
        background_elements=["city buildings"],
    ),

    # 穿越复仇 - Time Travel Revenge
    "穿越复仇_室内_夜": EnvironmentProfile(
        name="revenge_indoor_night",
        genre="穿越复仇",
        setting_type="palace interior",
        architecture="imperial palace",
        period="imperial china",
        atmosphere_keywords=["oppressive grandeur", "palace intrigue"],
        ambient_conditions=["hanging silk"],
        environmental_lighting="cold moonlight",
        practical_lights=["palace lanterns"],
        light_qualities=["chiaroscuro"],
        foreground_elements=["silk screen"],
        background_elements=["palace architecture"],
    ),

    "穿越复仇_室内_日": EnvironmentProfile(
        name="revenge_indoor_day",
        genre="穿越复仇",
        setting_type="palace interior day",
        architecture="throne room",
        period="imperial china",
        atmosphere_keywords=["imperial authority", "oppressive power"],
        ambient_conditions=["court officials"],
        environmental_lighting="harsh daylight",
        practical_lights=["imperial lanterns"],
        light_qualities=["strong contrast"],
        foreground_elements=["throne"],
        background_elements=["massive pillars"],
    ),

    "穿越复仇_室外_日": EnvironmentProfile(
        name="revenge_outdoor_day",
        genre="穿越复仇",
        setting_type="palace courtyard",
        architecture="imperial grounds",
        period="imperial china",
        atmosphere_keywords=["palace courtyard", "formal gardens"],
        ambient_conditions=["faint wind"],
        environmental_lighting="bright daylight",
        practical_lights=["sunlight on roofs"],
        light_qualities=["clear shadows"],
        foreground_elements=["stone bridge"],
        background_elements=["palace gates"],
    ),
}


def get_environment_profile(genre: str, location: str, time_of_day: str) -> EnvironmentProfile:
    indoor_outdoor = "室内" if "室内" in location or "内" in location else "室外"
    time_key = "夜" if "夜" in time_of_day or "晚" in time_of_day else "日"
    key = f"{genre}_{indoor_outdoor}_{time_key}"
    if key in ENVIRONMENT_PROFILES:
        return ENVIRONMENT_PROFILES[key]
    fallback_keys = [f"{genre}_室内_夜", f"{genre}_室外_日"]
    for fk in fallback_keys:
        if fk in ENVIRONMENT_PROFILES:
            return ENVIRONMENT_PROFILES[fk]
    for k, v in ENVIRONMENT_PROFILES.items():
        if v.genre == genre:
            return v
    return ENVIRONMENT_PROFILES["古装悬疑_室内_夜"]


def build_environment_prompt(genre: str, location: str, time_of_day: str) -> str:
    profile = get_environment_profile(genre, location, time_of_day)
    return profile.build_full_environment_prompt(time_of_day)


def build_location_detail_prompt(genre: str, location: str, time_of_day: str) -> str:
    profile = get_environment_profile(genre, location, time_of_day)
    return f"{profile.build_setting_prompt()}, {profile.build_atmosphere_prompt()}"
