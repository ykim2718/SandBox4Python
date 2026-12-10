# YOLO Datasets for Training
Version 8 | Created: 2026-12-10 | Updated: 2026-12-10 16:06 CST

- [1. YOLO Tasks](#1-yolo-tasks)
- [2. Public Dataset Comparison](#2-public-dataset-comparison)
- [3. Dataset Size Comparison](#3-dataset-size-comparison)
- [4. Recommended Datasets for Training](#4-recommended-datasets-for-training)
- [5. Recommended Course Composition](#5-recommended-course-composition)

YOLO 교육용 공개 Dataset을 **이미지 수, 다운로드 용량, 클래스 수, 지원 기능**을 포함하여 재정리했습니다. PCB는 제외했습니다.

다운로드 용량은 데이터셋 버전, 압축 형식 및 train/validation/test 포함 범위에 따라 달라질 수 있습니다.

## 1. YOLO Tasks

Ultralytics YOLO26은 이미지 task 일곱 가지를 지원하고, Tracking과 Counting으로 그 결과를 동영상에 적용합니다.

- Detection (Object Detection)은 이미지나 동영상 frame에서 객체의 위치를 bounding box로 찾고 객체의 class를 정합니다.
- Instance Segmentation은 검출한 객체마다 pixel 단위의 mask를 만듭니다.
- Semantic Segmentation은 이미지의 모든 pixel에 class label을 지정하며, 같은 class의 객체끼리는 구분하지 않습니다.
- Classification은 이미지 전체를 내용에 따라 하나의 class로 분류합니다.
- Pose (Pose Estimation)는 사람의 관절 같은 keypoint의 위치를 찾습니다.
- OBB (Oriented Object Detection)는 bounding box에 회전 각도를 더해 기울어진 객체의 위치를 찾습니다.
- Depth Estimation은 RGB 이미지 한 장에서 pixel마다 거리를 m 단위로 예측합니다.
- Tracking은 track mode에서 동영상 frame마다 검출한 객체를 이어 같은 객체로 추적합니다.
- Counting은 ObjectCounter solution이 선이나 다각형 영역을 지나는 추적 객체를 IN과 OUT으로 셉니다.

출처: [Ultralytics Tasks](https://docs.ultralytics.com/tasks/), [Track Mode](https://docs.ultralytics.com/modes/track/), [Object Counting](https://docs.ultralytics.com/guides/object-counting/).

## 2. Public Dataset Comparison

Table 1. Public datasets for YOLO training

| #     | Dataset                                                                                         | Source                 | Target           | Images     | Size       | Classes | YOLO Tasks                          |
| :---: | :---------------------------------------------------------------------------------------------: | :--------------------: | :--------------: | :--------: | :--------: | :-----: | :---------------------------------: |
| 1     | [NEU-DET](http://faculty.neu.edu.cn/songkechen/zh_CN/zdylm/263270/list/index.htm)               | Northeastern Univ.     | 철강 표면 결함   | 1,800      | 약 23 MB\* | 6       | Detection                           |
| 2     | [Crack-seg](https://docs.ultralytics.com/datasets/segment/crack-seg/)                           | Ultralytics            | 구조물 균열      | 4,029      | 91.6 MB    | 1       | Segmentation                        |
| 3     | [Package-seg](https://docs.ultralytics.com/datasets/segment/package-seg/)                       | Ultralytics            | 물류 포장 상자   | 2,197      | 109 MB     | 1       | Segmentation, Counting              |
| 4     | [Carparts-seg](https://docs.ultralytics.com/datasets/segment/carparts-seg/)                     | Ultralytics            | 자동차 부품      | 3,833      | 142 MB     | 22      | Detection, Segmentation             |
| 5     | [GC10-DET](https://github.com/lvxiaoming2019/GC10-DET-Metallic-Surface-Defect-Datasets)         | GitHub                 | 금속 표면 결함   | 2,294\*    | 314 MB\*   | 10      | Detection                           |
| 6     | [Severstal](https://www.kaggle.com/c/severstal-steel-defect-detection)                          | Kaggle                 | 철강 표면 결함   | 약 18,000  | 1.7 GB     | 4       | Defect Segmentation                 |
| 7     | [DOTA v1.5](https://docs.ultralytics.com/datasets/obb/dota-v2/)                                 | Ultralytics            | 항공·위성 이미지 | 2,806      | 약 2 GB    | 16      | OBB, Small Object Detection         |
| 8     | [VisDrone](https://docs.ultralytics.com/datasets/detect/visdrone/)                              | Ultralytics            | 드론 촬영 이미지 | 8,629      | 약 2 GB    | 10      | Detection, Small Object Detection   |
| 9     | [SKU-110K](https://docs.ultralytics.com/datasets/detect/sku-110k/)                              | Ultralytics            | 매장 진열 상품   | 11,743     | 13.6 GB    | 1       | Dense Object Detection, Counting    |
| 10    | [COCO 2017](https://docs.ultralytics.com/datasets/detect/coco/)                                 | Ultralytics            | 일반 사물        | 123,287    | 20.3 GB    | 80      | Detection, Segmentation, Pose       |

출처: Ultralytics 공식 Dataset 문서, Kaggle 및 공개 연구 데이터 저장소.

\* NEU-DET의 용량은 1,732장으로 재구성된 버전 기준이며, GC10-DET는 정제된 공개 버전 기준입니다. COCO는 Train/Validation 기준입니다. VisDrone의 동영상 Tracking 데이터는 별도입니다.

## 3. Dataset Size Comparison

1 GB 미만인 소규모 Dataset의 용량은 아래 Fig 1입니다.

```text
Small datasets (under 1 GB)

NEU-DET       ###                                         23 MB
Crack-seg     ############                              91.6 MB
Package-seg   ##############                             109 MB
Carparts-seg  ##################                         142 MB
GC10-DET      ########################################   314 MB
```

Fig 1. Download size of small datasets

1 GB 이상인 중·대규모 Dataset의 용량은 아래 Fig 2입니다.

```text
Medium and large datasets (1 GB or more)

Severstal     ###                                         1.7 GB
DOTA v1.5     ####                                          2 GB
VisDrone      ####                                          2 GB
SKU-110K      ###########################                13.6 GB
COCO 2017     ########################################   20.3 GB
```

Fig 2. Download size of medium and large datasets

## 4. Recommended Datasets for Training

데이터 용량, 산업적 활용성, YOLO 기능의 다양성을 종합적으로 고려한 자체 추천 순위입니다.

Table 2. Recommended datasets for training

| #     | Thumbnail                                                                        | Dataset      | Images    | Size   | Classes | YOLO Tasks                        |
| :---: | :------------------------------------------------------------------------------: | :----------: | :-------: | :----: | :-----: | :-------------------------------: |
| 1     | <img src="yolo-datasets-ko_fig/carparts-seg.png" width="204" alt="Carparts-seg"> | Carparts-seg | 3,833     | 142 MB | 22      | Detection, Segmentation           |
| 2     | <img src="yolo-datasets-ko_fig/dota-v1.5.png" width="204" alt="DOTA v1.5">       | DOTA v1.5    | 2,806     | 2 GB   | 16      | OBB, Small Object Detection       |
| 3     | <img src="yolo-datasets-ko_fig/gc10-det.png" width="204" alt="GC10-DET">         | GC10-DET     | 2,294     | 314 MB | 10      | Detection                         |
| 4     | <img src="yolo-datasets-ko_fig/severstal.png" width="204" alt="Severstal">       | Severstal    | 약 18,000 | 1.7 GB | 4       | Defect Segmentation               |
| 5     | <img src="yolo-datasets-ko_fig/visdrone.png" width="204" alt="VisDrone">         | VisDrone     | 8,629     | 2 GB   | 10      | Detection, Small Object Detection |

## 5. Recommended Course Composition

Table 3. Datasets by course stage

| Stage              | Dataset         | Size          | Content                                 |
| :----------------: | :-------------: | :-----------: | :-------------------------------------: |
| Basic              | Carparts-seg    | 142 MB        | Classification, Detection, Segmentation |
| Industrial         | GC10-DET        | 314 MB        | Defect Detection                        |
| Advanced           | DOTA v1.5       | 2 GB          | OBB, Small Object Detection             |
| Real-time          | VisDrone        | 2 GB          | Dense Detection, Counting               |
| Quality Inspection | Severstal       | 1.7 GB        | Defect Segmentation, Quantification     |
| **합계**           | **5개 Dataset** | **약 6.2 GB** |                                         |

Classification, 일부 Detection 및 OBB 실습에는 라벨 변환이 필요합니다. Pose Estimation과 Tracking까지 교육하려면 별도의 데이터가 추가되어야 합니다.

**하나만 선정한다면 Carparts-seg를 추천합니다.** 142 MB라는 작은 용량에도 22개 클래스가 존재하고, 다양한 형상과 크기의 부품을 대상으로 여러 YOLO 기능을 실습할 수 있기 때문입니다.
