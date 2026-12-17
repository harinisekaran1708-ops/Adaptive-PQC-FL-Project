import os
import re
import pandas as pd
import numpy as np
import torch

from torch.utils.data import DataLoader, TensorDataset


def find_column(df, possible_names):

    normalized_columns = {}

    for column in df.columns:

        clean = re.sub(
            r"[^a-z0-9]",
            "",
            str(column).lower()
        )

        normalized_columns[clean] = column

    for name in possible_names:

        clean_name = re.sub(
            r"[^a-z0-9]",
            "",
            name.lower()
        )

        if clean_name in normalized_columns:
            return normalized_columns[clean_name]

    for column in df.columns:

        clean_column = re.sub(
            r"[^a-z0-9]",
            "",
            str(column).lower()
        )

        for name in possible_names:

            clean_name = re.sub(
                r"[^a-z0-9]",
                "",
                name.lower()
            )

            if (
                clean_name in clean_column
                or clean_column in clean_name
            ):
                return column

    return None


def load_dataset(file_path):

    if not os.path.exists(file_path):

        raise FileNotFoundError(
            f"Dataset not found: {file_path}"
        )

    extension = os.path.splitext(
        file_path
    )[1].lower()

    if extension == ".csv":

        return pd.read_csv(file_path)

    if extension in [".xlsx", ".xls"]:

        return pd.read_excel(file_path)

    raise ValueError(
        "Only CSV and Excel datasets are supported."
    )


def prepare_client_data(
    file_path,
    client_name
):

    print("\n==========================================")
    print(f"{client_name} DATA LOADING")
    print("==========================================")

    df = load_dataset(file_path)

    print(
        "Dataset:",
        file_path
    )

    print(
        "Total records:",
        len(df)
    )

    feature_candidates = {

        "heart_rate": [
            "Heart Rate",
            "Heart Rate (bpm)",
            "HeartRate",
            "HR",
            "Pulse"
        ],

        "oxygen": [
            "Oxygen Saturation",
            "SpO2",
            "SpO2 Level (%)",
            "SpO2 (%)"
        ],

        "systolic": [
            "Systolic Blood Pressure",
            "Systolic Blood Pressure (mmHg)",
            "Systolic BP",
            "Systolic"
        ],

        "diastolic": [
            "Diastolic Blood Pressure",
            "Diastolic Blood Pressure (mmHg)",
            "Diastolic BP",
            "Diastolic"
        ],

        "temperature": [
            "Body Temperature",
            "Body Temperature (°C)",
            "Temperature",
            "Body Temp"
        ]
    }

    selected_columns = {}

    for feature, candidates in feature_candidates.items():

        column = find_column(
            df,
            candidates
        )

        if column is not None:

            selected_columns[
                feature
            ] = column

    if len(selected_columns) != 5:

        raise ValueError(
            f"{client_name}: Could not find all 5 "
            f"required medical features."
        )

    feature_columns = list(
        selected_columns.values()
    )

    print("\nFeatures selected:")

    for column in feature_columns:
        print("-", column)

    # Convert features to numeric
    for column in feature_columns:

        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )

    # Find target
    target_column = find_column(
        df,
        [
            "Risk Category",
            "Predicted Disease",
            "Disease",
            "Diagnosis",
            "Medical Condition",
            "Risk Level",
            "Health Alert",
            "Alert",
            "Outcome",
            "Target",
            "Label"
        ]
    )

    if target_column is None:

        raise ValueError(
            f"{client_name}: Target column not found."
        )

    print(
        "Target column:",
        target_column
    )

    # Remove missing feature values
    valid_rows = (
        ~df[
            feature_columns
        ].isna().any(axis=1)
    )

    df = df.loc[
        valid_rows
    ].copy()

    # Convert target to binary
    target_values = (
        df[target_column]
        .astype(str)
        .str.lower()
        .str.strip()
    )

    normal_words = [
        "normal",
        "healthy",
        "low",
        "safe",
        "none",
        "stable",
        "no risk",
        "no disease"
    ]

    y = []

    for value in target_values:

        if any(
            word in value
            for word in normal_words
        ):

            y.append(0)

        else:

            y.append(1)

    X = df[
        feature_columns
    ].values.astype(
        np.float32
    )

    y = np.array(
        y,
        dtype=np.int64
    )

    # Normalize
    mean = X.mean(
        axis=0
    )

    std = X.std(
        axis=0
    )

    std[
        std == 0
    ] = 1

    X = (
        X - mean
    ) / std

    X_tensor = torch.tensor(
        X,
        dtype=torch.float32
    )

    y_tensor = torch.tensor(
        y,
        dtype=torch.long
    )

    dataset = TensorDataset(
        X_tensor,
        y_tensor
    )

    dataloader = DataLoader(
        dataset,
        batch_size=32,
        shuffle=True
    )

    print("\n------------------------------------------")
    print("REAL DATA RESULT")
    print("------------------------------------------")

    print(
        "Input shape:",
        X_tensor.shape
    )

    print(
        "Target shape:",
        y_tensor.shape
    )

    print(
        "Class 0 samples:",
        int((y_tensor == 0).sum())
    )

    print(
        "Class 1 samples:",
        int((y_tensor == 1).sum())
    )

    print(
        "Training samples:",
        len(dataset)
    )

    print(
        f"{client_name}: REAL DATA READY"
    )

    return dataloader