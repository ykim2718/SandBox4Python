"""Shared helpers for the CNN Basic 2023 notebooks.

Loads the Keras image datasets in the layout the notebooks expect, draws training curves,
and draws a grid of 2-D maps (filters or feature maps).
"""
__author__ = 'yRocket'
__version__ = "0.0.1+20261210"  # Semantic Versioning: Major.Minor.Patch+YYYYMMDD

from typing import Final, Literal, TypeAlias, get_args

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import TABLEAU_COLORS
from tensorflow import keras

__all__ = ['DatasetName', 'DATASET_NAMES', 'load_dataset', 'plot_histories', 'plot_grid', 'set_seed']

DatasetName: TypeAlias = Literal['mnist', 'fashion_mnist', 'cifar10']
DATASET_NAMES: Final[tuple[DatasetName, ...]] = get_args(DatasetName)

_LOADERS: Final[dict] = {
    'mnist': keras.datasets.mnist.load_data,
    'fashion_mnist': keras.datasets.fashion_mnist.load_data,
    'cifar10': keras.datasets.cifar10.load_data,
}
_COLORS: Final[list] = list(TABLEAU_COLORS.values())


def set_seed(seed: int = 42) -> None:
    """Fix the Python, NumPy and TensorFlow seeds so that reruns give close numbers."""
    keras.utils.set_random_seed(seed)


def load_dataset(name: DatasetName = 'mnist', n_train: int = None, n_test: int = None) -> tuple:
    """Load a Keras image dataset scaled to [0, 1] with a channel axis.

    Args:
        name: one of DATASET_NAMES.
        n_train: keep only the first n_train training samples; None keeps all.
        n_test: keep only the first n_test test samples; None keeps all.

    Returns:
        (x_train, y_train), (x_test, y_test) where x has shape (N, H, W, C), dtype float32,
        and y has shape (N,), dtype uint8.
    """
    if name not in DATASET_NAMES:
        raise ValueError(f"{name!r} not in {DATASET_NAMES}")
    (x_train, y_train), (x_test, y_test) = _LOADERS[name]()
    x_train = x_train[:n_train].astype('float32') / 255.0
    x_test = x_test[:n_test].astype('float32') / 255.0
    if x_train.ndim == 3:  # gray images come without a channel axis
        x_train, x_test = x_train[..., np.newaxis], x_test[..., np.newaxis]
    y_train, y_test = y_train[:n_train].reshape(-1), y_test[:n_test].reshape(-1)
    if len(x_train) == 0 or len(x_test) == 0:
        raise ValueError(f"empty dataset after slicing: {n_train=}, {n_test=}")
    return (x_train, y_train), (x_test, y_test)


def plot_histories(histories: dict, metric: str = 'accuracy', ylim: tuple = None,
                   log_y: bool = False) -> None:
    """Draw the train (dashed) and validation (solid) curves of several Keras histories.

    Args:
        histories: {label: keras.callbacks.History}.
        metric: a key of History.history, such as 'accuracy' or 'loss'.
        ylim: (bottom, top) of the y axis; None lets matplotlib choose.
        log_y: draw the y axis on a log scale.
    """
    if not histories:
        raise ValueError("histories is empty")
    fig, ax = plt.subplots(figsize=(8.0, 4.5))
    for i, (label, history) in enumerate(histories.items()):
        if metric not in history.history:
            raise KeyError(f"{metric!r} not in history of {label!r}: {sorted(history.history)}")
        color = _COLORS[i % len(_COLORS)]
        epochs = range(1, len(history.history[metric]) + 1)
        ax.plot(epochs, history.history[metric], linestyle='--', color=color, label=f'{label} train')
        ax.plot(epochs, history.history[f'val_{metric}'], linestyle='-', color=color, label=f'{label} val')
    ax.set_xlabel('Epoch')
    ax.set_ylabel(metric)
    if ylim is not None:
        ax.set_ylim(ylim)
    if log_y:
        ax.set_yscale('log')
    ax.grid(True)
    ax.legend(loc='best', fontsize='small', ncol=2)
    plt.show()


def plot_grid(maps: np.ndarray, n_cols: int = 8, title: str = None, cmap: str = 'gray') -> None:
    """Draw the last axis of a (H, W, K) array as K small images in a grid.

    Each map is min-max scaled on its own so that a weak map is still visible.

    Args:
        maps: array of shape (H, W, K).
        n_cols: images per row.
        title: figure title; None draws none.
        cmap: matplotlib colormap name.
    """
    if maps.ndim != 3:
        raise ValueError(f"maps must be (H, W, K), got shape {maps.shape}")
    n_maps = maps.shape[-1]
    n_rows = int(np.ceil(n_maps / n_cols))
    fig, axes = plt.subplots(n_rows, n_cols, figsize=(1.2 * n_cols, 1.2 * n_rows), squeeze=False)
    for k, ax in enumerate(axes.flat):
        ax.set_xticks([])
        ax.set_yticks([])
        if k >= n_maps:
            ax.axis('off')
            continue
        img = maps[..., k]
        span = img.max() - img.min()
        ax.imshow((img - img.min()) / span if span > 0 else np.zeros_like(img), cmap=cmap)
    if title:
        fig.suptitle(title)
    plt.show()
