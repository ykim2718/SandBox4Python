import nbformat as nbf
import sys

nb = nbf.v4.new_notebook()
C = []
md = lambda s: C.append(nbf.v4.new_markdown_cell(s.strip()))
code = lambda s: C.append(nbf.v4.new_code_cell(s.strip()))

md("""
# YOLO26 기능별 실습 — Ultralytics Carparts-seg
| 항목 | 내용 |
|---|---|
| 데이터 | [Carparts-seg](https://docs.ultralytics.com/datasets/segment/carparts-seg/) — 3,156 / 401 / 276장(640²), 23 class polygon(`object` 미사용), CC BY 4.0 |
| 누수 확인 | Roboflow 증강 사본(원본 585장 × 평균 6.5)이지만 원본 단위로 split 분리됨(train 457 / val 78 / test 50 원본, 교집합 0) |
| 모델 | **YOLO26n** 계열(COCO/DOTA/ImageNet pretrained) — seg / cls / pose / obb / detect. NMS-free one-to-one head 내장, 본 노트북 추론은 기본(NMS) 경로 |
| 하드웨어 | CPU. `YOLO_QUICK=1` 이면 1 epoch smoke test |

| # | 기능 | 이 데이터에서의 구성 | 모델 |
|---|---|---|---|
| 1 | Classification | instance crop → 22 class ImageFolder | yolo26n-cls |
| 2 | Object Detection | seg 모델의 box branch (Box mAP) | yolo26n-seg |
| 3 | Instance Segmentation | 원본 polygon | yolo26n-seg |
| 4 | Pose Estimation | **파생**: 차량 1대 = 1 instance, 부품 중심 8 keypoint | yolo26n-pose |
| 5 | OBB | **파생**: polygon → minAreaRect | yolo26n-obb |
| 6 | Tracking | **합성**: test 이미지 strip 위 sliding window 영상 + ByteTrack | seg |
| 7 | Counting | 이미지별 instance 수 + line crossing | seg |
| 8 | Small Object Detection | COCO size별 AP, full vs SAHI(slice+upscale) | seg |
| 9 | Defect Detection | **합성**: panel 위 scratch 합성 | yolo26n (detect) |
| 10 | Area Measurement | mask pixel 면적 vs GT polygon 면적 | seg |
""")

code("""
import os, time, json, random
from pathlib import Path
import numpy as np, pandas as pd, cv2, torch, matplotlib.pyplot as plt
from ultralytics import YOLO
import carparts_utils as U

DATA = Path('data'); R = DATA / 'carparts-seg'; FIG = DATA / 'figs_cp'; FIG.mkdir(parents=True, exist_ok=True)
PROJ = str((DATA / 'runs_cp').resolve()); DEVICE = 'cpu'; SEED = 0
QUICK = os.environ.get('YOLO_QUICK') == '1'
EP = dict(seg=8, cls=8, pose=8, obb=8, defect=8) if not QUICK else dict.fromkeys(['seg', 'cls', 'pose', 'obb', 'defect'], 1)
N = dict(seg=1200, obb=800, pose=1300, defect=500, val=200) if not QUICK else dict(seg=64, obb=64, pose=64, defect=64, val=32)
T, M = {}, {}   # 학습 시간(min), metric

def train(weights, data, name, **kw):
    t = time.time()
    YOLO(weights).train(data=str(data), device=DEVICE, workers=4, seed=SEED, project=PROJ, name=name, exist_ok=True, verbose=False, **kw)
    T[name] = (time.time() - t) / 60; print(name, round(T[name], 1), 'min')
    return YOLO(Path(PROJ) / name / 'weights' / 'best.pt')

def show(fig, name):
    fig.savefig(FIG / name, dpi=130, bbox_inches='tight'); plt.show()
print(torch.__version__, torch.get_num_threads(), 'threads | QUICK =', QUICK)
""")

