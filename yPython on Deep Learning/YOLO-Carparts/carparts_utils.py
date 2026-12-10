"""YOLO 기능별 실습 유틸 — Ultralytics Carparts-seg(23 class polygon) 하나에서 cls / obb / pose / defect 파생 데이터셋 생성, 평가."""
from __future__ import annotations

import contextlib
import io
import os
import random
import shutil
from pathlib import Path

import cv2
import numpy as np
import torch
from torchvision.ops import nms

CLASSES = ["back_bumper", "back_door", "back_glass", "back_left_door", "back_left_light", "back_light", "back_right_door",
           "back_right_light", "front_bumper", "front_door", "front_glass", "front_left_door", "front_left_light", "front_light",
           "front_right_door", "front_right_light", "hood", "left_mirror", "object", "right_mirror", "tailgate", "trunk", "wheel"]
CID = {n: i for i, n in enumerate(CLASSES)}
SPLITS = ("train", "val", "test")
# Pose: 차량 1대 = 1 instance, keypoint = 부품 중심. 좌/우 쌍은 flip 시 교환.
KPTS = ["front_left_light", "front_right_light", "back_left_light", "back_right_light", "left_mirror", "right_mirror", "hood", "trunk"]
KPT_SRC = [[CID[k]] for k in KPTS[:-1]] + [[CID["trunk"], CID["tailgate"]]]
FLIP_IDX = [1, 0, 3, 2, 5, 4, 6, 7]
PANELS = {CID[k] for k in ["back_bumper", "back_door", "back_left_door", "back_right_door", "front_bumper", "front_door",
                            "front_left_door", "front_right_door", "hood", "tailgate", "trunk"]}


# ---------- IO ----------
URL = "https://github.com/ultralytics/assets/releases/download/v0.0.0/carparts-seg.zip"


def download(root: Path, url=URL):
    """Ultralytics 공식 zip 수신 → 짧은 파일명(tr0000.jpg)으로 해제(Windows 260자 경로 제한 회피). mapping.csv = 원본 이름."""
    import csv, urllib.request, zipfile
    if (root / "images" / "test").exists():
        return root
    zp = root.parent / "carparts-seg.zip"
    if not zp.exists():
        urllib.request.urlretrieve(url, zp)
    z = zipfile.ZipFile(zp); names = set(z.namelist()); rows, idx = [], {}
    for n in sorted(x for x in names if x.startswith("images/") and not x.endswith("/")):
        _, sp, fn = n.split("/"); i = idx.get(sp, 0); idx[sp] = i + 1; new = f"{sp[:2]}{i:04d}"
        for d in ("images", "labels"):
            (root / d / sp).mkdir(parents=True, exist_ok=True)
        (root / "images" / sp / f"{new}.jpg").write_bytes(z.read(n))
        ln = f"labels/{sp}/{fn.rsplit('.', 1)[0]}.txt"
        (root / "labels" / sp / f"{new}.txt").write_bytes(z.read(ln) if ln in names else b"")
        rows.append([sp, new, fn.split(".rf.")[0]])
    with open(root / "mapping.csv", "w", newline="") as f:
        csv.writer(f).writerows([["split", "id", "source"]] + rows)
    return root


def images(root: Path, split: str):
    return sorted((root / "images" / split).glob("*.jpg"))


def label_of(img: Path) -> Path:
    return img.parent.parent.parent / "labels" / img.parent.name / (img.stem + ".txt")


def read_polys(txt: Path):
    """[(cls, poly[N,2] normalized)]"""
    out = []
    if txt.exists():
        for l in txt.read_text().splitlines():
            v = l.split()
            if len(v) >= 7:
                out.append((int(v[0]), np.array(v[1:], np.float32).reshape(-1, 2)))
    return out


def poly_px(p, w=640, h=640):
    return p * np.array([w, h], np.float32)


def poly_area(p):
    x, y = p[:, 0], p[:, 1]
    return 0.5 * abs(np.dot(x, np.roll(y, 1)) - np.dot(y, np.roll(x, 1)))


def poly_mask(p, w=640, h=640):
    m = np.zeros((h, w), np.uint8)
    cv2.fillPoly(m, [np.round(poly_px(p, w, h)).astype(np.int32)], 1)
    return m


