"""synthetic データセットを Blender で生成する（G2）。

使い方（リポジトリのルートで）:
    blender -b data/synthetic_cup/cup.blend -P tools/blender_render.py -- \
        --out data/synthetic_cup --views 20 --width 640 --height 480

Blender 内蔵 Python で動く。依存は bpy と numpy のみ（計画書 §7-4）。
"""

import argparse
import sys
from pathlib import Path

import bpy
from mathutils import Matrix
import numpy as np

# recon3d は Blender の Python には入っていないので、src/ を検索パスに足す。
# io/cameras.py・io/coords.py・synth/turntable.py は標準ライブラリと numpy だけで書いてあるので読める。
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from recon3d.io.cameras import CameraSet, View, save_cameras, validate  # noqa: E402
from recon3d.io.coords import blender_to_opencv_rt  # noqa: E402
from recon3d.synth.turntable import camera_pose, intrinsics  # noqa: E402


def parse_args() -> argparse.Namespace:
    # Blender 自身の引数と混ざらないよう、"--" より後ろだけを読む。
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--views", type=int, default=20)
    p.add_argument("--width", type=int, default=640)
    p.add_argument("--height", type=int, default=480)
    return p.parse_args(argv)


def setup_render(scene, width: int, height: int) -> None:
    """レンダリング設定。T11 の決定（D-43）と計画書 §7-6 に従う。"""
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.resolution_percentage = 100
    scene.view_settings.view_transform = "Standard"   # 色管理の影響を消す（D-20）
    scene.render.dither_intensity = 0.0               # ディザを切る
    # T11の結果より
    scene.render.engine = "BLENDER_EEVEE"              # D-43
    scene.eevee.taa_render_samples = 20
    scene.render.film_transparent = True               # 背景を透明にする（アルファ方式の本体）
    scene.render.use_compositing = False               # コンポジタは使わない（D-43）
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"    # A（アルファ）も保存する
    # 周り全体から白い光で均一に照らす
    background = scene.world.node_tree.nodes["Background"]
    background.inputs["Color"].default_value = (1.0, 1.0, 1.0, 1.0)   # 白（R, G, B, A）
    background.inputs["Strength"].default_value = 1.0                 # 光の強さ


def intrinsics_from_blender(cam_data, width: int, height: int) -> dict:
    """Blender のカメラ設定を数値で取り出し、計算は turntable.intrinsics に任せる。"""
    return intrinsics(
        focal_mm=cam_data.lens,
        sensor_width_mm=cam_data.sensor_width,
        sensor_height_mm=cam_data.sensor_height,
        sensor_fit=cam_data.sensor_fit,
        width=width,
        height=height,
    )


def render_view(scene, image_path: Path, mask_path: Path) -> None:
    """1視点分の画像とマスクを出す。マスクの出し方は D-43 に従う。"""
    # 写真を撮って保存する
    path = str(image_path.resolve())
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)

    # 撮った写真を読み込んでAだけ取り出す
    img = bpy.data.images.load(path)
    w, h = img.size
    pixels = np.array(img.pixels[:]).reshape(h, w, 4)
    mask = pixels[..., 3] >= 0.5      # ポットの所は True、背景は False

    # マスク画像を作る
    out = np.ones((h, w, 4), dtype=np.float32)
    out[..., 0] = mask   # R
    out[..., 1] = mask   # G
    out[..., 2] = mask   # B

    # マスク画像を保存する
    mask_img = bpy.data.images.new("mask", width=w, height=h)
    mask_img.pixels = out.ravel()
    mask_img.filepath_raw = str(mask_path.resolve())
    mask_img.file_format = "PNG"
    mask_img.save()

    # 使い終わった画像をメモリから消す
    bpy.data.images.remove(img)
    bpy.data.images.remove(mask_img)


def export_gt_mesh(obj, path: Path) -> None:
    """被写体の真値メッシュを .ply で出す（世界座標・単位は T12 で決めたもの）。"""
    # 全部の選択を解除
    bpy.ops.object.select_all(action="DESELECT")
    # 対象のobjだけを選択
    obj.select_set(True)
    # 選択したものを書き出す
    bpy.ops.wm.ply_export(
        filepath = str(path.resolve()),
        export_selected_objects = True,
        export_uv = False,                  # 頂点を増えないようにする
        )


def main() -> None:
    args = parse_args()
    (args.out / "images").mkdir(parents=True, exist_ok=True)
    (args.out / "masks").mkdir(parents=True, exist_ok=True)
    scene = bpy.context.scene
    setup_render(scene, args.width, args.height)

    # カメラを作る
    cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    position, rotation = camera_pose(0)
    pose = np.eye(4)            # 4×4 の単位行列
    pose[:3, :3] = rotation     # 左上の 3×3 に回転
    pose[:3, 3] = position      # 右の列に位置
    cam.matrix_world = Matrix(pose)

    render_view(scene, args.out / "images" / "img_000.png", args.out / "masks" / "img_000.png")
    export_gt_mesh(bpy.data.objects["ceramic_pot"], args.out / "gt_mesh.ply")
    print("ここまで完了")

    # TODO: 視点ごとに camera_pose → レンダリング → R, t を記録
    #   R, t は blender_to_opencv_rt(...) を通す（座標変換を他の場所に書かない: 規約 D-11）
    # TODO: CameraSet を組み、source="turntable_gt" で save_cameras()、その前に validate()


if __name__ == "__main__":
    main()