md("## 0. 데이터")
code("""
U.download(R)
test_imgs = U.images(R, 'test'); GT = [U.gt_boxes(U.label_of(p)) for p in test_imgs]
rows = []
for sp in U.SPLITS:
    for p in U.images(R, sp):
        for c, *_, a in U.gt_boxes(U.label_of(p)):
            rows.append(dict(split=sp, cls=U.CLASSES[int(c)], side=np.sqrt(a)))
df = pd.DataFrame(rows)
st = df.pivot_table(index='cls', columns='split', values='side', aggfunc='size').fillna(0).astype(int)[list(U.SPLITS)]
st['sqrt(area) median px'] = df.groupby('cls').side.median().round(1); display(st)
fig, ax = plt.subplots(figsize=(7, 3)); ax.hist(df.side, bins=60, color='#4F81BD')
for s, t in ((32, 'small'), (96, 'medium')): ax.axvline(s, ls='--', c='k', lw=.8); ax.text(s + 2, ax.get_ylim()[1] * .9, f'<{t}', fontsize=8)
ax.set_xlabel('sqrt(polygon area) [px] @640'); ax.set_ylabel('instances'); show(fig, 'size_hist.png')
""")

md("## 1. Classification — instance crop\n부품 bbox(+10% pad) crop만 입력. 좌/우·앞/뒤 구분은 **차량 문맥** 의존 → crop 단독 분류의 한계 확인.")
code("""
if not (DATA / 'cp_cls' / 'test').exists(): U.build_cls(R, DATA / 'cp_cls')
m_cls = train('yolo26n-cls.pt', DATA / 'cp_cls', 'cls', epochs=EP['cls'], imgsz=128, batch=64, plots=False)
v = m_cls.val(data=str(DATA / 'cp_cls'), split='test', imgsz=128, verbose=False, plots=False)
M['cls'] = dict(top1=v.top1, top5=v.top5)
# 혼동 분석: 좌/우 교환 오류 비율
names = m_cls.names; mirror = lambda n: n.replace('left', '#').replace('right', 'left').replace('#', 'right')
yt, yp = [], []
for d in sorted((DATA / 'cp_cls' / 'test').iterdir()):
    for r in m_cls.predict(sorted(d.glob('*.jpg')), imgsz=128, verbose=False, stream=True):
        yt.append(d.name); yp.append(names[r.probs.top1])
yt, yp = np.array(yt), np.array(yp); err = yt != yp
lr = np.array([mirror(a) == b for a, b in zip(yt, yp)]) & err
M['cls'].update(n_test=len(yt), err=int(err.sum()), lr_swap=int(lr.sum()))
print(M['cls'], f'→ 오류 중 좌/우 교환 {lr.sum() / max(err.sum(), 1):.0%}')
cm = pd.crosstab(pd.Series(yt, name='true'), pd.Series(yp, name='pred')).reindex(index=sorted(set(yt)), columns=sorted(set(yt)), fill_value=0)
fig, ax = plt.subplots(figsize=(8, 7)); ax.imshow(cm.values / cm.values.sum(1, keepdims=True), cmap='Blues')
ax.set_xticks(range(len(cm))); ax.set_xticklabels(cm.columns, rotation=90, fontsize=7); ax.set_yticks(range(len(cm))); ax.set_yticklabels(cm.index, fontsize=7)
ax.set_title(f"crop classification  top1={v.top1:.3f}  (row-normalized)"); show(fig, 'cls_cm.png')
""")

