# CNN Basic 2023
Version 1 | Created: 2026-12-09 | Updated: 2026-12-10 05:23 CST

## 1. Purpose

**Problem Statement**:<br>
Convolutional Neural Network (CNN) 을 처음 배우는 사람이 layer 의 parameter 수, 출력 크기, 학습 안정화 기법을 직접 실행해 확인할 실습 자료가 필요하다.

**Goal**:

1. 다섯 개의 notebook 을 차례로 실행하면 Conv2D layer 의 parameter 수와 출력 크기를 손으로 계산할 수 있다.
2. Dropout, Batch Normalization, learning rate schedule 이 학습 곡선에 주는 영향을 실험 결과로 설명할 수 있다.
3. 학습한 CNN 의 filter 와 feature map 을 꺼내 그릴 수 있다.

**Non-Goal**:

- Object detection, segmentation 은 다루지 않는다.
- ResNet 이후의 구조 (residual connection, Inception, MobileNet) 는 다루지 않는다.
- GPU 설정과 분산 학습은 다루지 않는다.

## 2. Summary

1. 01 notebook 은 같은 MNIST 문제에서 Conv2D model 이 Dense model 보다 parameter 를 열 배 이상 적게 쓰는 것을 보이고, 출력 크기 식을 Keras 의 실제 shape 과 대조한다.
2. 03 notebook 과 04 notebook 은 같은 seed 의 model 을 기법만 바꾸어 학습하고, train 과 validation 곡선을 한 그림에 겹쳐 견준다.
3. 05 notebook 은 중간 layer 의 출력을 내는 `keras.Model` 을 만들어 직접 학습한 CNN 과 ImageNet 으로 학습한 VGG16 의 feature map 을 그린다.

## 3. Curriculum

Notebook 은 번호 순서로 실행한다. 각 notebook 끝의 Exercise 는 그 notebook 의 code 를 고쳐서 푸는 과제이다.

Table 1. Notebooks

| Notebook                              | Topic                                                    | Dataset                  |
| :-----------------------------------: | :------------------------------------------------------: | :----------------------: |
| `01-dense-vs-conv.ipynb`              | Dense 와 Conv2D 의 parameter 수, 출력 크기, 작은 CNN, LeNet-5 | MNIST, CIFAR-10          |
| `02-classic-architectures.ipynb`      | AlexNet 형태 model, VGG-11                                | MNIST (크기 확대)        |
| `03-dropout-and-normalization.ipynb`  | Dropout, Batch Normalization, Layer Normalization        | Fashion-MNIST            |
| `04-learning-rate-schedule.ipynb`     | Step decay, exponential decay, `LearningRateScheduler`   | Fashion-MNIST            |
| `05-filters-and-feature-maps.ipynb`   | Filter weight, feature map, VGG16                        | MNIST, scikit-image 사진 |

`cnn_utils.py` 는 다섯 notebook 이 함께 쓰는 helper 이다.

- `load_dataset(name, n_train, n_test)`: Keras dataset 을 [0, 1] 범위의 `(N, H, W, C)` 배열로 불러온다.
- `plot_histories(histories, metric)`: 여러 `History` 의 train 곡선을 점선, validation 곡선을 실선으로 겹쳐 그린다.
- `plot_grid(maps)`: `(H, W, K)` 배열의 K 장을 격자로 그린다.
- `set_seed(seed)`: Python, NumPy, TensorFlow 의 seed 를 함께 고정한다.

## 4. Environment

Notebook 은 TensorFlow 2.17, Keras 3.12, Python 3.10 에서 CPU 로 실행하여 출력을 저장했다. 필요한 package 는 아래이다.

```bash
pip install tensorflow matplotlib scikit-image jupyter
```

- Dataset 과 VGG16 weight 는 처음 실행할 때 `~/.keras` 아래로 내려받는다.
- 02 notebook 은 CPU 에서 돌도록 입력을 64 × 64 로 줄였다. GPU 가 있으면 `IMAGE_SIZE = 224` 로 원래 크기를 쓴다.

---

## Appendix A. Terminology

- **Batch Normalization**: batch 안의 평균과 분산으로 channel 마다 값을 표준화한 뒤 학습하는 scale 과 shift 를 적용하는 layer
- **Dropout**: 학습 중 unit 일부의 출력을 무작위로 0 으로 만드는 regularization 방법
- **feature map**: Conv2D layer 의 filter 하나가 입력 전체에서 낸 2 차원 출력
- **Layer Normalization**: 한 표본의 모든 feature 에 걸쳐 평균과 분산을 구해 표준화하는 layer
- **learning rate schedule**: 학습 중 epoch 에 따라 learning rate 를 바꾸는 규칙
