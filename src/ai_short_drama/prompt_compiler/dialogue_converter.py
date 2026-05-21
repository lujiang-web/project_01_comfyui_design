"""对话转视觉描述转换器"""

from ..models.storyboard import Shot


class DialogueConverter:
    """将对白转换为视觉动作/情绪描述"""

    # 情绪映射
    EMOTION_MAP = {
        "confused": "confused",
        "shocked": "shocked",
        "angry": "angry",
        "determined": "determined",
        "sad": "sad",
        "happy": "happy",
        "fear": "frightened",
        "curious": "curious",
        "desperate": "desperate",
        "neutral": "composed",
    }

    # 动作词
    ACTION_MAP = {
        "confused": "looking around in disbelief",
        "shocked": "eyes widening in surprise",
        "angry": "clenching fists with fury",
        "determined": "standing tall with resolve",
        "sad": "tears welling in eyes",
        "happy": "beaming with joy",
        "fear": "stepping back defensively",
        "curious": "leaning forward with interest",
        "desperate": "reaching out desperately",
        "neutral": "maintaining composure",
    }

    # 中文情绪关键词
    CHINESE_EMOTION_KEYWORDS = {
        "哪里": "confused",
        "什么": "confused",
        "怎么": "confused",
        "竟然": "shocked",
        "震惊": "shocked",
        "吃惊": "shocked",
        "复仇": "determined",
        "决心": "determined",
        "一定": "determined",
        "不要": "fear",
        "害怕": "fear",
        "恐惧": "fear",
        "滚": "angry",
        "生气": "angry",
        "愤怒": "angry",
        "成功": "happy",
        "高兴": "happy",
        "开心": "happy",
        "悲伤": "sad",
        "难过": "sad",
        "哭": "sad",
        "谁": "curious",
        "何人": "curious",
        "等等": "desperate",
        "求": "desperate",
    }

    @classmethod
    def convert(cls, dialogue: str, emotion: str, character_name: str = "") -> str:
        """将对话转换为视觉描述"""
        if not dialogue:
            return ""

        # 检测情绪
        detected_emotion = cls._detect_emotion(dialogue, emotion)

        # 获取动作
        action = cls.ACTION_MAP.get(detected_emotion, cls.ACTION_MAP["neutral"])

        # 构建描述
        parts = []

        # 角色类型
        if character_name:
            if "女主" in character_name or "女孩" in character_name or "小姐" in character_name:
                parts.append("young woman")
            elif "王爷" in character_name or "男主" in character_name or "公子" in character_name:
                parts.append("young man")
            elif "皇帝" in character_name or "陛下" in character_name:
                parts.append("royal figure")
            else:
                parts.append("character")
        else:
            parts.append("figure")

        # 情绪
        parts.append(detected_emotion)

        # 动作
        parts.append(action)

        return " ".join(parts)

    @classmethod
    def convert_shot(cls, shot: Shot) -> str:
        """从 Shot 转换"""
        dialogue = shot.dialogue or shot.narration or ""
        emotion = shot.mood or "neutral"
        character_name = shot.character_name or ""

        return cls.convert(dialogue, emotion, character_name)

    @classmethod
    def _detect_emotion(cls, dialogue: str, default_emotion: str) -> str:
        """检测情绪"""
        # 先尝试中文关键词
        for keyword, emotion in cls.CHINESE_EMOTION_KEYWORDS.items():
            if keyword in dialogue:
                return emotion

        # 使用默认情绪
        return cls.EMOTION_MAP.get(default_emotion, "neutral")


def convert_dialogue(dialogue: str, emotion: str, character_name: str = "") -> str:
    """将对白转换为视觉描述"""
    return DialogueConverter.convert(dialogue, emotion, character_name)


def convert_shot(shot: Shot) -> str:
    """从 Shot 转换"""
    return DialogueConverter.convert_shot(shot)
