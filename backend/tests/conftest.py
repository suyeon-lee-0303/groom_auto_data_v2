import numpy as np
import pandas as pd
import pytest


@pytest.fixture
def generic_df() -> pd.DataFrame:
    """A small generic dataset mixing numeric, categorical and missing values."""
    rng = np.random.default_rng(42)
    n = 200
    df = pd.DataFrame(
        {
            "id": np.arange(1, n + 1),
            "age": rng.integers(18, 80, size=n).astype(float),
            "income": rng.normal(50000, 15000, size=n),
            "city": rng.choice(["Seoul", "Busan", "Incheon", "Daegu"], size=n),
            "is_active": rng.integers(0, 2, size=n),
            "signup_channel": rng.choice(["web", "app", "referral"], size=n),
        }
    )
    # Inject a couple of outliers into "income" first, then missing values
    # into other rows so the two injections never collide.
    df.loc[0, "income"] = 1_000_000
    df.loc[1, "income"] = -500_000
    missing_idx = rng.choice(np.arange(2, n), size=20, replace=False)
    df.loc[missing_idx, "income"] = np.nan
    # Duplicate a row to exercise duplicate-detection.
    df = pd.concat([df, df.iloc[[5]]], ignore_index=True)
    return df


@pytest.fixture
def mercedes_like_df() -> pd.DataFrame:
    """Synthetic dataset that mirrors the structure explored in the Mercedes
    Greener Manufacturing notebook: an ID column, categorical X0-X8 columns,
    many binary integer columns and a continuous target `y`. This is *not*
    real competition data, just a structurally similar fixture for testing
    the generic EDA logic."""
    rng = np.random.default_rng(7)
    n = 150
    data = {"ID": np.arange(1, n + 1)}
    for col in ["X0", "X1", "X2", "X3", "X4", "X5", "X6", "X8"]:
        n_levels = rng.integers(2, 6)
        levels = [f"{col}_lvl{i}" for i in range(n_levels)]
        data[col] = rng.choice(levels, size=n)
    for i in range(10):
        data[f"X{10 + i}"] = rng.integers(0, 2, size=n)
    data["y"] = rng.normal(100, 12, size=n)
    return pd.DataFrame(data)


@pytest.fixture
def no_missing_no_categorical_df() -> pd.DataFrame:
    """Edge case: purely numeric dataset with no missing values."""
    rng = np.random.default_rng(1)
    return pd.DataFrame(
        {
            "a": rng.normal(size=50),
            "b": rng.normal(size=50),
            "c": rng.normal(size=50),
        }
    )
