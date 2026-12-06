# kkt-labs ロゴ

縦棒（白）と「く」の字（マリーゴールド）で小文字の k を表したシンボルと、「kkt-labs」の文字を組み合わせたロゴ。

## ファイル

| ファイル | 用途 |
|---|---|
| `png/avatar-1000.png` | SNS・GitHub のアイコン（正方形・1000px）。各サービスが円や角丸に切り抜いて表示する |
| `png/avatar-400.png` | 上と同じ絵の 400px 版 |
| `png/symbol-rounded-512.png` | 角丸のシンボル（角の外は透明）。資料や Web ページに置くとき |
| `png/logo-on-light.png` | 横長のロゴ。白・明るい背景用（背景透明・高さ 240px） |
| `png/logo-on-dark.png` | 横長のロゴ。暗い背景用（背景透明・高さ 240px） |
| `svg/symbol.svg` | `avatar-*.png` の元データ |
| `svg/symbol-rounded.svg` | `symbol-rounded-512.png` の元データ |
| `svg/logo-on-light.svg` / `svg/logo-on-dark.svg` | 横長のロゴの元データ |
| `svg/mark-on-dark.svg` | シンボルの記号部分だけ（背景透明）。暗い背景用 |

拡大して使うとき、印刷するときは SVG を使う。

## 色

| 名前 | 値 | 使う所 |
|---|---|---|
| ネイビー | `#16233F` | 地色、明るい背景でのロゴの文字 |
| マリーゴールド | `#FFB547` | k の「く」の字 |
| ホワイト | `#FFFFFF` | k の縦棒、暗い背景でのロゴの文字 |

## 書体

[Plus Jakarta Sans](https://fonts.google.com/specimen/Plus+Jakarta+Sans)（SIL Open Font License 1.1）。ロゴの文字は「kkt」を ExtraBold（800）、「-labs」を Medium（500）、字間 -0.02em で組み、図形に変換してある。

## 使い方

- 白・明るい背景には `logo-on-light`（ネイビーの角丸タイル入り）を使う。マリーゴールドは白地とのコントラストが低いため、明るい背景ではタイルに入れた形で置く
- 暗い背景には `logo-on-dark` か `mark-on-dark` を使う
- 色・縦横比・文字と記号の配置は変えずに使う

## 作り直す

色や形を変えるときは `src/build_svgs.py` の定数を直し、SVG と PNG を書き出し直す。コマンドは `brand/` で実行する。

```bash
# 準備（初回のみ）
python3 -m venv .venv && .venv/bin/pip install fonttools uharfbuzz
curl -sSL -o PlusJakartaSans.ttf "https://github.com/google/fonts/raw/main/ofl/plusjakartasans/PlusJakartaSans%5Bwght%5D.ttf"

# SVG を書き出す
.venv/bin/python src/build_svgs.py PlusJakartaSans.ttf svg

# PNG を書き出す（macOS の Google Chrome を使う）
./src/render_png.sh
```
