"""YOLO 기능별 교육 슬라이드 (yStudy 포맷) — Carparts-seg. 결과는 data/runs_cp/summary.json + data/figs_cp/*.png.

Changelog:
    0.1.0: add a verification slide for the 10 tasks before the Summary slide.
"""
__author__ = 'yRocket'
__version__ = "0.1.0+20261210"  # Semantic Versioning: Major.Minor.Patch+YYYYMMDD

import json
import sys
from pathlib import Path

sys.path.insert(0, r"C:\Users\ykim3\.claude\skills\ystudy-slides\scripts")
from ystudy import Deck, C  # noqa: E402

ROOT = Path(__file__).parent
FIG = ROOT / "data" / "figs_cp"
S = json.loads((ROOT / "data" / "runs_cp" / "summary.json").read_text())
M, T = S["M"], S["T"]
f3 = lambda v: f"{v:.3f}"
pct = lambda v: f"{v:.1%}"


def table(d, s, x, y, cols, header, rows, size=11.5, rh=0.34, red=()):
    """header 1행(navy) + body(note bg). red = {(row, col)} 강조."""
    for j, h in enumerate(header):
        d.box(s, x + sum(cols[:j]), y, cols[j] - 0.04, rh, h, fill=C.NAVY_BOX, size=size)
    for i, r in enumerate(rows):
        yy = y + (i + 1) * (rh + 0.04)
        for j, v in enumerate(r):
            v = str(v)
            d.box(s, x + sum(cols[:j]), yy, cols[j] - 0.04, rh, ("{{" + v + "}}") if (i, j) in red else v,
                  fill=C.NOTE_BG, fg=C.NAVY, size=size, bold=(j == 0))
    return y + (len(rows) + 1) * (rh + 0.04)


def img(d, s, name, x, y, w=None, h=None):
    p = FIG / name
    if p.exists():
        d.image(s, str(p), x, y, w=w, h=h)


d = Deck(date="Dec. 10, 2026")
d.cover("YOLO Tasks on", "Carparts-seg", period="Classification → Area Measurement · 10개 기능 실습", author="Yongshik Kim")

# 1 YOLO 기능 맵 -------------------------------------------------------------
s = d.content("YOLO Task Map", subtitle="하나의 backbone/neck 위에 task head만 교체, 그 위에 응용 기능 조합")
d.matrix(s, ["Layer", "기능", "출력", "본 실습 구성 (Carparts-seg)"], [
    dict(color=C.IA, name="Task head", desc="모델 자체",
         cells=["Classification · Detection · Instance Seg · Pose · OBB",
                "class prob · xyxy+cls · + mask coef·proto · + keypoint(x,y,v) · xywhθ",
                "seg(원본 polygon), cls·pose·obb는 polygon에서 파생 라벨"]),
    dict(color=C.APC, name="Video", desc="시간축 연결",
         cells=["Tracking · Counting", "track ID · line crossing / per-frame count", "test 이미지 strip 합성 영상 + ByteTrack"]),
    dict(color=C.FDC, name="응용", desc="검사·계측",
         cells=["Small Object · Defect · Area (pixel)", "size별 AP · 결함 box · mask 픽셀 면적",
                "SAHI slice / 합성 scratch / mask vs GT 면적"]),
], y=1.35, row_h=1.45, col_w=[1.6, 2.6, 2.75, 2.74])
d.footnote(s, "Ultralytics YOLO26n 계열, CPU(Core Ultra 7) 학습 · 모든 수치는 test split(276장) 기준")

# 2 Architecture ------------------------------------------------------------
s = d.content("Shared Backbone, Task-specific Heads", kicker="YOLO26")
d.box(s, 0.55, 3.35, 1.05, 1.0, "Input\n640²", fill=C.NAVY_BOX, size=13, rounded=True)
d.panel(s, 1.85, 1.75, 2.3, 4.7, "Backbone + Neck", label_size=15)
d.text(s, 2.0, 2.2, 2.0, 4.0, "C3k2 · SPPF · C2PSA\n(YOLO11 계승)\n\nPAN-FPN\nP3 /8 · P4 /16 · P5 /32\n\n공통 feature\n(task 무관)", size=12, color=C.NAVY)
heads = [("Detect", C.IA, "ltrb 회귀(DFL 제거) + cls\none2one / one2many"), ("Segment", C.APC, "Detect + mask coef 32\n+ Proto(P3, 160²)"),
         ("Pose", C.AGENT, "Detect + K×(x, y, v)"), ("OBB", C.FDC, "Detect + angle θ\n(ProbIoU loss)"), ("Classify", C.VM, "P5 GAP → FC (단일 label)")]
