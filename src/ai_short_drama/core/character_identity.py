"""Character Identity Layer - V1.2

Rich character identity beyond basic gender/lock.
Provides archetype, face_seed, hair, facial_features for prompt injection.
"""
import hashlib
from dataclasses import dataclass, field
from typing import Optional


# Character archetypes for role-based prompt injection
ARCHETYPES = {
    "hero": {
        "keywords": ["冒险者", "骑士", "侠客", "剑客", "将军"],
        "pose": "heroic pose, standing tall, confident stance",
        "expression": "determined expression, fierce eyes",
    },
    "villain": {
        "keywords": ["魔", "妖", "邪", "反派"],
        "pose": "menacing pose, imposing stance",
        "expression": "evil grin, sinister expression",
    },
    "love_interest": {
        "keywords": ["女主", "女主播", "仙女", "公主"],
        "pose": "elegant pose, graceful stance",
        "expression": "soft expression, gentle smile",
    },
    "mentor": {
        "keywords": ["道长", "王爷", "皇帝", "父亲"],
        "pose": "dignified pose, authoritative stance",
        "expression": "wise expression, calm demeanor",
    },
    "victim": {
        "keywords": ["嫌疑人", "囚犯"],
        "pose": "submissive pose, defeated stance",
        "expression": "worried expression, fearful eyes",
    },
    "neutral": {
        "keywords": [],
        "pose": "neutral pose, natural stance",
        "expression": "neutral expression",
    },
}

# Hair style presets by gender and archetype
HAIR_PRESETS = {
    "1girl": {
        "hero": "flowing long hair, windswept, battle-ready",
        "villain": "dark flowing hair, mysterious aura",
        "love_interest": "elegant updo hair, hair ornament, beauty",
        "mentor": "elaborate hairstyle, ancient fashion",
        "neutral": "long straight hair, neat appearance",
    },
    "1boy": {
        "hero": "short military haircut, disciplined",
        "villain": "dark messy hair, wild appearance",
        "love_interest": "neat hairstyle, refined appearance",
        "mentor": "distinguished hair, wise appearance",
        "neutral": "short casual hair, natural appearance",
    },
    "1adult": {
        "hero": "practical haircut, adventurer style",
        "villain": "dark hair, sinister appearance",
        "love_interest": "neat appearance, well-groomed",
        "mentor": " dignified hairstyle, authoritative",
        "neutral": "casual hairstyle, natural appearance",
    },
}

# Facial feature descriptors
FACIAL_FEATURES = {
    "1girl": [
        "delicate facial features, soft contours",
        "high cheekbones, refined bone structure",
        "clear skin, healthy complexion",
    ],
    "1boy": [
        "strong facial features, angular contours",
        "sharp jawline, masculine bone structure",
        "bold features, confident look",
    ],
    "1adult": [
        "mature facial features, balanced contours",
        "natural appearance, unremarkable features",
    ],
}


def detect_archetype(character_name: str) -> str:
    """Detect character archetype from name"""
    if not character_name:
        return "neutral"

    for archetype, data in ARCHETYPES.items():
        for kw in data["keywords"]:
            if kw in character_name:
                return archetype
    return "neutral"


def get_archetype_prompt(archetype: str) -> str:
    """Get archetype-specific pose and expression prompt"""
    if archetype in ARCHETYPES:
        data = ARCHETYPES[archetype]
        return f"{data['pose']}, {data['expression']}"
    return ""


def get_hair_prompt(gender: str, archetype: str) -> str:
    """Get hair description for gender and archetype"""
    gender_hair = HAIR_PRESETS.get(gender, HAIR_PRESETS["1adult"])
    return gender_hair.get(archetype, gender_hair["neutral"])


def get_facial_features(gender: str) -> str:
    """Get facial feature descriptor for gender"""
    features = FACIAL_FEATURES.get(gender, FACIAL_FEATURES["1adult"])
    import random
    return random.choice(features)


def generate_face_seed(character_id: str, character_name: str, gender: str) -> str:
    """Generate deterministic face seed for consistent face rendering"""
    seed_input = f"face:{character_id}:{character_name}:{gender}"
    return hashlib.md5(seed_input.encode()).hexdigest()[:8]


@dataclass
class CharacterIdentity:
    """V1.2 Character Identity - Rich character description"""
    character_id: str
    character_name: str
    gender: str  # 1girl, 1boy, 1adult
    archetype: str = "neutral"

    # Face consistency
    face_seed: str = ""  # seed: XXXXXXXX
    face: str = ""  # detailed face description

    # Appearance
    hair: str = ""  # hair style description
    facial_features: str = ""  # bone structure, skin
    outfit: str = ""  # genre-aware costume
    age: str = ""  # young, middle-aged, etc.

    # Archetype behavior
    pose: str = ""
    expression: str = ""

    def build_identity_prompt(self, include_seed: bool = True) -> str:
        """Build full character identity prompt for image generation"""
        parts = []

        # Gender first
        parts.append(self.gender)

        # Outfit
        if self.outfit:
            parts.append(self.outfit)

        # Hair
        if self.hair:
            parts.append(self.hair)

        # Facial features
        if self.facial_features:
            parts.append(self.facial_features)

        # Face seed for consistency
        if include_seed and self.face_seed:
            parts.append(f"seed: {self.face_seed}")

        # Pose
        if self.pose:
            parts.append(self.pose)

        # Expression
        if self.expression:
            parts.append(self.expression)

        return ", ".join(filter(None, parts))

    def build_face_prompt(self) -> str:
        """Build face-only prompt for detail shots"""
        parts = [self.gender, self.face]
        if self.face_seed:
            parts.append(f"seed: {self.face_seed}")
        return ", ".join(filter(None, parts))
