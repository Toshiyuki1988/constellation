# tools(PC で動かす試作。アプリ本体からは読み込まない)

作業場所は `D:\Constellation_V2\`。ここにはプログラムの控えだけを置く(写真・文字起こし・地図データ・出力は入れない)。

- `ndlocr/`: 写真フォルダを `読み取り.cmd` に落とすと文字起こしし、野帳・星図・キャンバスを作る。
  別に NDLOCR-Lite(国立国会図書館。コードは CC BY 4.0、同梱モデルには Meta DINOv3 License も適用)と Python、Pillow が必要。
- `kyoto-map/`: 京都の絵地図と迷宮。順に `fetch.py` → `list.py リスト.xlsx` → `geocode.py` → `build.py`。
  地図データは OpenStreetMap(ODbL、表示を消さない)。`build.py` は文字起こしの出力フォルダを参照する。
- `kyoto-map/mock/`: Map2026 の見た目のモック。`D:\Constellation_V2\kyoto-map\mock\` で `build.py`(4 案)、`make_ab.py`(白図+星座)を実行する。道路のデータ `raw_road.json`(OpenStreetMap)が別に必要。