md("## 2·3. Object Detection · Instance Segmentation — 공용 seg 모델\nseg head = detect head + mask coefficient(32) × prototype(P3, 160²). 동일 모델에서 Box mAP와 Mask mAP를 함께 얻음.")
code("""
tr = U.subset(R, 'train', N['seg']); seg_yaml = U.write_yaml(R, U.CLASSES, train=U.write_list(tr, R / 'train_seg.txt'),
                                                             val='images/val' if not QUICK else U.write_list(U.subset(R, 'val', N['val']), R / 'val_q.txt'))
m_seg = train('yolo26n-seg.pt', seg_yaml, 'seg', epochs=EP['seg'], imgsz=640, batch=16, plots=True)
v = m_seg.val(data=str(seg_yaml), split='test', imgsz=640, batch=16, verbose=False, plots=False)
M['det'] = dict(mAP50=v.box.map50, mAP50_95=v.box.map); M['seg'] = dict(mAP50=v.seg.map50, mAP50_95=v.seg.map)
pc = pd.DataFrame({'box AP50': v.box.ap50, 'mask AP50': v.seg.ap50}, index=[U.CLASSES[i] for i in v.box.ap_class_index]).round(3)
M['seg_cls'] = pc.to_dict(); display(pd.DataFrame([M['det'], M['seg']], index=['Box', 'Mask']).round(3)); display(pc.sort_values('mask AP50').T)
fig, axs = plt.subplots(1, 3, figsize=(15, 5.2))
r = m_seg.predict(test_imgs[10], conf=.4, verbose=False)[0]
for ax, (t, im) in zip(axs, [('GT', None), ('Detection (box)', r.plot(masks=False)), ('Segmentation (mask)', r.plot(boxes=False))]):
    if im is None:
        im = cv2.imread(str(test_imgs[10]))
        for c, p in U.read_polys(U.label_of(test_imgs[10])): cv2.polylines(im, [U.poly_px(p).astype(np.int32)], True, (0, 255, 0), 2)
    ax.imshow(im[..., ::-1]); ax.set_title(t); ax.axis('off')
show(fig, 'det_seg.png')
""")

md("## 4. Pose Estimation — 차량 keypoint (파생 라벨)\n| 설계 | 내용 |\n|---|---|\n| instance | 차량 1대(keypoint 부품 중복 이미지 = 다중 차량 → 제외) |\n| box | 전체 부품 polygon union |\n| keypoint 8 | front L/R light, back L/R light, L/R mirror, hood, trunk(=trunk∪tailgate) 중심, 미존재 시 v=0 |\n| flip_idx | 좌/우 쌍 교환 `[1,0,3,2,5,4,6,7]` |")
code("""
if True:  # 수 초, 설정(N) 변경 반영 위해 매번 재생성
    pose_yaml, n = U.build_pose(R, DATA / 'cp_pose', U.subset(R, 'train', N['pose']), U.subset(R, 'val', N['val'])); print(n)
pose_yaml = DATA / 'cp_pose' / 'data.yaml'
m_pose = train('yolo26n-pose.pt', pose_yaml, 'pose', epochs=EP['pose'], imgsz=320, batch=32, plots=False)
v = m_pose.val(data=str(pose_yaml), split='test', imgsz=320, verbose=False, plots=False)
M['pose'] = dict(box_mAP50=v.box.map50, pose_mAP50=v.pose.map50, pose_mAP50_95=v.pose.map); print(M['pose'])
pimgs = sorted((DATA / 'cp_pose' / 'images' / 'test').glob('*.jpg'))
fig, axs = plt.subplots(1, 4, figsize=(16, 4.3))
for ax, p in zip(axs, pimgs[::len(pimgs) // 4]):
    r = m_pose.predict(p, imgsz=320, conf=.3, verbose=False)[0]; ax.imshow(r.plot(kpt_radius=6, labels=False)[..., ::-1]); ax.axis('off')
    if r.keypoints is not None and len(r.keypoints):
        for (x, y), c, n in zip(r.keypoints.xy[0].tolist(), r.keypoints.conf[0].tolist(), U.KPTS):
            if c > .5: ax.text(x + 6, y, n.replace('_light', 'L').replace('_mirror', 'M'), color='yellow', fontsize=7)
show(fig, 'pose.png')
""")

