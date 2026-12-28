"""Derived features built on top of the raw UCI student attributes."""

import pandas as pd


def add_engineered_features(df: pd.DataFrame) -> pd.DataFrame:
    """Adds interpretable derived features used by both modeling scenarios."""
    df = df.copy()

    support_cols = ["schoolsup", "famsup", "paid"]
    df["support_total"] = (df[support_cols] == "yes").sum(axis=1)

    df["parent_edu_avg"] = (df["Medu"] + df["Fedu"]) / 2

    df["social_index"] = df[["goout", "Dalc", "Walc"]].mean(axis=1)

    return df


ENGINEERED_NUMERICAL_FEATURES = ["support_total", "parent_edu_avg", "social_index"]