def gt_boxes(txt: Path, w=640, h=640):
    """boxes[N,6] = cls, x1, y1, x2, y2, polygon area(px)"""
    rows = []
    for c, p in read_polys(txt):
        q = poly_px(p, w, h)
        rows.append([c, *q.min(0), *q.max(0), poly_area(q)])
    return np.array(rows, np.float32).reshape(-1, 6)


def _link(src: Path, dst: Path):
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.exists():
        return
    try:
        os.link(src, dst)
    except OSError:
        shutil.copy2(src, dst)


def write_yaml(root: Path, names, train="images/train", val="images/val", test="images/test", extra=""):
    nm = "\n".join(f"  {i}: {n}" for i, n in enumerate(names))
    y = root / "data.yaml"
    y.write_text(f"path: {root.resolve().as_posix()}\ntrain: {train}\nval: {val}\ntest: {test}\n{extra}names:\n{nm}\n", encoding="utf-8")
    return y


def subset(root: Path, split: str, n: int, seed=0):
    ims = images(root, split)
    return sorted(random.Random(seed).sample(ims, min(n, len(ims))))


def write_list(paths, txt: Path):
    txt.write_text("\n".join(p.resolve().as_posix() for p in paths))
    return txt.name


# ---------- 1. Classification: instance crop ----------
def build_cls(root: Path, out: Path, caps=None, pad=0.1, size=128, min_side=12, seed=0):
    """instance bbox crop → ImageFolder(train/val/test/<class>). 부품 단독 crop이라 좌/우 문맥이 사라짐."""
    caps = caps or {"train": 300, "val": 60, "test": 100}
    rng = random.Random(seed)
    if out.exists():
        shutil.rmtree(out)
    stats = {}
    for sp in SPLITS:
        per = {c: [] for c in range(len(CLASSES)) if CLASSES[c] != "object"}
        for img in images(root, sp):
            for k, (c, p) in enumerate(read_polys(label_of(img))):
                if c in per:
                    per[c].append((img, k, p))
        for c, lst in per.items():
            rng.shuffle(lst)
            d = out / sp / CLASSES[c]
            d.mkdir(parents=True, exist_ok=True)
            n = 0
            for img, k, p in lst:
                if n >= caps[sp]:
                    break
                im = cv2.imread(str(img)); h, w = im.shape[:2]
                q = poly_px(p, w, h); (x1, y1), (x2, y2) = q.min(0), q.max(0)
                if min(x2 - x1, y2 - y1) < min_side:
                    continue
                px, py = pad * (x2 - x1), pad * (y2 - y1)
                x1, y1, x2, y2 = int(max(x1 - px, 0)), int(max(y1 - py, 0)), int(min(x2 + px, w)), int(min(y2 + py, h))
                cr = im[y1:y2, x1:x2]
                s = size / max(cr.shape[:2])
                if s < 1:
                    cr = cv2.resize(cr, (max(1, round(cr.shape[1] * s)), max(1, round(cr.shape[0] * s))), interpolation=cv2.INTER_AREA)
                cv2.imwrite(str(d / f"{img.stem}_{k}.jpg"), cr)
                n += 1
            stats[(sp, CLASSES[c])] = n
    return out, stats


# ---------- 5. OBB: polygon → minAreaRect ----------
def build_obb(root: Path, out: Path, train_imgs, val_imgs):
    if out.exists():
        shutil.rmtree(out)
    for sp, ims in (("train", train_imgs), ("val", val_imgs), ("test", images(root, "test"))):
        for img in ims:
            _link(img, out / "images" / sp / img.name)
            lines = []
            for c, p in read_polys(label_of(img)):
                r = cv2.boxPoints(cv2.minAreaRect(poly_px(p).astype(np.float32))) / 640
                lines.append(f"{c} " + " ".join(f"{v:.6f}" for v in np.clip(r, 0, 1).ravel()))
            (out / "labels" / sp).mkdir(parents=True, exist_ok=True)
            (out / "labels" / sp / (img.stem + ".txt")).write_text("\n".join(lines))
    return write_yaml(out, CLASSES)


def fill_ratio(p):
    """(polygon/AABB, polygon/OBB) 면적비 — box가 물체를 얼마나 꽉 채우는지."""
    q = poly_px(p).astype(np.float32); a = poly_area(q)
    w, h = q.max(0) - q.min(0); (_, _), (ow, oh), _ = cv2.minAreaRect(q)
    return a / max(w * h, 1e-6), a / max(ow * oh, 1e-6)


