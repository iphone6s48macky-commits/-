#!/usr/bin/env python3
"""ダイハツ エッセ ロアボールジョイントブーツ交換 — 施工紹介リール (RAV4 形式)

python3 build.py  →  esse_balljoint_boot.mp4 / .xml / media/
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "macky_reel"))
import reel as R

P = lambda n: os.path.join(HERE, "src", n)
GRAY = (95, 95, 100)

scenes = [
    # 1. タイトル (右下のナンバーをモザイク)
    dict(label="title", dur=3.0, zoom=(1.0, 1.06), anim="static",
         plate=R.photo_plate(P("front.jpg"), fx=0.5, fy=0.45,
                             blur_boxes=[(1370, 1400, 1512, 1760)]),
         overlay=R.title_overlay("DAIHATSU ESSE", ["エッセの", "ロアボールジョイント", "ブーツを交換"],
                                 "足回りのブーツ破れ修理")),
    # 2. 足回り点検
    dict(label="check", dur=2.5, zoom=(1.0, 1.06),
         plate=R.photo_plate(P("overview.jpg"), fx=0.5, fy=0.5),
         overlay=R.caption_overlay("フロントの足回りを点検", "ホイールを外してチェック", y=1260)),
    # 3. BEFORE: 破れたブーツ
    dict(label="before", dur=3.0, zoom=(1.0, 1.10),
         plate=R.photo_plate(P("torn.jpg"), fx=0.3, fy=0.45),
         overlay=R.caption_overlay(["ブーツが破れていました"], "放置すると水や砂が入りガタの原因に",
                                   y=1260, tag="BEFORE", tag_color=GRAY)),
    # 4. 古いブーツを撤去
    dict(label="remove", dur=2.5, zoom=(1.0, 1.08),
         plate=R.photo_plate(P("removed.jpg"), fx=0.35, fy=0.4),
         overlay=R.caption_overlay("古いブーツを取り外し", "グリスを清掃して状態を確認", y=1260)),
    # 5. 使用部品カード
    dict(label="card", dur=3.0, zoom=(1.0, 1.0),
         plate=R.card_plate(P("part.jpg"), (200, 620, 1300, 1560)),
         overlay=R.card_overlay("使用部品", "大野ゴム DC-1635",
                                points=["ロアボールジョイント用ブーツ", "破れたら早めの交換が安心"])),
    # 6. AFTER
    dict(label="after", dur=3.0, zoom=(1.0, 1.06),
         plate=R.photo_plate(P("after.jpg"), mode="fit", fy=0.36),
         overlay=R.caption_overlay(["交換完了！"], "新品ブーツでしっかり密閉", y=1260, tag="AFTER")),
    # 7. エンドカード
    dict(label="end", dur=3.0, zoom=(1.0, 1.0), anim="static",
         plate=R.navy_plate(),
         overlay=R.end_overlay("足回り・整備のご相談")),
]

if __name__ == "__main__":
    out = R.render(scenes, HERE, name="esse_balljoint_boot",
                   bgm_cfg=dict(hits=[sum(s["dur"] for s in scenes[:5])],
                                outro=sum(s["dur"] for s in scenes[:6]), seed=41))
    print("wrote", out)