md("## 5. OBB — polygon → minAreaRect (파생 라벨)\nRoboflow 회전 증강 이미지에서 AABB는 배경을 과다 포함. GT 기준 **fill ratio = polygon 면적 / box 면적** 비교.")
code("""
if True:
    U.build_obb(R, DATA / 'cp_obb', U.subset(R, 'train', N['obb'], 2), U.subset(R, 'val', N['val'], 2))
fr = pd.DataFrame([(U.CLASSES[c], *U.fill_ratio(p)) for q in test_imgs for c, p in U.read_polys(U.label_of(q))], columns=['cls', 'AABB', 'OBB'])
M['fill'] = fr[['AABB', 'OBB']].median().round(3).to_dict(); display(fr.groupby('cls').median().round(2).T)
m_obb = train('yolo26n-obb.pt', DATA / 'cp_obb' / 'data.yaml', 'obb', epochs=EP['obb'], imgsz=512, batch=16, plots=False)
v = m_obb.val(data=str(DATA / 'cp_obb' / 'data.yaml'), split='test', imgsz=512, verbose=False, plots=False)
M['obb'] = dict(mAP50=v.box.map50, mAP50_95=v.box.map); print(M['obb'], M['fill'])
fig, axs = plt.subplots(1, 2, figsize=(11, 5.4)); k = 5
axs[0].imshow(m_seg.predict(test_imgs[k], conf=.4, verbose=False)[0].plot(masks=False)[..., ::-1]); axs[0].set_title('AABB (detect)')
axs[1].imshow(m_obb.predict(test_imgs[k], imgsz=512, conf=.3, verbose=False)[0].plot()[..., ::-1]); axs[1].set_title('OBB')
[a.axis('off') for a in axs]; show(fig, 'obb.png')
""")

md("## 6. Tracking — 합성 conveyor 영상 + ByteTrack\ntest 이미지 8장을 가로로 이어 붙이고 960×640 창을 24 px/frame으로 이동 → 차량이 우→좌로 흐르는 영상. GT = 각 이미지의 instance 수(=고유 ID 수의 정답).")
code("""
rng = random.Random(1); vid_imgs = rng.sample(test_imgs, 8)
strip, offs, xs = U.conveyor(vid_imgs)
t = time.time(); counts, tracks = U.track_count(m_seg, strip, xs, conf=.25); T['track_fps'] = len(xs) / (time.time() - t)
gtc = pd.Series([U.CLASSES[int(c)] for p in vid_imgs for c in U.gt_boxes(U.label_of(p))[:, 0]]).value_counts()
ids = pd.Series({U.CLASSES[c]: len({tid for fr in tracks for tid, cc, *_ in fr if cc == c}) for c in range(len(U.CLASSES))})
cross = pd.Series({U.CLASSES[c]: n for c, n in counts.items()})
tk = pd.DataFrame({'GT instances': gtc, 'unique track IDs': ids, 'line-crossing count': cross}).fillna(0).astype(int)
tk = tk[tk['GT instances'] > 0].sort_values('GT instances', ascending=False); display(tk)
M['track'] = dict(frames=len(xs), fps=T['track_fps'], gt=int(tk['GT instances'].sum()), ids=int(tk['unique track IDs'].sum()), crossed=int(tk['line-crossing count'].sum()))
print(M['track'])
fig, ax = plt.subplots(figsize=(18, 3)); ax.imshow(strip[..., ::-1])
traj = {}
for fr in tracks:
    for tid, c, x1, y1, x2, y2 in fr:
        if U.CLASSES[c] == 'wheel': traj.setdefault(tid, []).append(((x1 + x2) / 2, (y1 + y2) / 2))
for tid, pts in traj.items():
    pts = np.array(pts); ax.plot(pts[:, 0], pts[:, 1], '-', lw=2); ax.text(*pts[0], str(tid), color='w', fontsize=7)
ax.set_title(f'wheel trajectories (strip coords) — {len(traj)} IDs vs GT {int(gtc.get("wheel", 0))} wheels'); ax.axis('off'); show(fig, 'track.png')
json.dump(dict(offs=offs, xs=xs, imgs=[p.name for p in vid_imgs], tracks=tracks), open(DATA / 'runs_cp' / 'tracks.json', 'w'))
""")

