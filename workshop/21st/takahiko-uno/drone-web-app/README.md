# Drone Web App

ドローンを Web ブラウザから操作できる最小構成のアプリケーションです。
ブラウザ上で機体へ接続し、状態をリアルタイムに確認しながら、アーム / 離陸 / 着陸 /
モード変更 / 指定座標への移動（GoTo）を実行できます。

## 機能一覧

- 機体への接続（接続ボタン契機。ページを開いただけでは接続しません）
- アーム / ディスアーム
- 離陸（目標高度指定）/ 着陸
- モード変更（`GUIDED` / `AUTO` / `RTL` / `LOITER` / `STABILIZE`）
- GoTo（緯度・経度・高度を指定して移動）
- リアルタイム状態表示（接続 / アーム / モード / 緯度 / 経度 / 高度 / ヘディング）
- 地図表示（Leaflet + OpenStreetMap）— 機体位置マーカー、飛行軌跡、地図中心の追従

## 技術スタック

- バックエンド: Python + FastAPI + WebSocket
- MAVLink 通信: pymavlink
- フロントエンド: 素の HTML + JavaScript + CSS（ビルドツール不要）
- 地図: Leaflet + OpenStreetMap タイル

## 2つの版（同一アプリ・接続方式だけ異なる）

同じ Web アプリを、動かす環境に合わせて 2 つのエントリポイントで用意しています。
フロントエンド・機能は共通で、違いは MAVLink の接続方式だけです。

| ファイル | 用途 | 接続先 |
| --- | --- | --- |
| `backend/main_sitl.py` | ローカル PC で SITL に直結 | `tcp:127.0.0.1:5762` 固定 |
| `backend/main.py` | BlueOS Extension / 汎用 Docker | 環境変数 `MAV_ENDPOINT`（既定 `udpout:host.docker.internal:14550`）。MAVLink Router 経由の発生源選別に対応 |

## 前提条件

- Python 3.7 以上（ローカル起動の場合）
- 対象機体 / SITL が MAVLink を出力していること

## 起動手順

### A. ローカル SITL（`tcp:127.0.0.1:5762`）

```bash
cd backend
pip install -r requirements.txt
uvicorn main_sitl:app --port 9999 --reload
```

SITL を `tcp:127.0.0.1:5762` で待ち受けさせてから、ブラウザで <http://127.0.0.1:9999/> を開きます。

### B. 汎用 Docker（任意の環境）

```bash
# リポジトリ直下（Dockerfile のある drone-web-app/）で
docker build -t drone-web-app .

# 接続先を MAV_ENDPOINT で指定して起動（例）
docker run --rm -p 9999:9999 \
  --add-host host.docker.internal:host-gateway \
  -e MAV_ENDPOINT=udpout:host.docker.internal:14550 \
  drone-web-app
```

`MAV_ENDPOINT` を変えるだけで SITL・実機・Router など任意の接続先に対応できます。
ブラウザで <http://127.0.0.1:9999/> を開きます。

### C. BlueOS Extension

公開イメージ `tuno68k/drone-web-app:latest`（linux/amd64 + linux/arm64）を、
BlueOS の Extensions → Create from scratch でインストールします。詳細は
[21st_Uno_DetailedManual.md](21st_Uno_DetailedManual.md) を参照。

| 項目 | 値 |
| --- | --- |
| Identifier | `tuno68k.drone-web-app` |
| Image | `tuno68k/drone-web-app` / tag `latest` |
| Permissions | `{"ExposedPorts":{"9999/tcp":{}},"HostConfig":{"PortBindings":{"9999/tcp":[{"HostPort":"9999"}]},"ExtraHosts":["host.docker.internal:host-gateway"]}}` |

起動後、`http://<機体IP>:9999/` を新規ウィンドウで開きます。

## 使い方

1. SITL を起動しておく（`tcp:127.0.0.1:5762` で待ち受け）。
2. サーバーを起動し、`http://127.0.0.1:9999/` を開く。
3. 「接続」ボタンを押して機体に接続する。
4. ステータスパネルで接続 / アーム / モードなどがリアルタイム更新されることを確認する。
5. 「アーム」→ 離陸高度を入力して「離陸」→ 地図やステータスで状態を確認。
6. モードを選んで「設定」、緯度・経度・高度を入力して「GoTo」、必要に応じて「着陸」。

> `takeoff` / `goto` は実行前に自動で `GUIDED` への切替を試みます（最大 5 秒待機）。
