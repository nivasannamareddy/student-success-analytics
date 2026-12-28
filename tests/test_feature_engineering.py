import pandas as pd

from src.feature_engineering import add_engineered_features


def test_support_total_counts_yes_values():
    df = pd.DataFrame({
        "schoolsup": ["yes", "no"], "famsup": ["yes", "yes"], "paid": ["no", "yes"],
        "Medu": [2, 3], "Fedu": [2, 3], "goout": [3, 2], "Dalc": [1, 1], "Walc": [2, 1],
    })
    result = add_engineered_features(df)
    assert result["support_total"].tolist() == [2, 2]


def test_parent_edu_avg_computed_correctly():
    df = pd.DataFrame({
        "schoolsup": ["no"], "famsup": ["no"], "paid": ["no"],
        "Medu": [4], "Fedu": [2], "goout": [3], "Dalc": [1], "Walc": [1],
    })
    result = add_engineered_features(df)
    assert result["parent_edu_avg"].iloc[0] == 3.0


def test_social_index_is_mean_of_three_columns():
    df = pd.DataFrame({
        "schoolsup": ["no"], "famsup": ["no"], "paid": ["no"],
        "Medu": [2], "Fedu": [2], "goout": [3], "Dalc": [1], "Walc": [2],
    })
    result = add_engineered_features(df)
    assert result["social_index"].iloc[0] == (3 + 1 + 2) / 3
