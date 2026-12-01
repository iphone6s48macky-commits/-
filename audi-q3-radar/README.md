# Audi Q3 S line — レーダー探知機取付（シネマティック版・25秒）

高級感・シネマ風の特別版。BPM100 の拍にカットを合わせ、起動ロゴの点灯にヒットを同期。

| 秒 | カット | テロップ |
|---|---|---|
| 0.0–2.4 | フォーシルバーリングス | MACKY'S CAR SHOP PRESENTS / AUDI Q3 |
| 2.4–4.8 | フロント（光のスイープ） | RADAR DETECTOR / レーダー探知機 取付 |
| 4.8–6.6 | 製品箱 × S line | Yupiteru / SUPER CAT ZK3200 |
| 6.6–7.8 | 製品箱 × ホイール | 01 DEVICE ／ LASER × RADAR × GPS |
| 7.8–9.6 | 取付前 | 02 BEFORE ／ 純正の美しさは、そのままに。 |
| 9.6–11.4 | ミラー裏配線 | 03 INSTALL ／ HIDDEN WIRING ／ 配線は、すべて見えない場所へ。 |
| 11.4–13.2 | Aピラー配線 | A-PILLAR ROUTING ／ Aピラーの内側を通して、美しく。 |
| 13.2–18.0 | 起動動画（16.2秒でロゴ点灯） | 04 POWER ON ／ STARTING UP → POWER ON / 起動確認 |
| 18.0–19.8 | コンパス画面 | READY TO DRIVE / 走り出す準備、完了。 |
| 19.8–22.2 | 完成 | 05 FINISH ／ INSTALLED / ミラー横に、スマートに。 |
| 22.2–25.2 | エンドカード | macky's car shop / ご予約・ご相談は / プロフィールのリンクから / 対応エリア：大阪府全域 |

- `audi_q3_radar.mp4` … 完成版（BGM のみ、-14 LUFS）
- `audi_q3_radar.xml` … Premiere Pro 用（V1 写真プレート＋起動クリップ / V2 テロップ PNG / A1 BGM）
  ※ 字間アニメ・光のスイープ・フラッシュ・グレインは MP4 のみ。XML は差し替え・微調整用の素材構成です
- 再生成：`python3 build.py`（約12分）／確認用：`python3 build.py --preview`
- エンジン：`../macky_reel/cine.py`（映像）、`../macky_reel/bgm_cine.py`（BGM）

## 無料フォント版（Cinzel）
- `audi_q3_radar_cinzel.mp4` … 英字見出しを **Cinzel**（SIL OFL・無料）に変えた版。Aviano に近づけるため横に15%伸ばし、サイズ85%・字間75%に調整。アニメーションは元の版と同じ
- 再生成：`python3 build.py --cinzel`（確認用：`--cinzel --preview`）
- 本物の Aviano を使う場合は `premiere_aviano/README.md` の手順で