for i, (n, col, b) in enumerate(heads):
    d.card(s, 4.6, 1.75 + i * 0.95, 2.6, 0.85, color=col, title=n, body=b, title_size=13, body_size=10)
    d.arrow(s, 4.18, 4.1, 4.57, 2.17 + i * 0.95, w=1.5)
d.panel(s, 7.55, 1.75, 2.75, 4.7, "응용 (후처리)", label_size=15)
d.dots(s, ["Tracking: ByteTrack (Kalman + 2단 association)", "Counting: ID × line crossing", "Small object: SAHI slice + NMS 병합",
           "Defect: detect head, 1 class", "Area: Σ mask pixel → scale 환산"], 7.7, 2.2, 2.5, 4.1, size=11)
d.footnote(s, "Head 교체 = 마지막 layer만 재초기화, backbone/neck은 COCO(DOTA/ImageNet) pretrained 재사용 · ProgLoss + STAL, MuSGD")

# 2a Lineage -----------------------------------------------------------------
s = d.content("YOLO Lineage → YOLO26", subtitle="anchor → anchor-free → NMS-free · Ultralytics 공식 문서 기준")
rows = [("YOLOv8 (2023.01)", "anchor-free decoupled head, DFL, TAL · Ultralytics 생태계 표준화 (detect/seg/pose/obb/cls)"),
        ("YOLOv10 (2024.05)", "one-to-one + one-to-many dual assignment → {{NMS 제거}} 개념 도입 (Tsinghua)"),
        ("YOLO11 (2024.09)", "C3k2, C2PSA attention · v8 대비 params↓·mAP↑"),
        ("YOLO12 (2025 초)", "area attention 중심 · 공식: 학습 불안정·메모리↑·CPU 느림 → 벤치마크·연구용, detect weight만 제공"),
        ("YOLO26 (최신)", "{{NMS-free end-to-end head (nms=False)}}, DFL 제거, ProgLoss + STAL, MuSGD · 5개 task · {{본 실습 모델}}")]
y = 1.45
for k, v in rows:
    d.box(s, 0.6, y, 2.6, 0.78, k, fill=C.NAVY_BOX, size=13, rounded=True, radius=0.08)
    d.text(s, 3.35, y, 6.95, 0.78, v, size=13, anchor="m")
    y += 0.92
d.footnote(s, "출처: docs.ultralytics.com/models/{yolov8, yolov10, yolo11, yolo12, yolo26} · Ultralytics 권고: 신규 프로젝트 YOLO26, production은 YOLO11/YOLO26", y=6.5)

# 2b YOLO11 vs YOLO26 (official) ---------------------------------------------
s = d.content("YOLO11 vs YOLO26: Official Benchmarks", subtitle="COCO val · 640 · CPU ONNX / T4 TensorRT — 공식 표 그대로", title_size=24)
det = [("YOLOv8n", "37.3", "–", "80.4", "0.99*", "3.2", "8.7"), ("YOLOv10n", "38.5", "–", "–", "1.84", "2.3†", "6.7"),
       ("YOLO11n", "39.5", "–", "56.1", "1.5", "2.6", "6.5"), ("YOLO12n", "40.6", "–", "–", "1.64", "2.6", "7.5"),
       ("YOLO26n", "40.9", "40.1", "38.9", "1.7", "2.4", "5.5")]
table(d, s, 0.55, 1.4, [1.3, 1.05, 1.05, 1.1, 1.0, 0.85, 0.85], ["Detect", "mAP50-95", "e2e", "CPU ms", "T4 ms", "Params", "GFLOPs"],
      [list(r) for r in det], size=11, rh=0.31, red={(4, 1), (4, 3)})