# ---------- 4. Pose: 차량 keypoint ----------
def car_pose_label(txt: Path):
    """차량 1대 이미지만: 부품 union box + 8 keypoint(부품 polygon 중심). keypoint 부품이 2개 이상이면(다중 차량) None."""
    P = read_polys(txt)
    if not P:
        return None
    by = {}
    for c, p in P:
        by.setdefault(c, []).append(p)
    if any(len(by.get(c, [])) > 1 for src in KPT_SRC for c in src):
        return None
    allp = np.concatenate([p for _, p in P])
    (x1, y1), (x2, y2) = allp.min(0), allp.max(0)
    kp = []
    for src in KPT_SRC:
        ps = [by[c][0] for c in src if c in by]
        if ps:
            q = ps[0]; m = cv2.moments(poly_px(q).astype(np.float32))
            cx, cy = (m["m10"] / m["m00"] / 640, m["m01"] / m["m00"] / 640) if m["m00"] > 0 else q.mean(0)
            kp.append((cx, cy, 2))
        else:
            kp.append((0, 0, 0))
    if sum(v for *_, v in kp) < 4:  # keypoint 2개 미만
        return None
    return [(x1 + x2) / 2, (y1 + y2) / 2, x2 - x1, y2 - y1], kp


def build_pose(root: Path, out: Path, train_imgs, val_imgs):
    if out.exists():
        shutil.rmtree(out)
    n = {}
    for sp, ims in (("train", train_imgs), ("val", val_imgs), ("test", images(root, "test"))):
        n[sp] = 0
        for img in ims:
            r = car_pose_label(label_of(img))
            if r is None:
                continue
            box, kp = r
            _link(img, out / "images" / sp / img.name)
            (out / "labels" / sp).mkdir(parents=True, exist_ok=True)
            s = "0 " + " ".join(f"{v:.6f}" for v in box) + " " + " ".join(f"{x:.6f} {y:.6f} {v}" for x, y, v in kp)
            (out / "labels" / sp / (img.stem + ".txt")).write_text(s)
            n[sp] += 1
    return write_yaml(out, ["car"], extra=f"kpt_shape: [{len(KPTS)}, 3]\nflip_idx: {FLIP_IDX}\n"), n


# ---------- 9. Defect: 합성 scratch ----------
def synth_scratches(img, polys, rng, max_n=3):
    """panel mask 내부에 곡선 scratch 합성. return (img, boxes[[0,x1,y1,x2,y2]])"""
    h, w = img.shape[:2]
    cand = [p for c, p in polys if c in PANELS and poly_area(poly_px(p, w, h)) > 0.015 * w * h]
    out, boxes = img.astype(np.float32), []
    if not cand:
        return img, boxes
    for _ in range(rng.randint(1, max_n)):
        m = cv2.erode(poly_mask(cand[rng.randrange(len(cand))], w, h), np.ones((7, 7), np.uint8)).astype(np.float32)
        ys, xs = np.nonzero(m)
        if len(xs) < 50:
            continue
        k = rng.randrange(len(xs)); x0, y0 = xs[k], ys[k]
        L, th, seg = rng.uniform(30, 110), rng.uniform(0, np.pi), rng.randint(3, 5)
        pts = [(x0, y0)]
        for i in range(1, seg + 1):
            t, j = i / seg, rng.uniform(-4, 4)
            pts.append((x0 + L * t * np.cos(th) - j * np.sin(th), y0 + L * t * np.sin(th) + j * np.cos(th)))
        layer = np.zeros((h, w), np.uint8)
        cv2.polylines(layer, [np.round(pts).astype(np.int32)], False, 255, thickness=rng.randint(1, 3), lineType=cv2.LINE_AA)
        a = layer.astype(np.float32) / 255 * m
        if a.sum() < 20:
            continue
        tgt = 235.0 if rng.random() < 0.7 else 25.0
        a3 = (a * rng.uniform(0.55, 0.9))[..., None]
        out = out * (1 - a3) + tgt * a3
        yy, xx = np.nonzero(a > 0.2)
        if len(xx) == 0:
            continue
        boxes.append([0, max(xx.min() - 2, 0), max(yy.min() - 2, 0), min(xx.max() + 2, w - 1), min(yy.max() + 2, h - 1)])
    return np.clip(out, 0, 255).astype(np.uint8), boxes


