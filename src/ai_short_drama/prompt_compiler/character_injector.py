"""角色注入器"""


class CharacterInjector:
    """角色信息注入"""

    # 基础角色模板
    BASE_CHARACTER = "1girl, elegant pose, detailed face"

    @classmethod
    def build_character_prompt(
        cls,
        character_name: str = "",
        location: str = "",
        time_of_day: str = "",
    ) -> str:
        """构建角色 prompt"""
        parts = [cls.BASE_CHARACTER]

        if character_name:
            # 简单处理，实际可以从角色注册表获取详细描述
            if "女主" in character_name or "女孩" in character_name:
                parts.append("young woman")
            elif "王爷" in character_name or "男主" in character_name:
                parts.append("young man, handsome")

        # 服装根据场景
        if "夜" in time_of_day or "晚" in time_of_day:
            parts.append("elegant night dress")
        else:
            parts.append("casual clothing")

        return ", ".join(parts)

    @classmethod
    def build_location_prompt(cls, location: str, time_of_day: str) -> str:
        """构建场景 prompt"""
        parts = []

        # 室内外
        if "室内" in location or "内" in location:
            parts.append("indoor setting")
            if "宫殿" in location or "王府" in location:
                parts.append("palace interior, ancient chinese architecture")
            elif "房间" in location or "卧室" in location:
                parts.append("bedroom, interior")
        elif "室外" in location or "外" in location:
            parts.append("outdoor setting")
            if "花园" in location:
                parts.append("garden, courtyard")
            elif "街头" in location or "街道" in location:
                parts.append("street, ancient city")

        # 时间
        if "夜" in time_of_day or "晚" in time_of_day:
            parts.append("night scene, moonlight")
        elif "黎明" in time_of_day:
            parts.append("dawn, early morning light")
        elif "黄昏" in time_of_day:
            parts.append("dusk, sunset")
        else:
            parts.append("daytime, natural light")

        return ", ".join(parts)


def build_character_prompt(
    character_name: str = "",
    location: str = "",
    time_of_day: str = "",
) -> str:
    """构建角色 prompt"""
    return CharacterInjector.build_character_prompt(character_name, location, time_of_day)


def build_location_prompt(location: str, time_of_day: str) -> str:
    """构建场景 prompt"""
    return CharacterInjector.build_location_prompt(location, time_of_day)
