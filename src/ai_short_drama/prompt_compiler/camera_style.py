"""镜头语言风格"""


from ..models.storyboard import ShotType, CameraMovement


class CameraStyle:
    """镜头语言风格"""

    # 镜头类型映射
    SHOT_TYPE_MAP = {
        ShotType.EXTREME_CLOSE_UP: "extreme close-up, detail focus, facial closeup",
        ShotType.CLOSE_UP: "close-up shot, portrait, head and shoulders",
        ShotType.MEDIUM: "medium shot, waist up, standard framing",
        ShotType.LONG: "long shot, full body, establishing view",
        # Patch B: 强化 wide shot
        ShotType.ESTABLISHING: "establishing shot, wide angle, full body, wide cinematic framing, environment visible, room visible, scene setting",
        ShotType.POV: "first person perspective, POV shot, subjective camera",
        ShotType.INSERT: "insert shot, detail shot, object focus",
    }

    # 镜头运动映射
    CAMERA_MOVEMENT_MAP = {
        CameraMovement.STATIC: "static camera, fixed frame",
        CameraMovement.PAN: "camera panning, horizontal movement",
        CameraMovement.TILT: "camera tilting, vertical movement",
        CameraMovement.DOLLY: "camera dolly movement, tracking shot",
        CameraMovement.TRACKING: "tracking shot, following subject",
        CameraMovement.ZOOM_IN: "zoom in, push in, focus on subject",
        CameraMovement.ZOOM_OUT: "zoom out, pull back, reveal environment",
    }

    @classmethod
    def get_shot_type_prompt(cls, shot_type: ShotType) -> str:
        """获取镜头类型 prompt"""
        return cls.SHOT_TYPE_MAP.get(shot_type, "medium shot")

    @classmethod
    def get_camera_movement_prompt(cls, movement: CameraMovement) -> str:
        """获取镜头运动 prompt"""
        return cls.CAMERA_MOVEMENT_MAP.get(movement, "static camera")

    @classmethod
    def build_camera_prompt(cls, shot_type: ShotType, movement: CameraMovement) -> str:
        """构建完整镜头语言 prompt"""
        shot_prompt = cls.get_shot_type_prompt(shot_type)
        movement_prompt = cls.get_camera_movement_prompt(movement)
        return f"{shot_prompt}, {movement_prompt}"


def build_camera_prompt(shot_type: ShotType, movement: CameraMovement) -> str:
    """构建镜头语言 prompt"""
    return CameraStyle.build_camera_prompt(shot_type, movement)