tk_ = [("Seg (box/mask)", "38.9 / 32.0", "39.6 / 33.9", "65.9 → 53.3"), ("Pose (50-95)", "50.0", "57.2", "52.4 → 40.3"),
       ("OBB DOTA (mAP50)", "78.4", "78.9", "117.6 → 97.7"), ("Cls ImageNet top1", "70.0", "71.4", "5.0 → 5.0")]
table(d, s, 0.55, 3.85, [1.9, 1.35, 1.35, 1.6], ["n 모델 task", "YOLO11n", "YOLO26n (e2e)", "CPU ms 11→26"], [list(r) for r in tk_], size=11, rh=0.31, red={(1, 2)})
d.bullets(s, [("YOLO26 변경점", ["NMS-free one-to-one head (opt-in `nms=False`) · 두 head 동시 학습",
                               "DFL 제거 → head 단순, export 호환", "ProgLoss + {{STAL}}(small-target-aware assignment)",
                               "MuSGD (Muon + SGD)", "Pose RLE · Seg semantic loss + proto 개선 · OBB angle loss"])],
          x=7.85, y=1.4, w=2.5, size1=13, size2=10.5, gap=False)
d.footnote(s, "* YOLOv8 GPU 수치는 A100 TensorRT · † YOLOv10 params는 논문 프로토콜 표 · YOLO12: CPU 수치 미기재 · OBB 1024, cls 224", y=6.55, size=10)

# 2c Local CPU benchmark ------------------------------------------------------
BP = ROOT / "data" / "runs_cp" / "bench.json"
if BP.exists():
    B = json.loads(BP.read_text())
    s = d.content("Local CPU Benchmark", subtitle="이 PC(Core Ultra 7, 16 thread) · COCO pretrained n 모델 · 640² · batch 1")
    rows = []
    for k, v in B.items():
        t = v["torch"]
        rows.append([k, f"{v['params_M']:.2f}", f"{v['onnx_ms']:.1f}", f"{t['inference']:.1f}", f"{t['postprocess']:.2f}",
                     f"{v['torch_nms_free']['postprocess']:.2f}" if v.get("torch_nms_free") else "–"])
    table(d, s, 0.55, 1.45, [1.75, 1.15, 1.5, 1.7, 1.75, 1.75], ["Model", "Params M†", "ONNX ms", "PyTorch infer ms", "post ms (NMS)", "post ms (nms=False)"],
          rows, size=11.5, rh=0.36)
    b11, b26 = B.get("yolo11n"), B.get("yolo26n")
    if b11 and b26:
        d.note_box(s, 0.55, 5.0, 9.75, 1.25, [
            ("ONNX", f"YOLO26n {b26['onnx_ms']:.1f} ms vs YOLO11n {b11['onnx_ms']:.1f} ms → {(1 - b26['onnx_ms'] / b11['onnx_ms']):.0%} 단축 (공식 Xeon 표: −31%)", C.ACCENT),
            ("적용", "본 실습 5개 모델 모두 YOLO26n · YOLO11과 코드 동일(weights 이름만 교체)", C.ACCENT)], size=11.5)
    d.footnote(s, "ONNX Runtime CPU median of 50 · PyTorch = Ultralytics predict speed median (Carparts test 20장) · † 학습 그래프 기준(fuse 전, 공식 표는 fused)", y=6.55, size=10)

# 3 Dataset ------------------------------------------------------------------
s = d.content("Dataset: Carparts-seg", subtitle="Ultralytics 공식 · 23 class polygon · 3,156 / 401 / 276장 (640²) · CC BY 4.0")
img(d, s, "size_hist.png", 0.55, 1.5, w=5.3)
d.note_box(s, 0.55, 4.25, 5.3, 2.2, [("누수 점검", "Roboflow 증강 사본(원본 585장 × ~6.5)", C.ACCENT),
                                    ("분리", "원본 단위 split 457 / 78 / 50, 교집합 {{0}}", C.ACCENT),
                                    ("Small", "mirror · light median ≈ 35 px (COCO small 경계)", C.ACCENT),
                                    ("Large", "bumper · hood · trunk ≈ 200 px+", C.ACCENT)])
