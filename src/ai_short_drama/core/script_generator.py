"""剧本生成器 - LLM 调用"""
import json
from typing import Optional

from ..models.script import Script, Act, Scene, Dialogue
from ..config import get_config
from ..utils.logging import get_logger
from .schema_validator import SchemaValidator, create_validator

logger = get_logger(__name__)


class ScriptGenerator:
    """LLM 剧本生成器"""

    # 题材模板
    GENRE_TEMPLATES = {
        "穿越复仇": {
            "description": "现代人穿越到古代复仇的故事",
            "elements": ["穿越", "复仇", "宫廷", "虐恋"]
        },
        "都市言情": {
            "description": "现代都市中的爱情故事",
            "elements": ["职场", "相遇", "误会", "和好"]
        },
        "奇幻冒险": {
            "description": "奇幻世界的冒险故事",
            "elements": ["魔法", "成长", "战斗", "友情"]
        },
        "古装悬疑": {
            "description": "古代背景的悬疑推理故事",
            "elements": ["案件", "线索", "反转", "真相"]
        },
    }

    # 题材对应的角色
    GENRE_CHARACTERS = {
        "穿越复仇": {"char1": ("女主", "女性"), "char2": ("王爷", "男性")},
        "都市言情": {"char1": ("女主", "女性"), "char2": ("男主", "男性")},
        "奇幻冒险": {"char1": ("女主", "女性"), "char2": ("冒险者", "男性")},
        "古装悬疑": {"char1": ("捕快", "男性"), "char2": ("嫌疑人", "女性")},
    }

    def __init__(self, api_key: Optional[str] = None):
        config = get_config()
        self.model = config.llm.model
        self.api_key = api_key or self._get_api_key()
        self.validator = create_validator(retry=2, repair=True)

    def _get_api_key(self) -> str:
        """获取 API Key"""
        import os
        key = os.environ.get("OPENAI_API_KEY", "")
        if not key:
            logger.warning("openai_api_key_not_set")
        return key

    def generate(
        self,
        genre: str,
        name: str,
        target_shots: int = 6,
        target_duration: int = 30,
    ) -> Script:
        """
        生成剧本

        V0 固定规格:
        - 6 个镜头
        - 30 秒
        - 1-2 个角色
        """
        # 构建 prompt
        prompt = self._build_prompt(genre, name, target_shots, target_duration)

        # 调用 LLM
        raw_output = self._call_llm(prompt, genre)

        # 校验并解析
        script = self.validator.validate(raw_output)

        # 更新元数据
        script.genre = genre
        script.target_shots = target_shots
        script.target_duration = target_duration

        logger.info("script_generated", title=script.title, genre=genre)
        return script

    def _build_prompt(
        self,
        genre: str,
        name: str,
        target_shots: int,
        target_duration: int,
    ) -> str:
        """构建生成 prompt"""
        genre_info = self.GENRE_TEMPLATES.get(genre, {
            "description": "短剧故事",
            "elements": []
        })

        prompt = f"""生成一个短剧剧本。

要求:
- 题材: {genre} - {genre_info['description']}
- 剧名: {name}
- 时长: {target_duration}秒
- 镜头数: {target_shots}个
- 角色数: 1-2个
- 必须是竖屏 9:16 格式

输出格式:
必须输出有效的 JSON，格式如下:
{{
    "title": "剧名",
    "logline": "一句话简介",
    "genre": "{genre}",
    "duration_estimate": {target_duration},
    "target_shots": {target_shots},
    "acts": [
        {{
            "id": 1,
            "title": "第一幕",
            "scenes": [
                {{
                    "id": "s1",
                    "title": "场景标题",
                    "location": "室内/室外",
                    "time_of_day": "白天/夜晚",
                    "dialogues": [
                        {{
                            "character_id": "char1",
                            "character_name": "角色名",
                            "text": "台词",
                            "emotion": "neutral"
                        }}
                    ],
                    "narration": "旁白(可选)"
                }}
            ]
        }}
    ]
}}

注意:
- 只输出 JSON，不要有其他文字
- 镜头描述要具体，包含情绪氛围
- 对话要符合角色性格
"""
        return prompt

    def _call_llm(self, prompt: str, genre: str) -> str:
        """调用 LLM API"""
        if not self.api_key:
            logger.warning("using_fake_script")
            return self._generate_fake_script(genre, prompt)

        try:
            import openai
            client = openai.OpenAI(api_key=self.api_key)

            response = client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "你是一个专业的短剧编剧。"},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.8,
                max_tokens=2000,
            )

            return response.choices[0].message.content

        except Exception as e:
            logger.error("llm_call_failed", error=str(e))
            return self._generate_fake_script(genre, prompt)

    def _generate_fake_script(self, genre: str, prompt: str) -> str:
        """生成假剧本 (用于测试) - 不同题材生成不同内容"""

        # 获取题材对应的角色
        chars = self.GENRE_CHARACTERS.get(genre, self.GENRE_CHARACTERS["穿越复仇"])
        char1_name, char1_gender = chars["char1"]
        char2_name, char2_gender = chars["char2"]

        # 根据题材生成不同的场景
        if genre == "奇幻冒险":
            fake_script = {
                "title": "奇幻冒险",
                "logline": "勇敢的冒险者在魔法世界中对抗黑暗势力",
                "genre": "奇幻冒险",
                "duration_estimate": 30,
                "target_shots": 6,
                "acts": [
                    {
                        "id": 1,
                        "title": "第一幕",
                        "scenes": [
                            {
                                "id": "s1",
                                "title": "觉醒",
                                "location": "室内",
                                "time_of_day": "夜晚",
                                "dialogues": [
                                    {
                                        "character_id": "char1",
                                        "character_name": char1_name,
                                        "text": "这是什么地方?",
                                        "emotion": "confused"
                                    }
                                ],
                                "narration": "她睁开眼，发现自己身处陌生的世界"
                            },
                            {
                                "id": "s2",
                                "title": "发现",
                                "location": "室内",
                                "time_of_day": "夜晚",
                                "dialogues": [
                                    {
                                        "character_id": "char1",
                                        "character_name": char1_name,
                                        "text": "我竟然拥有魔法!",
                                        "emotion": "shocked"
                                    }
                                ]
                            },
                            {
                                "id": "s3",
                                "title": "决心",
                                "location": "室内",
                                "time_of_day": "夜晚",
                                "dialogues": [
                                    {
                                        "character_id": "char1",
                                        "character_name": char1_name,
                                        "text": "我要掌握这股力量!",
                                        "emotion": "determined"
                                    }
                                ]
                            },
                            {
                                "id": "s4",
                                "title": "相遇",
                                "location": "室外",
                                "time_of_day": "白天",
                                "dialogues": [
                                    {
                                        "character_id": "char2",
                                        "character_name": char2_name,
                                        "text": "你是新来的冒险者?",
                                        "emotion": "curious"
                                    }
                                ]
                            },
                            {
                                "id": "s5",
                                "title": "危机",
                                "location": "室外",
                                "time_of_day": "白天",
                                "dialogues": [
                                    {
                                        "character_id": "char2",
                                        "character_name": char2_name,
                                        "text": "危险! 恶魔来了!",
                                        "emotion": "angry"
                                    }
                                ]
                            },
                            {
                                "id": "s6",
                                "title": "转机",
                                "location": "室内",
                                "time_of_day": "夜晚",
                                "dialogues": [
                                    {
                                        "character_id": "char1",
                                        "character_name": char1_name,
                                        "text": "让我来保护你们!",
                                        "emotion": "determined"
                                    }
                                ],
                                "narration": "魔法之力在她手中觉醒..."
                            }
                        ]
                    }
                ]
            }
        elif genre == "古装悬疑":
            fake_script = {
                "title": "古装悬疑",
                "logline": "捕快深入调查一起离奇的古代案件",
                "genre": "古装悬疑",
                "duration_estimate": 30,
                "target_shots": 6,
                "acts": [
                    {
                        "id": 1,
                        "title": "第一幕",
                        "scenes": [
                            {
                                "id": "s1",
                                "title": "案发",
                                "location": "室外",
                                "time_of_day": "夜晚",
                                "dialogues": [
                                    {
                                        "character_id": "char1",
                                        "character_name": char1_name,
                                        "text": "这里有可疑的痕迹",
                                        "emotion": "curious"
                                    }
                                ],
                                "narration": "深夜，街道上发生了一起离奇案件"
                            },
                            {
                                "id": "s2",
                                "title": "现场",
                                "location": "室外",
                                "time_of_day": "夜晚",
                                "dialogues": [
                                    {
                                        "character_id": "char1",
                                        "character_name": char1_name,
                                        "text": "死者是本地的富商",
                                        "emotion": "neutral"
                                    }
                                ]
                            },
                            {
                                "id": "s3",
                                "title": "线索",
                                "location": "室内",
                                "time_of_day": "夜晚",
                                "dialogues": [
                                    {
                                        "character_id": "char1",
                                        "character_name": char1_name,
                                        "text": "有第三方人的血迹...",
                                        "emotion": "shocked"
                                    }
                                ]
                            },
                            {
                                "id": "s4",
                                "title": "嫌疑",
                                "location": "室内",
                                "time_of_day": "白天",
                                "dialogues": [
                                    {
                                        "character_id": "char2",
                                        "character_name": char2_name,
                                        "text": "我当晚在家中，哪也没去",
                                        "emotion": "defensive"
                                    }
                                ]
                            },
                            {
                                "id": "s5",
                                "title": "对峙",
                                "location": "室内",
                                "time_of_day": "白天",
                                "dialogues": [
                                    {
                                        "character_id": "char1",
                                        "character_name": char1_name,
                                        "text": "证据指向你，还不认罪?",
                                        "emotion": "angry"
                                    }
                                ]
                            },
                            {
                                "id": "s6",
                                "title": "真相",
                                "location": "室内",
                                "time_of_day": "夜晚",
                                "dialogues": [
                                    {
                                        "character_id": "char2",
                                        "character_name": char2_name,
                                        "text": "好吧...是我做的",
                                        "emotion": "defeated"
                                    }
                                ],
                                "narration": "真相终于大白..."
                            }
                        ]
                    }
                ]
            }
        elif genre == "都市言情":
            fake_script = {
                "title": "都市言情",
                "logline": "现代都市中两个年轻人的爱情故事",
                "genre": "都市言情",
                "duration_estimate": 30,
                "target_shots": 6,
                "acts": [
                    {
                        "id": 1,
                        "title": "第一幕",
                        "scenes": [
                            {
                                "id": "s1",
                                "title": "相遇",
                                "location": "室内",
                                "time_of_day": "白天",
                                "dialogues": [
                                    {
                                        "character_id": "char1",
                                        "character_name": char1_name,
                                        "text": "对不起，我...",
                                        "emotion": "embarrassed"
                                    }
                                ],
                                "narration": "她在人群中撞到了他"
                            },
                            {
                                "id": "s2",
                                "title": "相知",
                                "location": "室内",
                                "time_of_day": "白天",
                                "dialogues": [
                                    {
                                        "character_id": "char2",
                                        "character_name": char2_name,
                                        "text": "没关系，你没受伤吧?",
                                        "emotion": "kind"
                                    }
                                ]
                            },
                            {
                                "id": "s3",
                                "title": "心动",
                                "location": "室外",
                                "time_of_day": "夜晚",
                                "dialogues": [
                                    {
                                        "character_id": "char1",
                                        "character_name": char1_name,
                                        "text": "原来你就在这家公司上班",
                                        "emotion": "happy"
                                    }
                                ]
                            },
                            {
                                "id": "s4",
                                "title": "误会",
                                "location": "室内",
                                "time_of_day": "白天",
                                "dialogues": [
                                    {
                                        "character_id": "char2",
                                        "character_name": char2_name,
                                        "text": "你是在利用我吗?",
                                        "emotion": "angry"
                                    }
                                ]
                            },
                            {
                                "id": "s5",
                                "title": "解释",
                                "location": "室内",
                                "time_of_day": "夜晚",
                                "dialogues": [
                                    {
                                        "character_id": "char1",
                                        "character_name": char1_name,
                                        "text": "请你相信我...",
                                        "emotion": "sad"
                                    }
                                ]
                            },
                            {
                                "id": "s6",
                                "title": "和好",
                                "location": "室外",
                                "time_of_day": "白天",
                                "dialogues": [
                                    {
                                        "character_id": "char2",
                                        "character_name": char2_name,
                                        "text": "我错了，你能原谅我吗?",
                                        "emotion": "kind"
                                    }
                                ],
                                "narration": "真爱能化解一切误会..."
                            }
                        ]
                    }
                ]
            }
        else:  # 穿越复仇
            fake_script = {
                "title": "穿越复仇",
                "logline": "现代女子穿越古代复仇",
                "genre": "穿越复仇",
                "duration_estimate": 30,
                "target_shots": 6,
                "acts": [
                    {
                        "id": 1,
                        "title": "第一幕",
                        "scenes": [
                            {
                                "id": "s1",
                                "title": "穿越",
                                "location": "室内",
                                "time_of_day": "夜晚",
                                "dialogues": [
                                    {
                                        "character_id": "char1",
                                        "character_name": char1_name,
                                        "text": "这是哪里?",
                                        "emotion": "confused"
                                    }
                                ],
                                "narration": "她缓缓睁开眼睛"
                            },
                            {
                                "id": "s2",
                                "title": "发现",
                                "location": "室内",
                                "time_of_day": "夜晚",
                                "dialogues": [
                                    {
                                        "character_id": "char1",
                                        "character_name": char1_name,
                                        "text": "我竟然穿越了!",
                                        "emotion": "shocked"
                                    }
                                ]
                            },
                            {
                                "id": "s3",
                                "title": "决心",
                                "location": "室内",
                                "time_of_day": "夜晚",
                                "dialogues": [
                                    {
                                        "character_id": "char1",
                                        "character_name": char1_name,
                                        "text": "这一世，我要复仇!",
                                        "emotion": "determined"
                                    }
                                ]
                            },
                            {
                                "id": "s4",
                                "title": "相遇",
                                "location": "室外",
                                "time_of_day": "白天",
                                "dialogues": [
                                    {
                                        "character_id": "char2",
                                        "character_name": char2_name,
                                        "text": "你是何人?",
                                        "emotion": "curious"
                                    }
                                ]
                            },
                            {
                                "id": "s5",
                                "title": "误会",
                                "location": "室内",
                                "time_of_day": "白天",
                                "dialogues": [
                                    {
                                        "character_id": "char2",
                                        "character_name": char2_name,
                                        "text": "来人，把她拿下!",
                                        "emotion": "angry"
                                    }
                                ]
                            },
                            {
                                "id": "s6",
                                "title": "转机",
                                "location": "室内",
                                "time_of_day": "夜晚",
                                "dialogues": [
                                    {
                                        "character_id": "char1",
                                        "character_name": char1_name,
                                        "text": "等等，请听我解释!",
                                        "emotion": "desperate"
                                    }
                                ],
                                "narration": "危机中暗藏转机..."
                            }
                        ]
                    }
                ]
            }

        return json.dumps(fake_script, ensure_ascii=False)


def create_generator(api_key: Optional[str] = None) -> ScriptGenerator:
    """创建生成器"""
    return ScriptGenerator(api_key=api_key)
