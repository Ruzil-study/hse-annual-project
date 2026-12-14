import argparse

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder, StandardScaler

from app.model import CAT_COLS, LOG_COLS, MODEL_PATH, NUM_COLS, features


def train(csv_path):
    fields = LOG_COLS + ["V257"] + CAT_COLS
    data = pd.read_csv(csv_path, usecols=fields + ["TransactionID", "TransactionDT", "isFraud"])
    data = data.sort_values(["TransactionDT", "TransactionID"])
    data = data.loc[data["TransactionDT"] // 86400 < 141].sample(frac=1, random_state=42)

    preprocess = ColumnTransformer([
        ("num", make_pipeline(SimpleImputer(strategy="median"), StandardScaler()), NUM_COLS),
        ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), CAT_COLS),
    ])
    model = make_pipeline(
        FunctionTransformer(features),
        preprocess,
        KNeighborsClassifier(n_neighbors=100, algorithm="kd_tree", n_jobs=2),
    )
    model.fit(data[fields], data["isFraud"])
    MODEL_PATH.parent.mkdir(exist_ok=True)
    joblib.dump(model, MODEL_PATH, compress=3)
    print(f"Обучение завершено. Строк: {len(data)}, файл: {MODEL_PATH.name}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Обучение KNN на днях 1–140")
    parser.add_argument("csv_path", help="Путь к train_transaction.csv")
    train(parser.parse_args().csv_path)
