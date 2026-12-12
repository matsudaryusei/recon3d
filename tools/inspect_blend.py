"""シーンのオブジェクトと寸法・位置を出力する。T12 の完了判定用。

使い方:
    blender -b data/synthetic_cup/cup.blend -P tools/inspect_blend.py
"""

import os

import bpy

for o in bpy.data.objects:
    print(o.name, o.type,
          "loc=", tuple(round(v, 4) for v in o.location),
          "scale=", tuple(round(v, 4) for v in o.scale),
          "dim=", tuple(round(v, 4) for v in o.dimensions),
          "pass_index=", o.pass_index)

# テクスチャが見つかるか（.blend を別フォルダへ保存し直したときに相対パスが切れていないか）
for img in bpy.data.images:
    if img.source != "FILE":
        continue
    path = bpy.path.abspath(img.filepath)
    print("image", img.name, "found=" + str(os.path.exists(path)), img.filepath)
