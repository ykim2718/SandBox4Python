"""학습된 모델의 실제 test 예측을 demo/data.js로 내보냄 (conf 0.05 이상 전부 → 브라우저에서 threshold 조작)."""
import base64
import json
import random
from pathlib import Path

import cv2
import numpy as np
from ultralytics import YOLO

import carparts_utils as U

ROOT = Path(__file__).parent
DATA = ROOT / "data"; R = DATA / "carparts-seg"; RUN = DATA / "runs_cp"
W = lambda n: YOLO(RUN / n / "weights" / "best.pt")
m_seg, m_cls, m_pose, m_obb, m_def = W("seg"), W("cls"), W("pose"), W("obb"), W("defect")


def b64(im, q=72, scale=1.0):
    if scale != 1:
        im = cv2.resize(im, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
    return "data:image/jpeg;base64," + base64.b64encode(cv2.imencode(".jpg", im, [cv2.IMWRITE_JPEG_QUALITY, q])[1]).decode()


r2 = lambda a: [round(float(v), 1) for v in a]
test = U.images(R, "test")
rng = random.Random(3)
# 장면 선택: 부품 수 많은 이미지 위주 + wheel 2개 측면 1장
cand = sorted(test, key=lambda p: -len(U.read_polys(U.label_of(p))))
scenes = cand[:40:8][:4] + [next(p for p in test if sum(c == U.CID["wheel"] for c, _ in U.read_polys(U.label_of(p))) == 2)]

out = {"classes": U.CLASSES, "kpts": U.KPTS, "scenes": []}
for p in scenes:
    im = cv2.imread(str(p))
    r = m_seg.predict(p, conf=0.05, retina_masks=True, verbose=False)[0]
    seg = []
    if r.masks is not None:
        for poly, b, c, s, a in zip(r.masks.xy, r.boxes.xyxy.tolist(), r.boxes.cls.int().tolist(), r.boxes.conf.tolist(), r.masks.data.sum((1, 2)).tolist()):
            if len(poly) < 3:
                continue
            ap = cv2.approxPolyDP(poly.astype(np.float32).reshape(-1, 1, 2), 1.2, True).reshape(-1, 2)
            seg.append(dict(c=c, s=round(s, 3), b=r2(b), p=r2(ap.ravel()), a=int(a)))
    sb, ss, sc = U.predict_sahi(m_seg, im, conf=0.05)
    sahi = [dict(c=int(c), s=round(float(s), 3), b=r2(b)) for b, s, c in zip(sb.tolist(), ss.tolist(), sc.tolist())]
    ro = m_obb.predict(p, imgsz=512, conf=0.05, verbose=False)[0].obb
    obb = [dict(c=int(c), s=round(float(s), 3), q=r2(np.array(q).ravel())) for q, c, s in zip(ro.xyxyxyxy.tolist(), ro.cls.tolist(), ro.conf.tolist())]
    rp = m_pose.predict(p, imgsz=320, conf=0.05, verbose=False)[0]
    pose = [dict(s=round(float(s), 3), b=r2(b), k=[r2(k) + [round(float(v), 2)] for k, v in zip(kx, kc)])
            for b, s, kx, kc in zip(rp.boxes.xyxy.tolist(), rp.boxes.conf.tolist(), rp.keypoints.xy.tolist(), rp.keypoints.conf.tolist())]
    gt = []
    for c, q in U.read_polys(U.label_of(p)):
        gt.append(dict(c=c, p=r2(U.poly_px(q).ravel()), a=int(U.poly_mask(q).sum())))
    out["scenes"].append(dict(name=p.name, img=b64(im), seg=seg, sahi=sahi, obb=obb, pose=pose, gt=gt))

# Classification: crop + top5
crops = []
cdir = DATA / "cp_cls" / "test"
for cname in ["left_mirror", "right_mirror", "front_left_light", "front_right_light", "wheel", "hood", "back_left_door", "back_right_door"]:
    q = sorted((cdir / cname).glob("*.jpg"))[rng.randrange(20)]
    pr = m_cls.predict(q, imgsz=128, verbose=False)[0].probs
    crops.append(dict(gt=cname, img=b64(cv2.imread(str(q)), q=85), top=[[m_cls.names[i], round(float(v), 3)] for i, v in zip(pr.top5, pr.top5conf.tolist())]))
out["cls"] = crops

# Defect
dimgs = sorted((DATA / "cp_defect" / "images" / "test").glob("*.jpg"))
pos = [p for p in dimgs if U.label_of(p).read_text().strip()]
neg = [p for p in dimgs if not U.label_of(p).read_text().strip()]
dd = []
for p in pos[:4] + neg[:2]:
    im = cv2.imread(str(p)); r = m_def.predict(p, conf=0.05, verbose=False)[0]
    g = [[(x - w / 2) * 640, (y - h / 2) * 640, (x + w / 2) * 640, (y + h / 2) * 640] for _, x, y, w, h in
         (map(float, l.split()) for l in U.label_of(p).read_text().splitlines() if l)]
    dd.append(dict(img=b64(im, q=85), gt=[r2(b) for b in g], pr=[dict(s=round(s, 3), b=r2(b)) for b, s in zip(r.boxes.xyxy.tolist(), r.boxes.conf.tolist())]))
out["defect"] = dd

# Tracking
tj = json.loads((RUN / "tracks.json").read_text())
vid = [R / "images" / "test" / n for n in tj["imgs"]]
strip, offs, xs = U.conveyor(vid)
SC = 0.5
out["track"] = dict(img=b64(strip, q=70, scale=SC), scale=SC, win=960, xs=xs,
                    gt={U.CLASSES[c]: n for c, n in zip(*np.unique([int(c) for p in vid for c in U.gt_boxes(U.label_of(p))[:, 0]], return_counts=True))},
                    frames=[[[t, c, *r2(b)] for t, c, *b in fr] for fr in tj["tracks"]])
out["summary"] = json.loads((RUN / "summary.json").read_text())["M"]

(ROOT / "demo_cp").mkdir(exist_ok=True)
js = "window.DATA=" + json.dumps(out, separators=(",", ":"), default=float) + ";"
(ROOT / "demo_cp" / "data.js").write_text(js, encoding="utf-8")
print(len(js) / 1e6, "MB", [len(s["seg"]) for s in out["scenes"]])