md("## 7. Counting\n| 방식 | 정의 |\n|---|---|\n| per-image | conf ≥ 0.4 detection 개수 vs GT 개수 (wheel / 전체) |\n| line crossing | §6 track의 중심이 세로 line을 우→좌 통과 시 1회 count |")
code("""
P = [U._boxes(r) for r in m_seg.predict(test_imgs, conf=.001, verbose=False, stream=True, max_det=1000)]
rows = []
for (b, s, c), g in zip(P, GT):
    k = s >= .4
    rows.append(dict(gt_wheel=int((g[:, 0] == U.CID['wheel']).sum()), pr_wheel=int((c[k] == U.CID['wheel']).sum()), gt_all=len(g), pr_all=int(k.sum())))
cn = pd.DataFrame(rows)
M['count'] = dict(wheel_MAE=(cn.pr_wheel - cn.gt_wheel).abs().mean(), wheel_exact=(cn.pr_wheel == cn.gt_wheel).mean(),
                  all_MAE=(cn.pr_all - cn.gt_all).abs().mean(), all_bias=(cn.pr_all - cn.gt_all).mean(),
                  cross_wheel=int(tk.loc['wheel', 'line-crossing count']), gt_wheel_video=int(tk.loc['wheel', 'GT instances']))
print({k: round(float(v), 3) for k, v in M['count'].items()})
fig, ax = plt.subplots(figsize=(5, 4)); ct = pd.crosstab(cn.gt_wheel, cn.pr_wheel); ax.imshow(ct.values, cmap='Blues')
ax.set_xticks(range(len(ct.columns))); ax.set_xticklabels(ct.columns); ax.set_yticks(range(len(ct.index))); ax.set_yticklabels(ct.index)
for i in range(len(ct.index)):
    for j in range(len(ct.columns)): ax.text(j, i, ct.values[i, j], ha='center', va='center', fontsize=9)
ax.set_xlabel('predicted wheels (conf≥0.4)'); ax.set_ylabel('GT wheels'); ax.set_title('per-image wheel count'); show(fig, 'count.png')
""")

md("## 8. Small Object Detection — size별 AP, full vs SAHI\nCOCO 기준 small < 32² px. 미러·라이트가 small/medium 경계. SAHI = 원본 + 384 tile(overlap 0.25) 3×3을 640으로 **upscale** 추론 후 class-wise NMS 병합.")
code("""
res = {}
for name, fn in {'full@640': lambda im: U.predict_boxes(m_seg, im), 'SAHI (full + 384 tile→640)': lambda im: U.predict_sahi(m_seg, im)}.items():
    t = time.time(); Pn = [fn(cv2.imread(str(p))) for p in test_imgs]; dt = (time.time() - t) / len(test_imgs)
    e = U.coco_eval(Pn, GT); res[name] = {k: v for k, v in e.items() if k != 'AP50_cls'} | {'s/img': dt} | {f'AP50 {k}': e['AP50_cls'][k] for k in ['left_mirror', 'right_mirror', 'back_light', 'front_light', 'wheel']}
SO = pd.DataFrame(res).T; display(SO[['mAP50 all', 'mAP50 small', 'mAP50 medium', 'mAP50 large', 'mAP50-95 all', 's/img']].round(3)); display(SO.filter(like='AP50 ').round(3))
M['small'] = SO.round(4).to_dict('index')
""")

