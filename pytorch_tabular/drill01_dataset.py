"""
Drill 01: PyTorch Dataset and DataLoader

You will wrap the breast cancer dataset (from sklearn) into a PyTorch
Dataset and DataLoader.

Task:
  1. Implement `BreastCancerDataset.__len__` and `__getitem__`.
     - Features should be float32 tensors.
     - Labels should be float32 tensors of shape (1,)  <-- important for BCE loss later
  2. Implement `get_dataloaders`:
     - Split data into train (80%) and val (20%) — use a fixed random_state=42.
     - Normalize features: fit StandardScaler on train set only, apply to both.
     - Return (train_loader, val_loader) with the given batch_size.
     - Shuffle train, do NOT shuffle val.

Constraints:
  - Do not use TensorDataset. Implement the Dataset class yourself.
  - The scaler must be fit only on training data (no leakage).
  - All tensor dtypes must be torch.float32.
"""

import torch
from torch.utils.data import Dataset, DataLoader
from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
import numpy as np


class BreastCancerDataset(Dataset):
    def __init__(self, X: np.ndarray, y: np.ndarray):
        """
        X: float32 numpy array of shape (n_samples, n_features)
        y: numpy array of shape (n_samples,) with values 0 or 1
        """
        # TODO: store X and y as torch float32 tensors
        # y should have shape (n_samples, 1), not (n_samples,)
        raise NotImplementedError

    def __len__(self):
        # TODO: return number of samples
        raise NotImplementedError

    def __getitem__(self, idx):
        # TODO: return (features_tensor, label_tensor) for the given index
        raise NotImplementedError


def get_dataloaders(batch_size: int = 32) -> tuple[DataLoader, DataLoader]:
    """
    Returns (train_loader, val_loader).

    Steps:
      1. Load breast cancer data (load_breast_cancer).
      2. Split into train/val with test_size=0.2, random_state=42, stratify on y.
      3. Fit StandardScaler on X_train, transform both X_train and X_val.
      4. Create BreastCancerDataset for train and val.
      5. Return DataLoaders: train shuffled, val not shuffled.
    """
    # TODO: implement
    raise NotImplementedError
