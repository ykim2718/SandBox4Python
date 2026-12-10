# CNN Basic 2023
Version 1 | Created: 2026-12-10 | Updated: 2026-12-10 05:23 CST

## 1. Purpose

**Problem Statement**:<br>
Convolutional Neural Network (CNN) 을 처음 배우는 사람이 parameter 수, 출력 크기, 학습 안정화 기법을 실제 data 로 실행해 확인할 실습 자료가 필요하다.

**Goal**:

1. 이 folder 의 어느 파일이 어떤 CNN 주제를 다루고, 어떤 순서로 실행하는지 안다.
2. 각 notebook 이 무엇을 보이는지, 저장된 출력의 수치와 함께 안다.
3. 적어 둔 package 로 notebook 을 다시 실행할 수 있다.

**Non-Goal**:

- Object detection 과 segmentation 은 다루지 않는다.
- ResNet 이후의 구조 (residual connection, Inception, MobileNet) 는 다루지 않는다.
- GPU 설정과 분산 학습은 다루지 않는다.

## 2. Summary

1. 이 folder 에는 번호 순서로 실행하는 Jupyter notebook 다섯 개, 다섯 notebook 이 함께 쓰는 helper module `cnn_utils.py`, 안내 문서 `cnn-basic-ko.md` 가 있다.
2. 모든 notebook 은 CPU 에서 처음부터 끝까지 실행해 출력을 저장했으므로, 다시 실행하지 않아도 학습 log 와 그림을 읽을 수 있다.
3. Notebook 은 TensorFlow, Matplotlib, scikit-image, Jupyter 가 필요하며, 처음 실행할 때 dataset 과 VGG16 weight 를 내려받는다.

## 3. Contents

### 3.1 Files

Table 1. Files in this folder

| File                                 | Role                                                   |
| :----------------------------------: | :----------------------------------------------------: |
| `01-dense-vs-conv.ipynb`             | Notebook 1: fully connected layer 와 Conv2D layer 비교 |
| `02-classic-architectures.ipynb`     | Notebook 2: AlexNet 형태 model 과 VGG-11               |
| `03-dropout-and-normalization.ipynb` | Notebook 3: Dropout, Batch Normalization, Layer Normalization |
| `04-learning-rate-schedule.ipynb`    | Notebook 4: learning rate schedule                     |
| `05-filters-and-feature-maps.ipynb`  | Notebook 5: filter weight 와 feature map               |
| `cnn_utils.py`                       | 다섯 notebook 이 import 하는 helper module             |
| `cnn-basic-ko.md`                    | 목적, 교과 과정, 실행 환경을 적은 안내 문서            |

모든 notebook 은 끝에 Exercise 꼭지가 있으며, 그 notebook 의 code 를 고쳐서 푼다.

### 3.2 Notebooks

Table 2. Notebook topics and saved results

| Notebook | Topic                                                         | Dataset                         | Saved result                                                   |
| :------: | :-----------------------------------------------------------: | :-----------------------------: | :------------------------------------------------------------: |
| 01       | Dense 와 Conv2D 의 parameter 수와 출력 크기, 작은 CNN, LeNet-5 | MNIST, CIFAR-10                 | Dense model 305,290 개, Conv2D model 26,250 개의 parameter      |
| 02       | AlexNet 형태 model, VGG-11                                    | 64 × 64 로 키운 MNIST           | 최고 validation accuracy 0.951 (AlexNet 형태), 0.944 (VGG-11)   |
| 03       | Dropout, Batch Normalization, Layer Normalization             | Fashion-MNIST                   | Dropout 으로 마지막 train 과 validation accuracy 차이가 0.036 에서 0.018 로 줄어듦 |
| 04       | Step decay, exponential decay, `LearningRateScheduler`        | Fashion-MNIST 5,000 개          | 마지막 validation loss 0.454 (고정 learning rate), 0.364 (step decay) |
| 05       | Conv2D filter weight, feature map, VGG16                      | MNIST, scikit-image 고양이 사진 | 직접 학습한 CNN 과 VGG16 `block1` 부터 `block5` 까지의 feature map |

- 01 notebook 은 출력 크기 식을 Keras 가 알려 주는 shape 과 네 경우에서 대조한다. `valid` padding 은 `floor((n - k) / s) + 1`, `same` padding 은 `ceil(n / s)` 이며, `n` 은 입력의 폭, `k` 는 kernel 의 폭, `s` 는 stride 이다.
- 02 notebook 은 CPU 에서 돌도록 입력 64 × 64, 학습 data 5,000 개, epoch 5 로 줄였다. `IMAGE_SIZE = 224` 로 바꾸면 원래 입력 크기가 된다.
- 04 notebook 은 epoch 40 으로 학습한다. `EPOCHS` 를 늘리면 모든 실행이 길어진다.

### 3.3 Helper Module

`cnn_utils.py` 에는 함수 네 개가 있다.

- `load_dataset(name, n_train, n_test)`: `mnist`, `fashion_mnist`, `cifar10` 을 [0, 1] 범위의 `(N, H, W, C)` 배열로 불러온다. `N` 은 표본 수, `H` 와 `W` 는 image 의 높이와 폭, `C` 는 channel 수이다.
- `plot_histories(histories, metric)`: 여러 Keras `History` 의 train 곡선을 점선, validation 곡선을 실선으로 한 그림에 겹쳐 그린다.
- `plot_grid(maps)`: `(H, W, K)` 배열의 `K` 장을 격자로 그린다.
- `set_seed(seed)`: Python, NumPy, TensorFlow 의 seed 를 함께 고정한다.

## 4. Environment

저장된 출력은 TensorFlow 2.17, Keras 3.12, Python 3.10 으로 CPU 에서 실행해 얻었다. 아래 명령으로 package 를 설치하고, `import cnn_utils` 가 module 을 찾도록 이 folder 에서 notebook 을 연다.

```bash
pip install tensorflow matplotlib scikit-image jupyter
jupyter notebook
```

- Dataset 과 VGG16 weight 는 처음 실행할 때 `~/.keras` 아래로 내려받는다.

---

## Appendix A. Terminology

- **Batch Normalization**: batch 안의 평균과 분산으로 channel 마다 값을 표준화한 뒤 학습하는 scale 과 shift 를 적용하는 layer
- **Dropout**: 학습 중 unit 일부의 출력을 무작위로 0 으로 만드는 regularization 방법
- **feature map**: Conv2D layer 의 filter 하나가 입력 전체에서 낸 2 차원 출력
- **Layer Normalization**: 한 표본의 모든 feature 에 걸쳐 평균과 분산을 구해 표준화하는 layer
- **learning rate schedule**: 학습 중 epoch 에 따라 learning rate 를 바꾸는 규칙