d.bullets(s, [("파생 라벨 (polygon 1개 → 4 task)", ["**cls**: instance bbox crop(+10%) → 22 class ImageFolder",
                                               "**OBB**: cv2.minAreaRect(polygon)",
                                               "**Pose**: 차량 1대 instance, 부품 중심 8 keypoint, flip_idx로 L/R 교환",
                                               "**Defect**: panel mask 내 scratch 합성 (20% 정상 이미지)"]),
              ("학습 예산 (CPU)", [f"seg {T.get('seg', 0):.0f} · cls {T.get('cls', 0):.0f} · pose {T.get('pose', 0):.0f} · obb {T.get('obb', 0):.0f} · defect {T.get('defect', 0):.0f} min",
                               "모두 8 epoch, subset 학습 → 수렴 전 수치"])],
          x=6.05, y=1.45, w=4.3, size1=14, size2=12, gap=True)

# 4 Classification -----------------------------------------------------------
c = M["cls"]
s = d.content("1 · Classification", subtitle=f"부품 crop 22 class — top1 {f3(c['top1'])} · 오류 {c['err']}건 중 좌/우 교환 {c['lr_swap']}건")
img(d, s, "cls_cm.png", 0.5, 1.4, h=5.3)
d.bullets(s, [("구성", ["yolo26n-cls · imgsz 128 · class당 train 300 crop", f"test {c['n_test']} crop: top1 {f3(c['top1'])} / top5 {f3(c['top5'])}"]),
              ("해석", ["crop에는 차량 방향 문맥이 없음 → left/right, front/back 쌍 혼동",
                       "{{분류기는 '무엇'만, 위치·관계는 detection/seg 문맥 필요}}",
                       "공정 적용: defect patch 분류(ADC)는 crop 크기·문맥 포함 범위가 설계 변수"])],
          x=6.0, y=1.45, w=4.35, size1=14, size2=12)

# 5 Detection + Segmentation -------------------------------------------------
dt, sg = M["det"], M["seg"]
s = d.content("2 · Detection  &  3 · Instance Segmentation", subtitle="동일 seg 모델의 box branch와 mask branch", title_size=24)
img(d, s, "det_seg.png", 0.5, 1.35, w=9.8)
y = table(d, s, 0.55, 4.85, [1.4, 1.3, 1.3], ["test", "mAP50", "mAP50-95"],
          [["Box", f3(dt["mAP50"]), f3(dt["mAP50_95"])], ["Mask", f3(sg["mAP50"]), f3(sg["mAP50_95"])]])
pc = M["seg_cls"]["mask AP50"]
worst = sorted(pc.items(), key=lambda kv: kv[1])[:4]; best = sorted(pc.items(), key=lambda kv: -kv[1])[:3]
d.note_box(s, 4.75, 4.85, 5.55, 1.15, [("Mask AP50 하위", " · ".join(f"{k} {v:.2f}" for k, v in worst), C.RED),
                                     ("상위", " · ".join(f"{k} {v:.2f}" for k, v in best), C.APC[0])], size=11)
d.footnote(s, "mask = Σ coef_k · Proto_k (P3 해상도 160² → upsample) → 경계 정밀도는 P3 stride에 묶임 · seg 8 epoch × 1,200장 subset", y=6.55, size=10)

# 6 Pose ---------------------------------------------------------------------
p = M["pose"]
s = d.content("4 · Pose Estimation", subtitle=f"차량 keypoint 8점 (파생) — OKS mAP50 {f3(p['pose_mAP50'])} · box mAP50 {f3(p['box_mAP50'])}")
img(d, s, "pose.png", 0.5, 1.4, w=9.8)
d.bullets(s, [("라벨 설계", ["keypoint = front L/R light, back L/R light, L/R mirror, hood, trunk 중심 · 미존재 v=0",
                          "flip_idx [1,0,3,2,5,4,6,7]: 좌우 flip aug 시 L/R keypoint 교환 → 미설정 시 label noise"]),
              ("평가", ["OKS = exp(−d²/2s²κ²), κ: keypoint별 허용 오차 (사용자 정의 kpt는 균등 κ)",
                        "{{용도}}: 차량 방향(front/rear/side) 추정, 부품 위치 기반 정렬(registration)"])],
          x=0.6, y=4.15, w=9.7, size1=14, size2=12)

