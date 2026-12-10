# YOLO 교육자료 패키지

Ultralytics YOLO 기반 교육자료 2세트입니다. 각 세트는 이론·결과 슬라이드(yStudy 포맷), 실행이 끝난 실습 노트북, 인터랙티브 demo, 재현용 코드로 구성됩니다.

| 세트 | 주제 | 데이터 | 모델 | 슬라이드 |
|---|---|---|---|---|
| `1_Carparts_YOLO26` | YOLO 기능 10종 실습과 YOLO 버전 비교 | Ultralytics Carparts-seg (23 class polygon, 3,156 / 401 / 276장, 640², CC BY 4.0) | **YOLO26n** (seg / cls / pose / obb / detect) | 16장 |
| `2_PCB_YOLO11` | 결함 검출의 small object 문제: full-image resize vs tiling | Kaggle `akhatova/pcb-defects` (693장, 6 class, 2,953 box) | YOLO11n (detect) | 11장 |

학습은 모두 CPU(Intel Core Ultra X7 358H, 16 thread)에서 8~20 epoch로 수행했습니다. 수치는 수렴 전 값이므로 절대 성능보다 방법 간 비교 용도로 읽어야 합니다.

---

## 1. Carparts-seg × YOLO26: 10개 기능

### 1.1 슬라이드 구성 (`YOLO_Carparts_교육자료.pptx`)

| # | 슬라이드 | 내용 |
|---|---|---|
| 1 | Cover | YOLO Tasks on Carparts-seg |
| 2 | YOLO Task Map | Task head / Video / 응용 계층별 기능과 출력, 본 실습 구성 |
| 3 | Shared Backbone, Task-specific Heads | 공통 backbone·neck과 Detect / Segment / Pose / OBB / Classify head |
| 4 | YOLO Lineage → YOLO26 | v8 → v10 → 11 → 12 → 26 핵심 변화 |
| 5 | YOLO11 vs YOLO26: Official Benchmarks | 공식 문서 수치(COCO mAP, CPU ONNX, T4, params, FLOPs), task별 n 모델 비교 |
| 6 | Local CPU Benchmark | 이 PC에서 v8n / v10n / 11n / 12n / 26n과 seg 모델의 ONNX·PyTorch latency, NMS-free 후처리 |
| 7 | Dataset | 크기 분포, 누수 점검(원본 단위 split), 파생 라벨 설계, 학습 예산 |
| 8–15 | 기능별 결과 | 아래 표 |
| 16 | Summary | 10개 기능 test 지표 |

### 1.2 기능별 구성과 test 결과

| # | 기능 | 구성 | Metric | Test |
|---|---|---|---|---|
| 1 | Classification | instance crop(+10%) → 22 class, yolo26n-cls @128 | top1 / top5 | 0.550 / 0.943 |
| 2 | Object Detection | seg 모델의 box branch | Box mAP50 / 50-95 | 0.464 / 0.339 |
| 3 | Instance Segmentation | 원본 polygon, yolo26n-seg @640, 1,200장 subset | Mask mAP50 / 50-95 | 0.462 / 0.336 |
| 4 | Pose Estimation | **파생**: 차량 1대 = 1 instance, 부품 중심 8 keypoint, flip_idx | OKS mAP50 / 50-95 | 0.956 / 0.701 |
| 5 | OBB | **파생**: polygon → minAreaRect, yolo26n-obb @512 | mAP50 | 0.157 |
| 6 | Tracking | **합성** conveyor 영상(test 8장 strip) + ByteTrack | unique ID / GT | 66 / 63 |
| 7 | Counting | 이미지별 개수 + line crossing | wheel MAE / exact | 0.377 / 72.5% |
| 8 | Small Object | COCO size별 AP, full@640 vs SAHI | AP50 small | 0.263 → 0.241 |
| 9 | Defect Detection | **합성** scratch(panel mask 내부), yolo26n detect | mAP50 / P / R | 0.768 / 0.872 / 0.681 |
| 10 | Area (pixel) | retina mask 픽셀 수 vs GT polygon | median \|rel err\| | 4.6% |

### 1.3 결과 해석의 주의점

| 항목 | 내용 |
|---|---|
| OBB가 낮음 | 8 epoch × 800장 × 22 class로 예산이 적고, pretrained(DOTA 항공영상)와 차량 부품의 domain이 다름 |
| SAHI가 오히려 하락 | 원본이 이미 640²라 tile을 upscale하면 학습 때 없던 scale이 되어 FP가 늘어남. PCB 세트(고해상도 원본)와 대비되는 결과 |
| Classification | crop만으로는 좌/우 문맥이 없어 오류 676건 중 293건이 left/right 교환 |
| 합성 데이터 | Tracking 영상과 defect scratch는 합성이라 실제 데이터로 검증하지 않음 |

### 1.4 YOLO 버전 비교 요약