def build_defect(root: Path, out: Path, train_imgs, val_imgs, neg=0.2, seed=0):
    if out.exists():
        shutil.rmtree(out)
    for si, (sp, ims) in enumerate((("train", train_imgs), ("val", val_imgs), ("test", images(root, "test")))):
        rng = random.Random(seed * 100 + si)
        (out / "images" / sp).mkdir(parents=True, exist_ok=True); (out / "labels" / sp).mkdir(parents=True, exist_ok=True)
        for img in ims:
            im = cv2.imread(str(img)); h, w = im.shape[:2]
            boxes = []
            if rng.random() >= neg:
                im, boxes = synth_scratches(im, read_polys(label_of(img)), rng)
            cv2.imwrite(str(out / "images" / sp / img.name), im, [cv2.IMWRITE_JPEG_QUALITY, 95])
            (out / "labels" / sp / (img.stem + ".txt")).write_text("\n".join(
                f"0 {(x1 + x2) / 2 / w:.6f} {(y1 + y2) / 2 / h:.6f} {(x2 - x1) / w:.6f} {(y2 - y1) / h:.6f}" for _, x1, y1, x2, y2 in boxes))
    return write_yaml(out, ["scratch"])


# ---------- 6·7. Tracking / Counting: 합성 conveyor 영상 ----------
def conveyor(img_paths, win=960, gap=80, step=24, bg=90):
    """test 이미지를 가로로 이어 붙인 strip 위를 창(win)이 이동 → 차량이 우→좌로 흐르는 영상. return strip, offsets, frames(x0 list)"""
    ims = [cv2.imread(str(p)) for p in img_paths]
    h = ims[0].shape[0]
    parts, offs, x = [np.full((h, win, 3), bg, np.uint8)], [], win
    for im in ims:
        offs.append(x); parts += [im, np.full((h, gap, 3), bg, np.uint8)]; x += im.shape[1] + gap
    parts.append(np.full((h, win, 3), bg, np.uint8))
    strip = np.concatenate(parts, 1)
    return strip, offs, list(range(0, strip.shape[1] - win + 1, step))


def track_count(model, strip, xs, win=960, line=None, conf=0.25, classes=None, tracker="bytetrack.yaml"):
    """ByteTrack + 세로 line 통과(우→좌) 카운트. return counts{cls:n}, tracks[frame] = [(id, cls, x1,y1,x2,y2)] (strip 좌표)"""
    line = line if line is not None else win // 2
    last, counted, counts, tracks = {}, set(), {}, []
    h = strip.shape[0]
    for x0 in xs:
        r = model.track(np.ascontiguousarray(strip[:, x0:x0 + win]), imgsz=(h, win), conf=conf, persist=True, tracker=tracker, classes=classes, verbose=False)[0]
        fr = []
        if r.boxes.id is not None:
            for tid, c, (x1, y1, x2, y2) in zip(r.boxes.id.int().tolist(), r.boxes.cls.int().tolist(), r.boxes.xyxy.tolist()):
                cx = (x1 + x2) / 2
                if tid in last and last[tid] > line >= cx and tid not in counted:
                    counted.add(tid); counts[c] = counts.get(c, 0) + 1
                last[tid] = cx
                fr.append((tid, c, x1 + x0, y1, x2 + x0, y2))
        tracks.append(fr)
    return counts, tracks


# ---------- 8. Small object: full + slice 병합 ----------
def slice_coords(w, h, tile, overlap):
    step = int(tile * (1 - overlap))
    xs = list(range(0, max(w - tile, 0) + 1, step)); ys = list(range(0, max(h - tile, 0) + 1, step))
    if xs[-1] + tile < w: xs.append(w - tile)
    if ys[-1] + tile < h: ys.append(h - tile)
    return [(x, y) for y in ys for x in xs]


def _boxes(r):
    return r.boxes.xyxy.cpu(), r.boxes.conf.cpu(), r.boxes.cls.cpu()


def predict_boxes(model, img, imgsz=640, conf=0.001):
    return _boxes(model.predict(img, imgsz=imgsz, conf=conf, verbose=False, max_det=1000)[0])


