# T12：元モデル（Ceramic Pot）を `cup.blend` に整えた記録 2026/12/12

[T12（元モデルを `.blend` に整え、長さの単位を決める）](../tasks/T12-prepare-blend.md) の作業記録。
**結論：`data/synthetic_cup/cup.blend` を作成し、`inspect_blend.py` で期待どおりの値を確認した。長さの単位はメートルに確定した。**

## 決まったこと

| 項目 | 内容 |
|---|---|
| 長さの単位 | **メートル**（2人で確定。[conventions.md](../conventions.md#長さの単位) に追記） |
| `cup.blend` の受け渡し | **`data/synthetic_cup/` を丸ごと zip にして Discord で送る**（リポジトリには入れない。`data/` は `.gitignore` 済み） |

> **zip には `cup.blend` と `textures/` を必ず一緒に入れる。** `.blend` だけ送ると、テクスチャの相対パスが切れて模様の無い絵になる（下の「詰まった点」3）。

## できあがったもの

| 項目 | 値 |
|---|---|
| ファイル | `data/synthetic_cup/cup.blend`（テクスチャは同じ階層の `textures/`） |
| 元モデル | Ceramic Pot（Poly Haven・CC0）、`.blend` 形式・1K |
| オブジェクト | `ceramic_pot`（MESH）1つ。蓋と本体は1つのメッシュのまま |
| 位置・回転・スケール | `(0, 0, 0)`・`0°`・`(1, 1, 1)`（すべて確定済み） |
| 寸法 | X 0.1764 m・Y 0.1349 m・**Z 0.0999 m** |
| 底面 | 底の中心の頂点が `(0, 0, 0)`＝底面が Z=0、中心が XY の原点 |
| メッシュ | 頂点 1,794・辺 3,686・面 1,890。**Non Manifold 0件**（閉じたメッシュ） |
| Pass Index | 0 のまま（アルファ方式なので使わない → [D-43](../decisions.md#d-43)） |

`tools/inspect_blend.py` の出力：

```
ceramic_pot MESH loc= (0.0, 0.0, 0.0) scale= (1.0, 1.0, 1.0) dim= (0.1764, 0.1349, 0.0999) pass_index= 0
image ceramic_pot_diff.png found=True //textures\ceramic_pot_diff_1k.jpg
image ceramic_pot_metal.png found=True //textures\ceramic_pot_metal_1k.exr
image ceramic_pot_nor_gl.png found=True //textures\ceramic_pot_nor_gl_1k.exr
image ceramic_pot_rough.png found=True //textures\ceramic_pot_rough_1k.exr
```

> 手順書のスクリプトに、**テクスチャが見つかるか（`found=`）を出す数行を足した。** 詰まった点3を検出するため。

## やったこと

1. Poly Haven から Ceramic Pot を `.blend`・1K でダウンロードし、`data/synthetic_cup/` に展開
2. 編集モードで **選択 → 特性で全選択 → 非多様体**。統計オーバーレイで **0 / 1,794** を確認
3. オブジェクトモードで **`Ctrl+A` → スケール**（元のスケール 0.1 を確定）→ 高さが 0.0372 m になった
4. **`S` → `2.688` → `Enter`** で高さ 0.1 m に拡大し、もう一度 **`Ctrl+A` → スケール**
5. 底の中心の頂点を選び、`N` パネルで座標が `(0, 0, 0)` であることを確認（元から原点が底の中心にあったので、手順書の「Origin to Geometry」は**実行しなかった**）
6. **名前を付けて保存**で `data/synthetic_cup/cup.blend`。元のファイルは `data/synthetic_cup/copy/` に退避
7. `ceramic_pot_1k.blend/textures/` を `data/synthetic_cup/textures/` にコピー
8. `blender -b data\synthetic_cup\cup.blend -P tools\inspect_blend.py` で確認

## 詰まった点

| # | 症状 | 原因 | 対処 |
|---|---|---|---|
| 1 | 展開したら `ceramic_pot_1k.blend` が**フォルダ**になっていて、`.blend` はその中にあった | Poly Haven の zip の構成（フォルダ名に `.blend` が付いている） | 作業後に「名前を付けて保存」で1つ上の `data/synthetic_cup/` に `cup.blend` として保存した |
| 2 | スケールを確定したら、**高さが 3.7 cm** になった | 元モデルのオブジェクトのスケールが `0.1` だった。確定すると、メッシュの実寸がそのまま出る | `S` で 0.1 ÷ 0.0372 ≈ **2.688 倍**して、もう一度確定。**寸法 Z の欄に 0.1 を直接打つのは不可**（Z だけ伸びて縦長になる） |
| 3 | `inspect_blend.py` で、テクスチャ4枚が **`found=False`** | `.blend` はテクスチャを**自分からの相対パス**（`//textures\...`）で探す。保存場所を変えたのに、`textures/` が元のフォルダに残っていた | `Copy-Item -Recurse data\synthetic_cup\ceramic_pot_1k.blend\textures data\synthetic_cup\textures` で `cup.blend` の隣にコピー |
| 4 | 1回目の拡大のあと、スケールが `2.688` のまま残っていた | `S` で拡大したあとの `Ctrl+A` を忘れた。**寸法は合っているので見た目では気づけない** | `Ctrl+A` → スケール。**拡大縮小のたびに確定する**。`inspect_blend.py` の `scale=` で必ず確認する |

## 学んだこと

- **非多様体の確認は、目で見ず数字で見る。** 統計オーバーレイ（オーバーレイ ▼ → 統計）を出しておくと、`選択数 / 総数` で0件かどうかが一目で分かる
- **頂点 − 辺 + 面 で形の検算ができる。** 1,794 − 3,686 + 1,890 = −2 ＝「穴のない閉じた面に輪っかが2つ」で、取っ手2つと一致した
- **「寸法が合っている」と「スケールが 1」は別物。** `gt_mesh.ply` はメッシュの座標を書き出すので、スケールが残っていると座標がずれる
- **`.blend` を別の場所に保存し直すときは、外部ファイル（テクスチャ）がどこにあるかも一緒に考える。** 「相対パスを再マップ」は `.blend` 側のパスを書き換えるだけで、テクスチャ自体は動かさない

## 関連ファイル

- タスク手順書：[docs/tasks/T12-prepare-blend.md](../tasks/T12-prepare-blend.md)
- 確認スクリプト：[tools/inspect_blend.py](../../tools/inspect_blend.py)
- モデルの候補と採用結果：[docs/notes/model-candidates.md](model-candidates.md)
- 長さの単位：[docs/conventions.md](../conventions.md#長さの単位)
- Blender CLI の入口：[docs/notes/blender-entry.md](blender-entry.md)
