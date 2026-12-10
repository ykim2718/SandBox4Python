# CNN Basic 2023
Version 0 | Created: 2026-12-10 | Updated: 2026-12-10 05:00 CST

## 1. Purpose

**Problem Statement**:<br>
A learner new to Convolutional Neural Networks (CNN) needs runnable material that shows parameter counts, output sizes and training stabilization techniques on real data.

**Goal**:

1. Tell which file in this folder covers which CNN topic, and in which order to run them.
2. Know what each notebook shows, with the numbers its saved outputs contain.
3. Reproduce the notebooks with the stated packages.

**Non-Goal**:

- Object detection and segmentation.
- Architectures after ResNet (residual connection, Inception, MobileNet).
- GPU setup and distributed training.

## 2. Summary

1. The folder holds five Jupyter notebooks run in number order, one shared helper module `cnn_utils.py`, and a Korean guide `cnn-basic-ko.md`.
2. Each notebook was executed end to end on CPU and stores its outputs, so the training logs and figures can be read without rerunning it.
3. The notebooks need TensorFlow, Matplotlib, scikit-image and Jupyter, and download their datasets and VGG16 weights on first run.

## 3. Contents

### 3.1 Files

Table 1. Files in this folder

| File                                 | Role                                                            |
| :----------------------------------: | :-------------------------------------------------------------: |
| `01-dense-vs-conv.ipynb`             | Notebook 1: fully connected versus Conv2D layers                |
| `02-classic-architectures.ipynb`     | Notebook 2: AlexNet-like model and VGG-11                       |
| `03-dropout-and-normalization.ipynb` | Notebook 3: Dropout, Batch Normalization, Layer Normalization   |
| `04-learning-rate-schedule.ipynb`    | Notebook 4: learning rate schedules                             |
| `05-filters-and-feature-maps.ipynb`  | Notebook 5: filter weights and feature maps                     |
| `cnn_utils.py`                       | Helper module imported by all five notebooks                    |
| `cnn-basic-ko.md`                    | Korean guide with purpose, curriculum and environment           |

Every notebook ends with an Exercise section, solved by editing that notebook's code.

### 3.2 Notebooks

Table 2. Notebook topics and saved results

| Notebook | Topic                                                                  | Dataset                       | Saved result                                                              |
| :------: | :--------------------------------------------------------------------: | :---------------------------: | :-----------------------------------------------------------------------: |
| 01       | Parameter count and output size of Dense and Conv2D, small CNN, LeNet-5 | MNIST, CIFAR-10              | Dense model 305,290 parameters, Conv2D model 26,250 parameters            |
| 02       | AlexNet-like model, VGG-11                                             | MNIST resized to 64 × 64      | Best validation accuracy 0.951 (AlexNet-like) and 0.944 (VGG-11)           |
| 03       | Dropout, Batch Normalization, Layer Normalization                      | Fashion-MNIST                 | Dropout cuts the final train-validation accuracy gap from 0.036 to 0.018  |
| 04       | Step decay, exponential decay, `LearningRateScheduler`                 | Fashion-MNIST (5,000 samples) | Last validation loss 0.454 (constant) and 0.364 (step decay)               |
| 05       | Conv2D filter weights, feature maps, VGG16                             | MNIST, scikit-image cat photo | Feature maps from the trained CNN and from VGG16 `block1` to `block5`     |

- Notebook 01 also checks the output size formulas, `floor((n - k) / s) + 1` for `valid` padding and `ceil(n / s)` for `same` padding, against the shapes Keras reports in four cases. Here `n` is the input width, `k` the kernel width and `s` the stride.
- Notebook 02 uses 64 × 64 inputs, 5,000 training samples and 5 epochs to run on CPU. Setting `IMAGE_SIZE = 224` restores the original input size.
- Notebook 04 trains for 40 epochs. Raising `EPOCHS` lengthens every run.

### 3.3 Helper Module

`cnn_utils.py` provides four functions.

- `load_dataset(name, n_train, n_test)`: loads `mnist`, `fashion_mnist` or `cifar10` as `(N, H, W, C)` arrays scaled to [0, 1], where `N` is the sample count, `H` and `W` the image height and width, and `C` the channel count.
- `plot_histories(histories, metric)`: draws the train curves dashed and the validation curves solid for several Keras `History` objects in one figure.
- `plot_grid(maps)`: draws the `K` maps of an `(H, W, K)` array as a grid.
- `set_seed(seed)`: fixes the Python, NumPy and TensorFlow seeds together.

## 4. Environment

The saved outputs come from TensorFlow 2.17, Keras 3.12 and Python 3.10 on CPU. Install the packages with the command below and open the notebooks in this folder, so that `import cnn_utils` finds the module.

```bash
pip install tensorflow matplotlib scikit-image jupyter
jupyter notebook
```

- Datasets and VGG16 weights are downloaded under `~/.keras` on first run.

---

## Appendix A. Terminology

- **Batch Normalization**: a layer that standardizes each channel with the batch mean and variance, then applies a learned scale and shift
- **Dropout**: a regularization method that sets a random part of the unit outputs to 0 during training
- **feature map**: the 2-D output of one Conv2D filter over the whole input
- **Layer Normalization**: a layer that standardizes one sample with the mean and variance over all its features
- **learning rate schedule**: a rule that changes the learning rate by epoch during training