# 7 OBB ----------------------------------------------------------------------
o, fr = M["obb"], M["fill"]
s = d.content("5 · OBB (Oriented Bounding Box)", subtitle=f"polygon → minAreaRect (파생) — mAP50 {f3(o['mAP50'])}")
img(d, s, "obb.png", 0.5, 1.5, w=5.5)
table(d, s, 6.15, 1.5, [1.7, 1.15, 1.15], ["GT fill ratio", "AABB", "OBB"], [["median", f3(fr["AABB"]), f3(fr["OBB"])]], red={(0, 2)})
d.bullets(s, [("왜 OBB", ["fill ratio = polygon 면적 / box 면적", "회전·사선 부품에서 AABB는 배경·이웃 부품 포함 → NMS 오억제"]),
              ("학습", ["xywhθ + ProbIoU loss (θ 주기성 처리)", "yolo26n-obb(DOTA pretrained) · imgsz 512", "{{mAP 0.157 = 예산 부족}}: 8 epoch × 800장 × 22 class, 항공영상→차량 domain 전이"])],
          x=6.1, y=2.45, w=4.25, size1=14, size2=12)
d.footnote(s, "반도체 적용: die/패턴 회전 정렬, 사선 scratch·crack, wafer map 상 기울어진 결함 cluster", y=6.55)

# 8 Tracking & Counting ------------------------------------------------------
tk, cn = M["track"], M["count"]
s = d.content("6 · Tracking  &  7 · Counting", subtitle="합성 conveyor 영상: test 8장 strip, 960×640 창 24 px/frame 이동", title_size=24)
img(d, s, "track.png", 0.5, 1.35, w=9.8)
img(d, s, "count.png", 0.55, 3.2, h=3.2)
table(d, s, 4.75, 3.3, [2.55, 1.35, 1.6], ["Metric", "값", "GT / 기준"], [
    ["frames · FPS(CPU)", f"{tk['frames']} · {tk['fps']:.1f}", "-"],
    ["unique track ID", tk["ids"], tk["gt"]],
    ["line crossing", tk["crossed"], tk["gt"]],
    ["wheel crossing", cn["cross_wheel"], cn["gt_wheel_video"]],
    ["wheel count MAE", f3(cn["wheel_MAE"]), "per image"],
    ["wheel exact", pct(cn["wheel_exact"]), "per image"],
], size=11, rh=0.32)
d.footnote(s, "ID 수 > GT = ID switch/fragment · crossing < GT = line 이전 소실/미검 → counting 정확도는 tracker 연속성에 지배됨", y=6.6, size=10)

# 9 Small object -------------------------------------------------------------
sm = M["small"]; ks = list(sm.keys())
s = d.content("8 · Small Object Detection", subtitle="COCO size별 AP · full@640 vs SAHI(full + 384 tile → 640 upscale)")
rows = []
for k in ks:
    v = sm[k]
    rows.append([k.split(" (")[0], f3(v["mAP50 small"]), f3(v["mAP50 medium"]), f3(v["mAP50 large"]), f3(v["mAP50 all"]), f"{v['s/img']:.2f}"])
table(d, s, 0.55, 1.5, [1.6, 1.3, 1.3, 1.3, 1.3, 1.05], ["Method", "AP50 small", "AP50 medium", "AP50 large", "AP50 all", "s/img"], rows, size=12, rh=0.38)
cl = ["left_mirror", "right_mirror", "back_light", "front_light", "wheel"]
rows = [[c] + [f3(sm[k][f"AP50 {c}"]) for k in ks] + [f"{sm[ks[1]][f'AP50 {c}'] - sm[ks[0]][f'AP50 {c}']:+.3f}"] for c in cl]
table(d, s, 0.55, 3.0, [1.6, 1.3, 1.3, 1.3], ["class", "full", "SAHI", "Δ"], rows, size=12, rh=0.36)
d.bullets(s, [("원리", ["tile 384 → 640 upscale = 1.67× → 35 px 부품이 ~58 px (P3 7 cell)",
                      "full 예측과 합쳐 large object 절단 보완 → class-wise NMS"]),
              ("결과 해석", ["{{SAHI가 오히려 하락}}: 640 원본 학습 모델에 1.67× upscale tile = 학습에 없던 scale·잘린 문맥", "→ tile 단위 FP 증가, 병합 NMS로 제거 불충분", "원본이 이미 640²: SAHI는 고해상도 원본에서만 유효 (PCB 실습과 대비)", "추론 4×(0.08 → 0.32 s/img)"])],
          x=6.0, y=3.0, w=4.35, size1=14, size2=12)
