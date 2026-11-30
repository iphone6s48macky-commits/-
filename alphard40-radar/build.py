#!/usr/bin/env python3
"""アルファード40系 レーダー探知機取付 — 施工紹介リール

python3 build.py  →  alphard40_radar.mp4 / .xml / media/
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "macky_reel"))
import reel as R

P = lambda n: os.path.join(HERE, "src", n)

scenes = [
    # 1. タイトル (ナンバー端をモザイク)
    dict(label="title", dur=3.0, zoom=(1.0, 1.06), anim="static",
         plate=R.photo_plate(P("photo_1.jpg"), fx=0.6, fy=0.55,
                             blur_boxes=[(1420, 1430, 1500, 1660)]),
         overlay=R.title_overlay("ALPHARD 40系", ["新型アルファードに", "レーダー探知機を", "付けてみた"],
                                 "ユピテル SUPER CAT ZK3200")),
    # 2. 使用製品
    dict(label="product", dur=2.5, zoom=(1.06, 1.0),
         plate=R.photo_plate(P("photo_2.jpg"), mode="fit", fy=0.55),
         overlay=R.caption_overlay("使用したのはユピテル製", "SUPER CAT ZK3200", y=300)),
    # 3. 製品説明カード
    dict(label="card", dur=3.0, zoom=(1.0, 1.0),
         plate=R.card_plate(P("photo_2.jpg"), (0, 470, 1460, 1530)),
         overlay=R.card_overlay("ZK3200 とは", "レーザー × レーダー × GPS 探知機",
                                points=["レーザー式の取締りにも対応", "GPSで取締ポイントを警告"])),
    # 4. 取付完了
    dict(label="done", dur=3.0, zoom=(1.0, 1.06),
         plate=R.photo_plate(P("photo_3.jpg"), mode="fit", fy=0.47),
         overlay=R.caption_overlay(["取付完了！"], "視界を邪魔しない位置に設置", y=1260)),
    # 5. 起動確認
    dict(label="boot", dur=2.5, zoom=(1.0, 1.08),
         plate=R.photo_plate(P("photo_4.jpg"), mode="fit", fy=0.47),
         overlay=R.caption_overlay("起動確認 OK", "SUPER CAT ロゴが点灯", y=1260)),
    # 6. エンドカード
    dict(label="end", dur=3.0, zoom=(1.0, 1.0), anim="static",
         plate=R.navy_plate(),
         overlay=R.end_overlay("レーダー・電装品の取付")),
]

out = R.render(scenes, HERE, name="alphard40_radar",
               bgm_cfg=dict(hits=[sum(s["dur"] for s in scenes[:3])],
                            outro=sum(s["dur"] for s in scenes[:5]), seed=23))
print("wrote", out)
