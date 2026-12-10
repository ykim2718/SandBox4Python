"""로컬 CPU에서 YOLO 세대별 n 모델 latency 실측 (COCO pretrained, 동일 이미지·동일 스레드). → data/runs_cp/bench.json"""
import json
import time
from pathlib import Path

import numpy as np
import onnxruntime as ort
from ultralytics import YOLO

ROOT = Path(__file__).parent
W = ROOT / "data" / "weights"; W.mkdir(parents=True, exist_ok=True)
IMG = sorted((ROOT / "data" / "carparts-seg" / "images" / "test").glob("*.jpg"))[:20]
MODELS = ["yolov8n", "yolov10n", "yolo11n", "yolo12n", "yolo26n", "yolo11n-seg", "yolo26n-seg"]


def ort_ms(path, n=50):
    so = ort.SessionOptions()
    s = ort.InferenceSession(str(path), so, providers=["CPUExecutionProvider"])
    x = np.random.rand(1, 3, 640, 640).astype(np.float32); name = s.get_inputs()[0].name
    for _ in range(5): s.run(None, {name: x})
    t = []
    for _ in range(n):
        t0 = time.perf_counter(); s.run(None, {name: x}); t.append((time.perf_counter() - t0) * 1e3)
    return float(np.median(t)), float(np.percentile(t, 90))


def e2e_ms(m, **kw):
    for p in IMG[:3]: m.predict(p, verbose=False, **kw)
    sp = []
    for p in IMG:
        r = m.predict(p, verbose=False, **kw)[0]; sp.append(r.speed)
    return {k: float(np.median([s[k] for s in sp])) for k in ("preprocess", "inference", "postprocess")}


out = {}
for name in MODELS:
    m = YOLO(str(W / f"{name}.pt")) if (W / f"{name}.pt").exists() else YOLO(f"{name}.pt")
    nparam = sum(p.numel() for p in m.model.parameters()) / 1e6
    onnx = m.export(format="onnx", imgsz=640, simplify=True, verbose=False)
    med, p90 = ort_ms(onnx)
    row = dict(params_M=nparam, onnx_ms=med, onnx_p90=p90, torch=e2e_ms(YOLO(f"{name}.pt")))
    if name.startswith("yolo26"):
        row["torch_nms_free"] = e2e_ms(YOLO(f"{name}.pt"), nms=False)  # one-to-one head, NMS 생략
    out[name] = row
    print(name, {k: (round(v, 2) if isinstance(v, float) else v) for k, v in row.items()})
json.dump(out, open(ROOT / "data" / "runs_cp" / "bench.json", "w"), indent=1)
