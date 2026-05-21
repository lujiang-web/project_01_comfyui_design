"""角色注册表 - 管理项目内角色一致性锁定"""
import json
import hashlib
from dataclasses import dataclass, field, asdict
from typing import Optional, Dict
from pathlib import Path

from .character_identity import (
    detect_archetype,
    get_archetype_prompt,
    get_hair_prompt,
    get_facial_features,
    generate_face_seed,
)


def _generate_seed(character_id: str, gender: str, face: str, character_name: str = "") -> str:
    """Generate a consistent seed from character features for face consistency"""
    # Create a deterministic seed from character core features
    seed_input = f"{character_id}:{gender}:{face}:{character_name}"
    # Use first 8 chars of md5 for a short but consistent seed
    return hashlib.md5(seed_input.encode()).hexdigest()[:8]


@dataclass
class CharacterLock:
    """角色锁定数据"""
    character_id: str          # "char1", "char2"
    character_name: str        # "女主", "王爷"
    gender: str               # "1girl", "1boy", "1adult"
    face: str                 # "detailed face, young woman"
    outfit: str               # genre-aware costume
    hair: Optional[str] = None
    age: Optional[str] = None
    seed: Optional[str] = None  # Character seed for face consistency


# Genre-aware costume themes
COSTUME_THEMES = {
    "古装悬疑": {
        "female": "dark hanfu, embroidered robe, hair ornament, ancient chinese style",
        "male": "traditional hanfu, dark robe, ancient chinese noble attire",
        "neutral": "traditional clothing, ancient chinese garments",
    },
    "奇幻冒险": {
        "female": "leather armor, cloak, fantasy accessories, magical outfit",
        "male": "plate armor, warrior cloak, fantasy battle gear",
        "neutral": "adventurer outfit, fantasy clothing",
    },
    "穿越复仇": {
        "female": "dramatic hanfu, elegant ancient robe, hair ornament",
        "male": "ancient robe, noble attire, traditional garments",
        "neutral": "ancient chinese clothing",
    },
    "都市言情": {
        "female": "modern elegant outfit, stylish dress, contemporary fashion",
        "male": "modern suit, casual elegant clothing, contemporary style",
        "neutral": "modern casual clothing",
    },
}


# Gender keywords
FEMALE_KEYWORDS = ["女主", "女孩", "小姐", "公主", "皇后", "妃", "仙女", "女王", "夫人", "太太", "少女", "姑娘", "侠女", "妖女"]
MALE_KEYWORDS = ["王爷", "男主", "公子", "皇帝", "侍卫", "将军", "骑士", "国王", "王子", "大侠", "道长", "书生", "捕快", "侠客", "剑客", "冒险者", "嫌疑人", "侦探", "警探"]


def detect_gender(character_name: str) -> str:
    """从角色名检测性别"""
    if not character_name:
        return "1adult"

    for kw in FEMALE_KEYWORDS:
        if kw in character_name:
            return "1girl"

    for kw in MALE_KEYWORDS:
        if kw in character_name:
            return "1boy"

    # 不确定时返回中性
    return "1adult"


def detect_face(gender: str, character_name: str = "") -> str:
    """检测面部描述"""
    if gender == "1girl":
        if "年轻" in character_name or "少女" in character_name:
            return "detailed face, young woman, beautiful"
        return "detailed face, young woman"
    elif gender == "1boy":
        if "年轻" in character_name or "少年" in character_name:
            return "detailed face, handsome young man"
        return "detailed face, handsome man"
    else:
        return "detailed face, neutral expression"


def get_costume_for_genre(genre: str, gender: str, character_name: str = "") -> str:
    """根据题材和性别获取服装描述"""
    theme = COSTUME_THEMES.get(genre, COSTUME_THEMES["穿越复仇"])

    if gender == "1girl":
        costume = theme["female"]
    elif gender == "1boy":
        costume = theme["male"]
    else:
        costume = theme["neutral"]

    # 角色名中若有时代/风格提示，叠加
    if "仙" in character_name or "神" in character_name:
        costume += ", ethereal, divine"
    if "魔" in character_name or "妖" in character_name:
        costume += ", dark fantasy"

    return costume


class ProjectCharacterRegistry:
    """项目级角色注册表 - 每个项目独立实例"""

    def __init__(self, project_id: str, output_dir: Optional[Path] = None):
        self.project_id = project_id
        self.output_dir = Path(output_dir) if output_dir else Path("outputs") / project_id
        self.characters_file = self.output_dir / "characters.json"
        self._characters: Dict[str, CharacterLock] = {}
        self._primary_character: Optional[str] = None  # 第一个角色ID
        self._load()

    def _load(self):
        """从文件加载"""
        if self.characters_file.exists():
            with open(self.characters_file, "r", encoding="utf-8") as f:
                data = json.load(f)
                self._characters = {k: CharacterLock(**v) for k, v in data.get("characters", {}).items()}
                self._primary_character = data.get("primary_character")

    def _save(self):
        """保存到文件"""
        self.output_dir.mkdir(parents=True, exist_ok=True)
        data = {
            "characters": {k: asdict(v) for k, v in self._characters.items()},
            "primary_character": self._primary_character,
        }
        with open(self.characters_file, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def register_character(
        self,
        character_id: str,
        character_name: str,
        genre: str = "穿越复仇",
    ) -> CharacterLock:
        """注册角色 - 第一个角色作为主角色，后续复用主角色特征"""
        if character_id in self._characters:
            return self._characters[character_id]

        # 第一个角色作为主角色
        if not self._primary_character:
            self._primary_character = character_id

        gender = detect_gender(character_name)
        face = detect_face(gender, character_name)
        outfit = get_costume_for_genre(genre, gender, character_name)
        seed = _generate_seed(character_id, gender, face, character_name)

        # V1.2 Character Identity Layer
        archetype = detect_archetype(character_name)
        archetype_pose_expr = get_archetype_prompt(archetype)
        hair = get_hair_prompt(gender, archetype)
        facial_features = get_facial_features(gender)

        char_lock = CharacterLock(
            character_id=character_id,
            character_name=character_name,
            gender=gender,
            face=face,
            outfit=outfit,
            seed=seed,
            hair=hair,
        )

        self._characters[character_id] = char_lock
        self._save()
        return char_lock

    def get_character(self, character_id: str) -> Optional[CharacterLock]:
        """获取已注册的角色"""
        return self._characters.get(character_id)

    def get_primary_character(self) -> Optional[CharacterLock]:
        """获取主角色（第一个注册的角色）"""
        if self._primary_character:
            return self._characters.get(self._primary_character)
        return None

    def get_or_create_for_shot(
        self,
        character_id: str,
        character_name: str,
        genre: str = "穿越复仇",
    ) -> CharacterLock:
        """获取或创建角色锁定 - 用于镜头编译"""
        existing = self.get_character(character_id)
        if existing:
            return existing

        # 新角色，注册
        return self.register_character(character_id, character_name, genre)

    def has_characters(self) -> bool:
        """是否有已注册的角色"""
        return len(self._characters) > 0

    def clear(self):
        """清除所有角色"""
        self._characters = {}
        self._primary_character = None
        if self.characters_file.exists():
            self.characters_file.unlink()


def create_project_registry(project_id: str, output_dir: Optional[Path] = None) -> ProjectCharacterRegistry:
    """创建项目级角色注册表"""
    return ProjectCharacterRegistry(project_id, output_dir)
