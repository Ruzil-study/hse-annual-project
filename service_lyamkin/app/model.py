from functools import cache
from pathlib import Path

import joblib
import numpy as np
import pandas as pd


MODEL_PATH = Path(__file__).resolve().parents[1] / "model" / "knn.joblib"
LOG_COLS = ["TransactionAmt", "C1", "C13", "D1"]
NUM_COLS = ["log_" + col for col in LOG_COLS] + ["V257", "D1_missing", "V257_missing", "amount_C"]
CAT_COLS = ["ProductCD", "card6"]


def features(data: pd.DataFrame) -> pd.DataFrame:
    data = data.copy()
    for col in LOG_COLS:
        data["log_" + col] = np.log1p(data[col].astype(float))
    data["V257"] = data["V257"].astype(float)
    data["D1_missing"] = data["D1"].isna().astype(int)
    data["V257_missing"] = data["V257"].isna().astype(int)
    data["amount_C"] = data["log_TransactionAmt"] * (data["ProductCD"] == "C")
    data[CAT_COLS] = data[CAT_COLS].fillna("Missing")
    return data[NUM_COLS + CAT_COLS]


@cache
def load_model():
    return joblib.load(MODEL_PATH)
