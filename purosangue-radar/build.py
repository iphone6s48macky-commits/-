#!/usr/bin/env python3
"""Ferrari Purosangue レーダー探知機取付 — 施工紹介リール

python3 build.py  →  purosangue_radar.mp4 / .xml / media/
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "macky_reel"))
import reel as R

P = lambda n: os.path.join(HERE, "src", n)
GRAY = (95, 95, 100)

scenes = [
    # 1. タイトル (左上の他社看板ロゴをモザイク)
    dict(label="title", dur=3.0, zoom=(1.0, 1.06), anim="static",
         plate=R.photo_plate(P("front.jpg"), fx=0.55, fy=0.6,
                             blur_boxes=[(0, 90, 580, 270)]),
         overlay=R.title_overlay("FERRARI", ["PUROSANGUEに", "レーダー探知機を", "付けてみた"],
                                 "Yupiteru SUPER CAT ZK3200")),
    # 2. BEFORE (奥の人物をモザイク)
    dict(label="before", dur=2.5, zoom=(1.0, 1.06),
         plate=R.photo_plate(P("before.jpg"), mode="fit", fy=0.47,
                             blur_boxes=[(1490, 590, 1700, 780)]),
         overlay=R.caption_overlay("取付前", "ミラー周りはこの状態", y=1260,
                                   tag="BEFORE", tag_color=GRAY)),
    # 3. 使用製品
    dict(label="product", dur=2.5, zoom=(1.06, 1.0),
         plate=R.photo_plate(P("box.jpg"), mode="fit", fy=0.55),
         overlay=R.caption_overlay("使用したのはユピテル製", "SUPER CAT ZK3200", y=300)),
    # 4. 製品説明カード
    dict(label="card", dur=3.0, zoom=(1.0, 1.0),
         plate=R.card_plate(P("box.jpg"), (40, 500, 1320, 1430)),
         overlay=R.card_overlay("ZK3200 とは", "レーザー × レーダー × GPS 探知機",
                                points=["レーザー式の取締りにも対応", "GPSで取締ポイントを警告"])),
    # 5. AFTER
    dict(label="after", dur=3.0, zoom=(1.0, 1.06),
         plate=R.photo_plate(P("after.jpg"), mode="fit", fy=0.47),
         overlay=R.caption_overlay(["取付完了！"], "ミラー上にスッキリ設置", y=1260, tag="AFTER")),
    # 6. エンドカード
    dict(label="end", dur=3.0, zoom=(1.0, 1.0), anim="static",
         plate=R.navy_plate(),
         overlay=R.end_overlay("レーダー・電装品の取付")),
]

out = R.render(scenes, HERE, name="purosangue_radar",
               bgm_cfg=dict(hits=[sum(s["dur"] for s in scenes[:4])],
                            outro=sum(s["dur"] for s in scenes[:5]), seed=31))
print("wrote", out)
