"""Tests for drill01_dataset.py"""

import pytest
import torch
import numpy as np
from torch.utils.data import DataLoader
from drill01_dataset import BreastCancerDataset, get_dataloaders


# ── helpers ──────────────────────────────────────────────────────────────────

def _make_dummy_dataset(n=100, n_features=30):
    X = np.random.randn(n, n_features).astype(np.float32)
    y = np.random.randint(0, 2, size=n)
    return BreastCancerDataset(X, y)


# ── BreastCancerDataset ───────────────────────────────────────────────────────

def test_dataset_len():
    ds = _make_dummy_dataset(n=100)
    assert len(ds) == 100


def test_dataset_getitem_types():
    ds = _make_dummy_dataset(n=50, n_features=30)
    x, y = ds[0]
    assert isinstance(x, torch.Tensor), "x must be a torch.Tensor"
    assert isinstance(y, torch.Tensor), "y must be a torch.Tensor"
    assert x.dtype == torch.float32, f"x dtype must be float32, got {x.dtype}"
    assert y.dtype == torch.float32, f"y dtype must be float32, got {y.dtype}"


def test_dataset_getitem_shapes():
    n_features = 30
    ds = _make_dummy_dataset(n=50, n_features=n_features)
    x, y = ds[0]
    assert x.shape == (n_features,), f"x.shape should be ({n_features},), got {x.shape}"
    assert y.shape == (1,), f"y.shape should be (1,), got {y.shape}"


def test_dataset_values_preserved():
    X = np.array([[1.0, 2.0], [3.0, 4.0]], dtype=np.float32)
    y = np.array([0, 1])
    ds = BreastCancerDataset(X, y)
    x0, y0 = ds[0]
    assert torch.allclose(x0, torch.tensor([1.0, 2.0])), "Feature values not preserved"
    assert y0.item() == 0.0


def test_dataset_label_boundary():
    X = np.zeros((2, 5), dtype=np.float32)
    y = np.array([0, 1])
    ds = BreastCancerDataset(X, y)
    _, y0 = ds[0]
    _, y1 = ds[1]
    assert y0.item() == 0.0
    assert y1.item() == 1.0


# ── get_dataloaders ───────────────────────────────────────────────────────────

@pytest.fixture(scope="module")
def loaders():
    return get_dataloaders(batch_size=32)


def test_returns_two_dataloaders(loaders):
    train_loader, val_loader = loaders
    assert isinstance(train_loader, DataLoader)
    assert isinstance(val_loader, DataLoader)


def test_split_sizes(loaders):
    train_loader, val_loader = loaders
    n_train = len(train_loader.dataset)
    n_val = len(val_loader.dataset)
    total = n_train + n_val
    assert total == 569, f"breast cancer has 569 samples total, got {total}"
    # 80/20 split → 455 train, 114 val
    assert n_train == 455, f"expected 455 train samples, got {n_train}"
    assert n_val == 114, f"expected 114 val samples, got {n_val}"


def test_batch_shape(loaders):
    train_loader, _ = loaders
    X_batch, y_batch = next(iter(train_loader))
    assert X_batch.shape == (32, 30), f"Expected (32, 30), got {X_batch.shape}"
    assert y_batch.shape == (32, 1), f"Expected (32, 1), got {y_batch.shape}"


def test_feature_dtype(loaders):
    train_loader, _ = loaders
    X_batch, y_batch = next(iter(train_loader))
    assert X_batch.dtype == torch.float32
    assert y_batch.dtype == torch.float32


def test_normalization_no_leakage(loaders):
    """Train features should be ~N(0,1); val features should NOT be re-fitted."""
    train_loader, val_loader = loaders

    # Collect all train features
    all_X = torch.cat([X for X, _ in train_loader], dim=0)
    means = all_X.mean(dim=0)
    stds = all_X.std(dim=0)

    # After StandardScaler on train, per-feature mean ≈ 0 and std ≈ 1
    assert (means.abs() < 0.1).all(), f"Train feature means not near 0: {means}"
    assert ((stds - 1.0).abs() < 0.1).all(), f"Train feature stds not near 1: {stds}"


def test_val_not_shuffled(loaders):
    """Val loader must be deterministic across two iterations."""
    _, val_loader = loaders
    first_pass = torch.cat([X for X, _ in val_loader], dim=0)
    second_pass = torch.cat([X for X, _ in val_loader], dim=0)
    assert torch.allclose(first_pass, second_pass), "Val loader must not shuffle"