md("## 9. Defect Detection — 합성 scratch\n공개 데이터에 결함 라벨이 없으므로 panel(문·후드·범퍼·트렁크) mask 내부에 곡선 scratch를 합성(밝은 70% / 어두운 30%, 두께 1~3 px, 길이 30~110 px). 이미지 20%는 결함 없음(overkill 측정용).")
code("""
if True:
    U.build_defect(R, DATA / 'cp_defect', U.subset(R, 'train', N['defect'], 1), U.subset(R, 'val', N['val'], 1))
dy = DATA / 'cp_defect' / 'data.yaml'
m_def = train('yolo26n.pt', dy, 'defect', epochs=EP['defect'], imgsz=640, batch=16, plots=False)
v = m_def.val(data=str(dy), split='test', imgsz=640, verbose=False, plots=False)
M['defect'] = dict(P=v.box.mp, R=v.box.mr, mAP50=v.box.map50, mAP50_95=v.box.map)
# image-level OK/NG 판정: 이미지 내 max conf ≥ thr → NG
dimgs = sorted((DATA / 'cp_defect' / 'images' / 'test').glob('*.jpg'))
ng = np.array([len(U.label_of(p).read_text().strip()) > 0 for p in dimgs])
mx = np.array([float(r.boxes.conf.max()) if len(r.boxes) else 0. for r in m_def.predict(dimgs, conf=.01, verbose=False, stream=True)])
op = pd.DataFrame([dict(thr=t, escape=(~(mx >= t) & ng).sum() / ng.sum(), overkill=((mx >= t) & ~ng).sum() / (~ng).sum()) for t in (.1, .25, .4, .5)]).set_index('thr')
M['defect']['oknG'] = op.round(3).to_dict('index'); display(pd.Series(M['defect']).to_frame().T.drop(columns='oknG').round(3)); display(op.round(3))
fig, axs = plt.subplots(1, 3, figsize=(15, 5.2))
for ax, p in zip(axs, [p for p, g in zip(dimgs, ng) if g][:3]):
    im = m_def.predict(p, conf=.25, verbose=False)[0].plot(line_width=1)
    for l in U.label_of(p).read_text().split('\\n'):
        if l: _, x, y, w, h = map(float, l.split()); cv2.rectangle(im, (int((x - w / 2) * 640), int((y - h / 2) * 640)), (int((x + w / 2) * 640), int((y + h / 2) * 640)), (0, 255, 0), 1)
    ax.imshow(im[..., ::-1]); ax.axis('off')
fig.suptitle('green = GT scratch, blue = pred'); show(fig, 'defect.png')
""")

