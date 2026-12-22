from functools import cache
from pathlib import Path

import joblib
import numpy as np
import pandas as pd


MODEL_PATH = Path(__file__).resolve().parents[1] / "model" / "knn.joblib"
LOG_COLS = ["TransactionAmt", "C1", "C13"]
NUM_COLS = ["log_" + col for col in LOG_COLS] + [
    "D1", "D15", "V257", "missing_count", "V257_missing", "C_gap"
]
CAT_COLS = ["ProductCD", "card6", "DeviceType"]


def features(data: pd.DataFrame) -> pd.DataFrame:
    data = data.copy()
    for col in LOG_COLS:
        data["log_" + col] = np.log1p(data[col])
    data["C_gap"] = (data["C1"] - data["C13"]).clip(0, 4)
    data["V257_missing"] = data["V257"].isna().astype(int)
    data[["D1", "D15", "V257"]] = data[["D1", "D15", "V257"]].astype(float)
    data[CAT_COLS] = data[CAT_COLS].fillna("Missing")
    return data[NUM_COLS + CAT_COLS]


@cache
def load_model():
    return joblib.load(MODEL_PATH)
