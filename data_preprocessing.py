import os
import re
import pandas as pd
import numpy as np
import torch
from torch.utils.data import DataLoader, TensorDataset


# =========================================================
# DATASET FILE NAMES
# =========================================================

CLIENT1_FILE = "client1_data.csv"
CLIENT2_FILE = "client2_data.csv"
CLIENT3_FILE = "patients_data_with_alerts.xlsx"


# =========================================================
# FIND COLUMN
# =========================================================

def find_column(df, possible_names):

    columns = {}

    for column in df.columns:
        clean = re.sub(
            r"[^a-z0-9]",
            "",
            str(column).lower()
        )

        columns[clean] = column

    for name in possible_names:

        clean_name = re.sub(
            r"[^a-z0-9]",
            "",
            name.lower()
        )

        if clean_name in columns:
            return columns[clean_name]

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


# =========================================================
# LOAD DATASET
# =========================================================

def load_dataset(file_path):

    if not os.path.exists(file_path):

        raise FileNotFoundError(
            f"\nDataset not found:\n{file_path}"
        )

    extension = os.path.splitext(
        file_path
    )[1].lower()

    if extension == ".csv":

        df = pd.read_csv(file_path)

    elif extension in [".xlsx", ".xls"]:

        df = pd.read_excel(file_path)

    else:

        raise ValueError(
            "Dataset must be CSV or Excel."
        )

    return df


# =========================================================
# PREPARE ONE CLIENT DATASET
# =========================================================