| | YOLO11n | YOLO26n |
|---|---|---|
| COCO mAP50-95 (공식) | 39.5 | 40.9 (NMS-free 40.1) |
| CPU ONNX (공식, Xeon) | 56.1 ms | 38.9 ms |
| CPU ONNX (로컬 실측) | 38.9 ms | 35.5 ms |
| 후처리 (로컬, NMS → `nms=False`) | 0.59 ms | 0.61 → 0.21 ms |
| 주요 변경 | C3k2, C2PSA | NMS-free one-to-one head, DFL 제거, ProgLoss + STAL, MuSGD |

출처: docs.ultralytics.com/models/{yolov8, yolov10, yolo11, yolo12, yolo26}

---

## 2. PCB Defects × YOLO11: tiling 비교

| 항목 | 내용 |
|---|---|
| 가설 | 원본(~3,000 px)을 640으로 줄이면 결함(~64 px)이 ~14 px로 작아지므로 native tiling이 유리할 것 |
| split | PCB board ID 단위 (train 7 / val 2 / test 1 board), leakage 차단 |

| Method | mAP50 | mAP50-95 | P / R @conf 0.5 | s/img (CPU) |
|---|---|---|---|---|
| A full@640 | 0.835 | 0.403 | 0.73 / 0.57 | 0.07 |
| A full@1280 (640 학습) | 0.450 | 0.142 | – | 0.15 |
| B tiling (sliced) | 0.837 | 0.412 | 0.92 / 0.73 | 0.71 |

결론: 이 데이터에서는 가설이 맞지 않았습니다. mAP는 같고, 차이는 class별 AP와 운영점에서 나타납니다. 학습 해상도와 추론 해상도가 다르면 성능이 무너집니다. 한계로 test가 board 1개뿐이고, A와 B의 학습 예산이 다릅니다.

---

## 3. 폴더 구조

```
YOLO_edu/
├─ README.md
├─ 1_Carparts_YOLO26/
│  ├─ YOLO_Carparts_교육자료.pptx     슬라이드 16장
│  ├─ YOLO_Carparts_실습.ipynb        실행 완료(출력 포함)
│  ├─ carparts_utils.py              다운로드, 파생 데이터셋(cls/obb/pose/defect), tracking, SAHI, COCO 평가
│  ├─ build_nb_cp.py                 노트북 생성기
│  ├─ build_slides_cp.py             슬라이드 생성기 (data/ 결과를 읽음)
│  ├─ bench_versions.py              로컬 CPU 버전별 latency 실측
│  ├─ export_demo.py                 demo/data.js 생성 (학습된 weights 필요)
│  ├─ demo/index.html, data.js       인터랙티브 demo (index.html을 브라우저로 열기)
│  └─ data/figs_cp/, data/runs_cp/   figure, summary.json, bench.json, tracks.json, 모델별 results.csv·args.yaml
└─ 2_PCB_YOLO11/
   ├─ YOLO_교육자료.pptx               슬라이드 11장
   ├─ YOLO_PCB_실습.ipynb             실행 완료(출력 포함)
   ├─ yolo_edu_utils.py              VOC→YOLO 변환, board split, tiling, sliced inference, COCO 평가
   ├─ build_nb.py / build_slides.py  노트북·슬라이드 생성기
   ├─ demo/index.html                YOLO detection lab (NMS, PR, IoU, 해상도 lab. 합성 데이터)
   └─ data/figs/, data/runs/         figure, compare.csv, summary.json, oppoint.json
```

학습 weights(best.pt)와 데이터셋은 용량 때문에 이 zip에 넣지 않았습니다. weights는 `YOLO_edu_weights.zip`에 따로 있습니다.

## 4. 재현

| 단계 | 명령 |
|---|---|
| 환경 | Python 3.11, `pip install ultralytics pycocotools onnx onnxruntime onnxslim pandas matplotlib python-pptx nbformat nbconvert kagglehub` |
| Carparts 노트북 | `jupyter nbconvert --execute --inplace YOLO_Carparts_실습.ipynb` (데이터 자동 다운로드, 짧은 파일명으로 풀어 Windows 260자 경로 제한 회피). `YOLO_QUICK=1`이면 1 epoch smoke test |
| PCB 노트북 | `jupyter nbconvert --execute --inplace YOLO_PCB_실습.ipynb` (kagglehub로 공개 데이터 다운로드) |
| 슬라이드 | `python build_slides_cp.py` / `python build_slides.py`. yStudy 템플릿 skill(`ystudy.py`)이 필요하며 경로는 스크립트 상단에 있음 |
| GPU | 노트북의 `DEVICE = 'cpu'`를 `0`으로 바꾸고 epoch와 subset을 늘림 |

| 소요 (CPU) | Carparts | PCB |
|---|---|---|
| 학습 | seg 49 · cls 4 · pose 8 · obb 12 · defect 12분 | A 30 · B 37분 |

## 5. Demo (claude.ai artifact, 비공개)

| Demo | 링크 |
|---|---|
| YOLO tasks lab (Carparts, YOLO26) | https://claude.ai/artifact/4S4mvXJpqHEyBq8YcCSpKZ |
| YOLO detection lab (PCB) | https://claude.ai/artifact/FBGMRf48d4zyakm7GBZC67 |

Yongshik Kim · Dec. 10, 2026