md("## 10. Area Measurement (pixel)\n`retina_masks=True`(원본 해상도 mask) → 예측 mask 픽셀 수 vs GT polygon raster 픽셀 수. 매칭 = 같은 class, mask IoU ≥ 0.5.")
code("""
rows = []
for p, r in zip(test_imgs, m_seg.predict(test_imgs, conf=.25 if not QUICK else .01, retina_masks=True, verbose=False, stream=True)):
    P_ = U.read_polys(U.label_of(p))
    if r.masks is None or not P_: continue
    gm = torch.as_tensor(np.stack([U.poly_mask(q) for _, q in P_])).bool(); gc = [c for c, _ in P_]
    pm = r.masks.data.bool(); pcl = r.boxes.cls.int().tolist()
    for gi, pi, iou in U.match_masks(pm, pcl, gm, gc):
        rows.append(dict(cls=U.CLASSES[gc[gi]], gt_px=int(gm[gi].sum()), pred_px=int(pm[pi].sum()), iou=iou))
ar = pd.DataFrame(rows, columns=['cls', 'gt_px', 'pred_px', 'iou']); ar['rel_err'] = (ar.pred_px - ar.gt_px) / ar.gt_px
M['area'] = dict(n=len(ar), med_abs_rel=ar.rel_err.abs().median(), p90_abs_rel=ar.rel_err.abs().quantile(.9), bias=ar.rel_err.median())
tab = ar.groupby('cls').agg(n=('gt_px', 'size'), gt_med=('gt_px', 'median'), med_abs_rel=('rel_err', lambda x: x.abs().median()), bias=('rel_err', 'median')).round(3)
display(tab.sort_values('gt_med').T); print({k: round(float(v), 3) for k, v in M['area'].items()})
fig, axs = plt.subplots(1, 2, figsize=(12, 4.5))
axs[0].loglog(ar.gt_px, ar.pred_px, '.', ms=3, alpha=.5); l = [ar.gt_px.min(), ar.gt_px.max()]; axs[0].plot(l, l, 'k--', lw=.8)
axs[0].set_xlabel('GT area [px]'); axs[0].set_ylabel('pred area [px]'); axs[0].set_title(f'n={len(ar)}  median |rel err|={M["area"]["med_abs_rel"]:.1%}')
ar['bin'] = pd.cut(ar.gt_px, [0, 1024, 4096, 16384, 65536, 1e6], labels=['<32²', '32-64²', '64-128²', '128-256²', '>256²'])
ar.boxplot('rel_err', by='bin', ax=axs[1], showfliers=False); axs[1].axhline(0, c='k', lw=.8); axs[1].set_title('relative error by GT size'); axs[1].set_xlabel(''); fig.suptitle('')
show(fig, 'area.png')
""")
code("""
# px → 물리 면적 환산 예: wheel 지름(가정 650 mm)을 scale reference로 사용 — 같은 평면·정측면일 때만 유효
p = next(q for q in test_imgs if sum(c == U.CID['wheel'] for c, _ in U.read_polys(U.label_of(q))) == 2)
r = m_seg.predict(p, conf=.4 if not QUICK else .01, retina_masks=True, verbose=False)[0]; cls = r.boxes.cls.int().tolist(); px_area = r.masks.data.sum((1, 2)).tolist() if r.masks is not None else []
wheel_d = np.median([float(b[3] - b[1]) for b, c in zip(r.boxes.xyxy, cls) if c == U.CID['wheel']] or [np.nan])
mm_per_px = 650 / wheel_d
print(f'{p.name}: wheel bbox height {wheel_d:.0f} px → {mm_per_px:.2f} mm/px')
display(pd.DataFrame([(U.CLASSES[c], a, a * mm_per_px ** 2 / 1e4) for c, a in zip(cls, px_area)], columns=['part', 'area px', 'area cm² (est.)']).round(0))
""")

md("## 11. 요약")
code("""
S = pd.DataFrame([
    ('1 Classification', 'top1 / top5', f"{M['cls']['top1']:.3f} / {M['cls']['top5']:.3f}"),
    ('2 Object Detection', 'Box mAP50 / 50-95', f"{M['det']['mAP50']:.3f} / {M['det']['mAP50_95']:.3f}"),
    ('3 Instance Segmentation', 'Mask mAP50 / 50-95', f"{M['seg']['mAP50']:.3f} / {M['seg']['mAP50_95']:.3f}"),
    ('4 Pose', 'OKS mAP50 / 50-95', f"{M['pose']['pose_mAP50']:.3f} / {M['pose']['pose_mAP50_95']:.3f}"),
    ('5 OBB', 'mAP50 / 50-95', f"{M['obb']['mAP50']:.3f} / {M['obb']['mAP50_95']:.3f}"),
    ('6 Tracking', 'unique IDs / GT', f"{M['track']['ids']} / {M['track']['gt']}"),
    ('7 Counting', 'wheel MAE / exact', f"{M['count']['wheel_MAE']:.3f} / {M['count']['wheel_exact']:.1%}"),
    ('8 Small Object', 'mAP50 small: full → SAHI', ' → '.join(f"{v['mAP50 small']:.3f}" for v in M['small'].values())),
    ('9 Defect', 'mAP50 / P / R', f"{M['defect']['mAP50']:.3f} / {M['defect']['P']:.3f} / {M['defect']['R']:.3f}"),
    ('10 Area', 'median |rel err|', f"{M['area']['med_abs_rel']:.1%}"),
], columns=['기능', 'metric', 'test']); display(S)
print({k: round(v, 1) for k, v in T.items()})
json.dump(dict(M=M, T=T, quick=QUICK), open(DATA / 'runs_cp' / 'summary.json', 'w'), indent=1, default=float)
""")

nb.cells = C
nb.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
nbf.write(nb, sys.argv[1])