def predict_sahi(model, img, tile=384, overlap=0.25, imgsz=640, conf=0.001, iou=0.6):
    """SAHI: 원본 + tile(imgsz로 upscale → 작은 부품이 P3 cell 여러 개를 차지) 예측을 class-wise NMS로 병합."""
    h, w = img.shape[:2]
    cs = slice_coords(w, h, tile, overlap)
    b0, s0, c0 = predict_boxes(model, img, imgsz, conf)
    B, S, C = [b0], [s0], [c0]
    for (x, y), r in zip(cs, model.predict([img[y:y + tile, x:x + tile] for x, y in cs], imgsz=imgsz, conf=conf, verbose=False, max_det=1000)):
        b, s, c = _boxes(r); B.append(b + torch.tensor([x, y, x, y])); S.append(s); C.append(c)
    B, S, C = torch.cat(B), torch.cat(S), torch.cat(C)
    k = nms(B + C[:, None] * 1e4, S, iou)
    return B[k], S[k], C[k]


def coco_eval(preds, gts, ncls=len(CLASSES)):
    """pycocotools bbox AP. gts: boxes[N,6]=cls,x1,y1,x2,y2,area / preds: (xyxy, score, cls). area(small<32², medium<96², large) 포함."""
    from pycocotools.coco import COCO
    from pycocotools.cocoeval import COCOeval
    gt = {"images": [{"id": i} for i in range(len(gts))], "categories": [{"id": c} for c in range(ncls)], "annotations": []}
    dt = []
    for i, (g, (pb, ps, pc)) in enumerate(zip(gts, preds)):
        for c, x1, y1, x2, y2, a in g.tolist():
            gt["annotations"].append({"id": len(gt["annotations"]) + 1, "image_id": i, "category_id": int(c), "iscrowd": 0,
                                      "bbox": [x1, y1, x2 - x1, y2 - y1], "area": a})
        for (x1, y1, x2, y2), s, c in zip(pb.tolist(), ps.tolist(), pc.tolist()):
            dt.append({"image_id": i, "category_id": int(c), "bbox": [x1, y1, x2 - x1, y2 - y1], "score": s})
    with contextlib.redirect_stdout(io.StringIO()):
        G = COCO(); G.dataset = gt; G.createIndex()
        E = COCOeval(G, G.loadRes(dt), "bbox"); E.params.maxDets = [1, 100, 1000]
        E.evaluate(); E.accumulate()
    pr = E.eval["precision"]  # [T, R, K, A, M]

    def ap(a, t=None):
        v = pr[:, :, :, a, -1] if t is None else pr[t:t + 1, :, :, a, -1]
        per = np.array([[np.mean(x[x > -1]) if (x > -1).any() else np.nan for x in v[i].T] for i in range(v.shape[0])])
        return per  # [T, K]
    out = {}
    for ai, an in enumerate(["all", "small", "medium", "large"]):
        p = ap(ai)
        out[f"mAP50-95 {an}"] = np.nanmean(p); out[f"mAP50 {an}"] = np.nanmean(p[0])
    out["AP50_cls"] = dict(zip(CLASSES, ap(0)[0].round(3)))
    return out


# ---------- 10. Area: mask 면적 ----------
def match_masks(pred_m, pred_c, gt_m, gt_c, thr=0.5):
    """greedy mask-IoU 매칭(같은 class). pred_m[N,H,W] bool torch, gt_m[M,H,W]. return [(gi, pi, iou)]"""
    if len(pred_m) == 0 or len(gt_m) == 0:
        return []
    P = pred_m.reshape(len(pred_m), -1).float(); G = gt_m.reshape(len(gt_m), -1).float()
    inter = G @ P.T; iou = inter / (G.sum(1)[:, None] + P.sum(1)[None] - inter)
    iou[torch.as_tensor(gt_c)[:, None] != torch.as_tensor(pred_c)[None]] = 0
    out, used = [], set()
    for gi in torch.argsort(G.sum(1), descending=True).tolist():
        v = iou[gi].clone()
        if used: v[list(used)] = -1
        pi = int(v.argmax())
        if v[pi] >= thr:
            used.add(pi); out.append((gi, pi, float(v[pi])))
    return out