d.footnote(s, "small < 32², medium < 96² px (polygon 면적 기준) · pycocotools maxDets 1000", y=6.6)

# 10 Defect ------------------------------------------------------------------
df = M["defect"]; ok = df["oknG"]
s = d.content("9 · Defect Detection", subtitle=f"합성 scratch (panel mask 내부) — mAP50 {f3(df['mAP50'])} · P {f3(df['P'])} · R {f3(df['R'])}")
img(d, s, "defect.png", 1.1, 1.3, w=8.6)
rows = [[t, pct(v["escape"]), pct(v["overkill"])] for t, v in ok.items()]
table(d, s, 0.55, 4.6, [1.2, 1.4, 1.4], ["conf thr", "escape (미검)", "overkill (과검)"], rows, size=11, rh=0.3)
d.bullets(s, [("합성 규칙", ["곡선 polyline, 두께 1~3 px, 길이 30~110 px, 밝음 70%/어두움 30%, alpha 0.55~0.9",
                          "test 276장 중 정상 56장 → image-level OK/NG 판정"]),
              ("한계", ["{{합성 분포 = 실결함 분포 아님}}: 실제 적용 시 실결함 소량 + 합성 pretrain 구성"])],
          x=4.95, y=4.55, w=5.4, size1=13, size2=11, gap=False)

# 11 Area --------------------------------------------------------------------
a = M["area"]
s = d.content("10 · Area Measurement (pixel)", subtitle=f"retina mask 픽셀 수 vs GT polygon — median |rel err| {pct(a['med_abs_rel'])} (n={a['n']})")
img(d, s, "area.png", 1.2, 1.35, w=8.4)
d.bullets(s, [("측정", ["area_px = Σ mask(retina_masks=True, 원본 해상도) · 매칭: 같은 class, mask IoU ≥ 0.5",
                      f"median bias {a['bias']:+.1%} · p90 |rel err| {pct(a['p90_abs_rel'])} → {{{{small 부품일수록 상대오차 증가}}}}"]),
              ("물리 단위", ["scale reference(wheel ⌀ 650 mm 가정) → mm/px · 원근 왜곡 미보정 시 같은 평면에서만 유효",
                          "반도체: SEM/광학 pixel size 고정 → CD·void·particle 면적 직접 환산"])],
          x=0.6, y=4.65, w=9.7, size1=14, size2=12, gap=False)

