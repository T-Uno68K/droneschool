# drone-web-app – BlueOS Extension化　提出用説明書

## 成果物一覧

### Docker イメージ
- `tuno68k/drone-web-app:latest`

### リポジトリ
- `tuno68k/drone-web-app`（status: active）
- https://hub.docker.com/r/tuno68k/drone-web-app/tags

### タグ
- `latest` のみ

### 公開設定
- パブリック公開（is_private: false）
- Docker Hub アカウント不要で pull 可能

### マルチアーキ対応
- `linux/amd64`
- `linux/arm64`  
  （OCI image index）

### ソースコード
- `workshop/21st/takahiko-uno/drone-web-app/`
- ブランチ: `21st_takahiko-uno`

### ソースコード構成（同一アプリ・接続方式だけ異なる2版）
フロントエンドと機能は共通で、MAVLink の接続方式だけを環境変数で切り替える
1コードベース設計。動かす環境に合わせて次の2つのエントリポイントを用意している。

| ファイル | 用途 | 接続先 |
| --- | --- | --- |
| `backend/main_sitl.py` | ローカル PC で SITL に直結 | `tcp:127.0.0.1:5762` 固定 |
| `backend/main.py` | BlueOS Extension / 汎用 Docker | 環境変数 `MAV_ENDPOINT`（既定 `udpout:host.docker.internal:14550`）。MAVLink Router 経由の発生源選別に対応 |

`main.py` は `MAV_ENDPOINT` を変えるだけで SITL・実機・Router など任意の接続先に
対応でき、同じイメージがローカル Docker でも BlueOS でも動く（＝色々な環境で動くアプリ）。
ローカルでの各環境の起動手順は `README.md` を参照。

---

## BlueOS の起動と準備（以下テキスト通り）

1. BlueOS をインストールした RasPi を起動  
2. RasPi を WiFi に接続（接続先略）  
3. PC から RasPi のホットスポットへ接続  
   - SSID: `BlueOS(固有ID)`  
   - pass: `blueosap`  
4. PC ブラウザから `192.168.42.1` にアクセス  
5. AutoPilot Firmware メニュー → **CHANGE BOARD** → **Manual** に変更

---

## BlueOS への「drone-web-app」インストール

BlueOS → Extensions → Installed → 「+」 → Create from scratch  
以下を入力：

| 項目                 | 値                    |
| -------------------- | --------------------- |
| Extension Identifier | tuno68k.drone-web-app |
| Extension Name       | Drone Web App         |
| Docker image         | tuno68k/drone-web-app |
| Docker tag           | latest                |

---

## Custom settings（Permissions JSON）
（テキスト通り）
```json
{
  "ExposedPorts": { "9999/tcp": {} },
  "HostConfig": {
    "PortBindings": { "9999/tcp": [{ "HostPort": "9999" }] },
    "ExtraHosts": ["host.docker.internal:host-gateway"]
  }
}
```

---

## 確認手順

### SITL の起動
	1. WSL上からSITLを起動
	sim_vehicle.py -v ArduCopter -L Kawachi --out udp:192.168.42.1:14551
	コンソールに STABILIZE> が表示されるのを確認
	
起動・動作確認
	1. インストール後、左メニューに追加された「Drone Web App」を起動。
	2. BlueOS メニューの拡張アイコン、または  http://192.168.42.1:9999/ をブラウザで開く
	3. 画面の 「接続」 ボタンで機体(Copter)へ接続 → HEARTBEAT 検出後にテレメトリ・地図(Leaflet)・ARM/モード情報を表示
	
飛行手順
	1. 「アーム」ボタンを押下
	2. 離陸高度を入力し（デフォルト10ｍ）「離陸」ボタンを押下
	3. 地図上の任意の場所をクリックし「GoTo」ボタンで指示位置まで飛行する
	
拡張した機能
	• ボタン操作音の追加
	• 飛行中に１秒毎に「ピ」音を発する機能の追加
	
前提・注意
	• 対象機体: ArduPilot Copter。
	• MAVLink 接続先はデフォルト udpout:host.docker.internal:14550(BlueOS の MAVLink エンドポイント経由)。変更する場合は環境変数 MAV_ENDPOINT で上書き可能。
	• ポート 9999 が機体側で空いている必要があります。

