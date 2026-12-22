import argparse

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder, StandardScaler

from app.model import CAT_COLS, MODEL_PATH, NUM_COLS, features


def train(csv_path):
    data = pd.read_csv(csv_path)
    data = data[data["TransactionDT"] // 86400 <= 126]

    preprocess = ColumnTransformer([
        ("num", make_pipeline(SimpleImputer(strategy="median"), StandardScaler()), NUM_COLS),
        ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), CAT_COLS),
    ])
    model = make_pipeline(
        FunctionTransformer(features),
        preprocess,
        KNeighborsClassifier(n_neighbors=75, algorithm="kd_tree", n_jobs=4),
    )
    model.fit(data.drop(columns=["TransactionDT", "isFraud"]), data["isFraud"])
    MODEL_PATH.parent.mkdir(exist_ok=True)
    joblib.dump(model, MODEL_PATH, compress=3)
    print(f"Обучение завершено. Строк: {len(data)}, файл: {MODEL_PATH.name}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Обучение KNN на днях 1–126")
    parser.add_argument("csv_path", help="Путь к prepared_lyamkin.csv")
    train(parser.parse_args().csv_path)