def prepare_dataset(file_path, hospital_name):

    print("\n")
    print("=" * 60)
    print(f"{hospital_name} DATA PREPROCESSING")
    print("=" * 60)

    df = load_dataset(file_path)

    print("\nDataset loaded successfully")
    print("File:", file_path)
    print("Records:", len(df))

    print("\nAvailable columns:")

    for column in df.columns:
        print(" -", column)

    # -----------------------------------------------------
    # POSSIBLE MEDICAL FEATURES
    # -----------------------------------------------------

    feature_candidates = {

        "heart_rate": [
            "Heart Rate",
            "Heart Rate (bpm)",
            "HeartRate",
            "HR",
            "Pulse",
            "Pulse Rate"
        ],

        "oxygen": [
            "SpO2",
            "SpO2 Level (%)",
            "SpO2 (%)",
            "Oxygen Saturation",
            "Oxygen Saturation (%)",
            "O2 Saturation"
        ],

        "systolic": [
            "Systolic BP",
            "Systolic Blood Pressure",
            "Systolic Blood Pressure (mmHg)",
            "Systolic",
            "Blood Pressure Systolic"
        ],

        "diastolic": [
            "Diastolic BP",
            "Diastolic Blood Pressure",
            "Diastolic Blood Pressure (mmHg)",
            "Diastolic",
            "Blood Pressure Diastolic"
        ],

        "temperature": [
            "Body Temperature",
            "Body Temperature (°C)",
            "Temperature",
            "Temperature (C)",
            "Body Temp"
        ],

        "respiratory_rate": [
            "Respiratory Rate",
            "Respiratory Rate (breaths/min)",
            "RespiratoryRate"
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

    print("\nDetected medical columns:")

    for feature, column in selected_columns.items():

        print(
            f"{feature} -> {column}"
        )

    # -----------------------------------------------------
    # GET NUMERIC COLUMNS IF NEEDED
    # -----------------------------------------------------

    numeric_columns = df.select_dtypes(
        include=np.number
    ).columns.tolist()

    for column in numeric_columns:

        if column not in selected_columns.values():

            if len(selected_columns) >= 5:
                break

            feature_name = (
                "additional_"
                + str(len(selected_columns))
            )

            selected_columns[
                feature_name
            ] = column

            print(
                f"{feature_name} -> {column}"
            )

    # -----------------------------------------------------
    # REQUIRE 5 FEATURES
    # -----------------------------------------------------

    if len(selected_columns) < 5:

        raise ValueError(
            f"\n{hospital_name} does not have "
            f"at least 5 usable numeric features."
        )

    feature_columns = list(
        selected_columns.values()
    )[:5]

    # -----------------------------------------------------
    # CONVERT FEATURES TO NUMERIC
    # -----------------------------------------------------

    for column in feature_columns:

        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )

    # -----------------------------------------------------
    # FIND TARGET COLUMN
    # -----------------------------------------------------

    target_column = find_column(
        df,
        [
            "Predicted Disease",
            "Disease",
            "Medical Condition",
            "Diagnosis",
            "Risk Category",
            "Risk Level",
            "Health Alert",
            "Alert",
            "Health Status",
            "Outcome",
            "Target",
            "Label"
        ]
    )

    # -----------------------------------------------------
    # CREATE TARGET
    # -----------------------------------------------------

    if target_column is not None:

        print(
            "\nTarget column:",
            target_column
        )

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
            "no risk",
            "no disease",
            "stable"
        ]

        y = []

        for value in target_values:

            normal = any(
                word in value
                for word in normal_words
            )

            if normal:
                y.append(0)

            else:
                y.append(1)

        y = np.array(
            y,
            dtype=np.int64
        )

    else:

        print(
            "\nNo target column detected."
        )

        print(
            "Generating binary health-risk "
            "target from vital signs."
        )

        numeric_data = df[
            feature_columns
        ]

        median_values = (
            numeric_data.median()
        )

        risk_score = np.zeros(
            len(df)
        )

        for column in feature_columns:

            values = (
                numeric_data[column]
                .values
            )

            median = (
                median_values[column]
            )

            difference = np.abs(
                values - median
            )

            threshold = (
                abs(median) * 0.20
            )

            risk_score += (
                difference > threshold
            )

        y = (
            risk_score >= 2
        ).astype(np.int64)

    # -----------------------------------------------------
    # REMOVE MISSING DATA
    # -----------------------------------------------------

    valid_mask = (
        ~df[
            feature_columns
        ].isna().any(axis=1)
    )

    X = df.loc[
        valid_mask,
        feature_columns
    ].values.astype(
        np.float32
    )

    y = y[
        valid_mask.values
    ]

    # -----------------------------------------------------
    # NORMALIZATION
    # -----------------------------------------------------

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

    # -----------------------------------------------------
    # PYTORCH TENSORS
    # -----------------------------------------------------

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

    trainloader = DataLoader(
        dataset,
        batch_size=32,
        shuffle=True
    )

    # -----------------------------------------------------
    # RESULT
    # -----------------------------------------------------

    print("\n------------------------------------------")
    print("PREPROCESSING RESULT")
    print("------------------------------------------")

    print(
        "Features used:",
        feature_columns
    )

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
        f"\n{hospital_name} DATA READY FOR TRAINING"
    )

    return trainloader


# =========================================================
# TEST ALL THREE CLIENTS
# =========================================================

if __name__ == "__main__":

    print("\n")
    print("=" * 60)
    print(" TESTING ALL 3 HOSPITAL DATASETS")
    print("=" * 60)

    # -----------------------------------------------------
    # CLIENT 1
    # -----------------------------------------------------

    client1_loader = prepare_dataset(
        CLIENT1_FILE,
        "HOSPITAL A / CLIENT 1"
    )

    # -----------------------------------------------------
    # CLIENT 2
    # -----------------------------------------------------

    client2_loader = prepare_dataset(
        CLIENT2_FILE,
        "HOSPITAL B / CLIENT 2"
    )

    # -----------------------------------------------------
    # CLIENT 3
    # -----------------------------------------------------

    client3_loader = prepare_dataset(
        CLIENT3_FILE,
        "HOSPITAL C / CLIENT 3"
    )

    # -----------------------------------------------------
    # FINAL RESULT
    # -----------------------------------------------------

    print("\n")
    print("=" * 60)
    print(" ALL 3 CLIENT DATASETS PROCESSED SUCCESSFULLY")
    print("=" * 60)

    print("\nHospital A: READY")
    print("Hospital B: READY")
    print("Hospital C: READY")

    print(
        "\nReal patient datasets are ready "
        "for Federated Learning."
    )