# 12 Verification ------------------------------------------------------------
smk = list(M["small"].values())
s = d.content("Verification: 10 Tasks", subtitle="기능별 검증 데이터 · 방법 · test 결과 · 한계")
rows = [["1 Classification", f"test crop {c['n_test']:,}개", "top1 / top5", f"{f3(c['top1'])} / {f3(c['top5'])}",
         f"오류 {c['err']} 중 L/R 교환 {c['lr_swap']}"],
        ["2 Object Detection", "test 276장", "Box mAP50 / 50-95", f"{f3(dt['mAP50'])} / {f3(dt['mAP50_95'])}",
         "8 epoch · 수렴 전"],
        ["3 Instance Seg", "test 276장", "Mask mAP50 / 50-95", f"{f3(sg['mAP50'])} / {f3(sg['mAP50_95'])}",
         "light · door AP50 < 0.15"],
        ["4 Pose Estimation", "test 파생 keypoint", "OKS mAP50 / 50-95", f"{f3(p['pose_mAP50'])} / {f3(p['pose_mAP50_95'])}",
         "keypoint 라벨이 파생"],
        ["5 OBB", "test minAreaRect", "mAP50 / 50-95", f"{f3(o['mAP50'])} / {f3(o['mAP50_95'])}",
         "{{예산 부족 · domain 차이}}"],
        ["6 Tracking", f"합성 영상 {tk['frames']} frame", "unique ID vs GT", f"{tk['ids']} / {tk['gt']}",
         "ID switch · 합성 영상"],
        ["7 Counting", "test 276장 · 합성 영상", "wheel MAE / exact", f"{f3(cn['wheel_MAE'])} / {pct(cn['wheel_exact'])}",
         f"line crossing {tk['crossed']} / {tk['gt']}"],
        ["8 Small Object", "test · COCO size", "AP50 small full → SAHI",
         f"{f3(smk[0]['mAP50 small'])} → {f3(smk[1]['mAP50 small'])}", "{{SAHI가 하락}}"],
        ["9 Defect Detection", "합성 scratch test", "mAP50 / P / R", f"{f3(df['mAP50'])} / {f3(df['P'])} / {f3(df['R'])}",
         "{{합성 분포 ≠ 실결함}}"],
        ["10 Area (pixel)", f"매칭 mask {a['n']:,}개", "median |rel err|", pct(a["med_abs_rel"]),
         f"p90 {pct(a['p90_abs_rel'])} · small↑"]]
table(d, s, 0.55, 1.3, [1.95, 2.0, 2.05, 1.7, 2.05], ["기능", "검증 데이터", "방법 · 지표", "Test", "한계"], rows,
      size=10.5, rh=0.4)
d.footnote(s, "모든 값은 data/runs_cp/summary.json · 학습은 CPU 8 epoch subset → 절대 수치보다 기능 간 비교용", y=6.6, size=10)

# 13 Summary -----------------------------------------------------------------
s = d.content("Summary: 10 Tasks on One Dataset")
rows = [["1 Classification", "top1 / top5", f"{f3(c['top1'])} / {f3(c['top5'])}"],
        ["2 Object Detection", "Box mAP50 / 50-95", f"{f3(dt['mAP50'])} / {f3(dt['mAP50_95'])}"],
        ["3 Instance Segmentation", "Mask mAP50 / 50-95", f"{f3(sg['mAP50'])} / {f3(sg['mAP50_95'])}"],
        ["4 Pose Estimation", "OKS mAP50 / 50-95", f"{f3(p['pose_mAP50'])} / {f3(p['pose_mAP50_95'])}"],
        ["5 OBB", "mAP50 / 50-95", f"{f3(o['mAP50'])} / {f3(o['mAP50_95'])}"],
        ["6 Tracking", "unique ID / GT", f"{tk['ids']} / {tk['gt']}"],
        ["7 Counting", "wheel MAE / exact", f"{f3(cn['wheel_MAE'])} / {pct(cn['wheel_exact'])}"],
        ["8 Small Object", "AP50 small full → SAHI", f"{f3(smk[0]['mAP50 small'])} → {f3(smk[1]['mAP50 small'])}"],
        ["9 Defect Detection", "mAP50 / P / R", f"{f3(df['mAP50'])} / {f3(df['P'])} / {f3(df['R'])}"],
        ["10 Area (pixel)", "median |rel err|", pct(a["med_abs_rel"])]]
table(d, s, 0.55, 1.3, [2.6, 2.4, 2.2], ["기능", "Metric", "Test"], rows, size=12, rh=0.4)
d.note_box(s, 7.95, 1.3, 2.35, 4.75, [("파생 라벨", "cls·pose·obb 모두 seg polygon 1벌에서 생성", C.ACCENT),
                                    ("예산", "CPU · 8 epoch · subset → 절대 수치보다 task 간 구조 비교용", C.ACCENT),
                                    ("합성", "tracking 영상·defect는 합성 → 실데이터 검증 필요", C.RED)], size=11)
d.footnote(s, "노트북: YOLO_Carparts_실습.ipynb (전 과정 재현) · demo: YOLO Tasks lab (artifact)", y=6.6)

out = ROOT / "YOLO_Carparts_교육자료.pptx"
d.save(str(out))
print(out)
