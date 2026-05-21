"""风格预设"""


class BaseStyle:
    """基础风格预设"""

    # 电影感风格
    CINEMATIC = "cinematic still frame, high quality, detailed face, realistic lighting, film look, dramatic composition"

    # 动漫风格
    ANIME = "anime style, vibrant colors, clean lines, cel shading, anime aesthetic"

    # 写实风格
    PHOTOREALISTIC = "photorealistic, natural lighting, DSLR quality, shallow depth of field"

    # 唯美风格
    AESTHETIC = "ethereal, soft focus, romantic lighting, dreamy atmosphere, beautiful composition"

    @classmethod
    def get(cls, style_name: str = "cinematic") -> str:
        """获取风格"""
        return getattr(cls, style_name.upper(), cls.CINEMATIC)


# 预定义风格映射
STYLE_PRESETS = {
    "cinematic": BaseStyle.CINEMATIC,
    "anime": BaseStyle.ANIME,
    "photorealistic": BaseStyle.PHOTOREALISTIC,
    "aesthetic": BaseStyle.AESTHETIC,
}


def get_style(style_name: str = "cinematic") -> str:
    """获取风格预设"""
    return STYLE_PRESETS.get(style_name, BaseStyle.CINEMATIC)
