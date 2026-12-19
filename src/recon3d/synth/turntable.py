"""回転台を模した撮影の、カメラの位置・向きと内部パラメータの計算（G2）。

tools/blender_render.py（Blender 内蔵 Python）と pytest の両方から import する。
そのため bpy を import せず、numpy と標準ライブラリだけで書く（計画書 §7-4）。
"""

import numpy as np


def camera_pose(angle_deg: float) -> tuple[np.ndarray, np.ndarray]:
    """
    回転角から、Blender のカメラの位置・向きを決める。

    世界座標は「+Z が上・原点は回転台の中心」（計画書 §4-1）。
    カメラは原点のまわりを一定の高さで回り、(0, 0, 0.05) を見る。

    Returns:
        カメラの位置（m、形は (3,)）と、カメラ→世界の回転行列（形は (3, 3)）。
        行列の列は、左から順にカメラの右・上・後ろ。
    """

    RADIUS_M = 0.5    # カメラまでの水平距離（m）
    HEIGHT_M = 0.3    # カメラの高さ（m）
    theta = np.deg2rad(angle_deg)

    view_point = np.array([0.0, 0.0, 0.05])
    camera_point = np.array([RADIUS_M * np.cos(theta), RADIUS_M * np.sin(theta), HEIGHT_M])

    view_front_vec = view_point - camera_point
    view_front_vec = view_front_vec / np.linalg.norm(view_front_vec)

    view_right_vec = np.cross(view_front_vec, np.array([0.0, 0.0, 1.0]))
    view_right_vec = view_right_vec / np.linalg.norm(view_right_vec)
    
    view_up_vec = np.cross(view_right_vec, view_front_vec)
    view_up_vec = view_up_vec / np.linalg.norm(view_up_vec)

    camera_vec = np.column_stack([view_right_vec, view_up_vec, -view_front_vec])

    return camera_point, camera_vec


def intrinsics(
    focal_mm: float,
    sensor_width_mm: float,
    sensor_height_mm: float,
    sensor_fit: str,
    width: int,
    height: int,
) -> dict:
    """焦点距離（mm）とセンサーの大きさ（mm）から fx, fy, cx, cy（ピクセル）を出す。

    sensor_fit は Blender の値のまま "AUTO" / "HORIZONTAL" / "VERTICAL" を受け取る。

    TODO: ここも導出。ピクセル単位の焦点距離は何と何の比で決まるか。
    センサーフィット（sensor_fit）が AUTO のときの扱いに注意。
    """
    raise NotImplementedError
