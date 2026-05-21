"""情绪氛围风格"""


class EmotionStyle:
    """情绪氛围风格"""

    # 情绪到氛围的映射
    MOOD_MAP = {
        "紧张": "tense atmosphere, suspenseful, urgency, dramatic tension",
        "温馨": "warm, cozy, intimate lighting, comfortable atmosphere",
        "悬疑": "mysterious, eerie, dramatic shadows, suspenseful mood",
        "浪漫": "romantic, soft lighting, bokeh, love atmosphere",
        "悲伤": "melancholic, somber, muted colors, sorrowful mood",
        "normal": "neutral mood, balanced lighting, calm atmosphere",
    }

    # 情绪到灯光的映射 (Patch C: 去冗余)
    LIGHTING_MAP = {
        "紧张": "dramatic lighting, high contrast, rim light",
        "温馨": "warm lighting, soft glow, golden hour",
        "悬疑": "low key lighting, single light source",  # 去掉 dramatic shadows (已在 mood 中)
        "浪漫": "soft lighting, warm tones, diffused light",
        "悲伤": "cool lighting, desaturated, soft shadows",
        "normal": "natural lighting, balanced exposure",
    }

    # 情绪到色彩的映射
    COLOR_MAP = {
        "紧张": "red accents, dark tones, high saturation",
        "温馨": "warm colors, orange tones, soft saturation",
        "悬疑": "desaturated, blue-grey tones, dark shadows",
        "浪漫": "pink/purple tones, soft colors, dreamy",
        "悲伤": "blue-grey tones, desaturated, muted colors",
        "normal": "natural colors, balanced saturation",
    }

    @classmethod
    def get_mood_prompt(cls, mood: str) -> str:
        """获取情绪氛围 prompt"""
        return cls.MOOD_MAP.get(mood, cls.MOOD_MAP["normal"])

    @classmethod
    def get_lighting_prompt(cls, mood: str) -> str:
        """获取灯光 prompt"""
        return cls.LIGHTING_MAP.get(mood, cls.LIGHTING_MAP["normal"])

    @classmethod
    def get_color_prompt(cls, mood: str) -> str:
        """获取色彩 prompt"""
        return cls.COLOR_MAP.get(mood, cls.COLOR_MAP["normal"])

    @classmethod
    def build_emotion_prompt(cls, mood: str) -> str:
        """构建完整情绪氛围 prompt"""
        mood_prompt = cls.get_mood_prompt(mood)
        lighting_prompt = cls.get_lighting_prompt(mood)
        color_prompt = cls.get_color_prompt(mood)
        return f"{mood_prompt}, {lighting_prompt}, {color_prompt}"


def build_emotion_prompt(mood: str) -> str:
    """构建情绪氛围 prompt"""
    return EmotionStyle.build_emotion_prompt(mood)
