from src.data_ingestion import load_math_and_portuguese


def test_load_math_and_portuguese_shapes():
    math_df, por_df = load_math_and_portuguese()
    assert math_df.shape[0] == 395
    assert por_df.shape[0] == 649
    assert "subject" in math_df.columns
    assert (math_df["subject"] == "math").all()
    assert (por_df["subject"] == "portuguese").all()


def test_both_datasets_share_schema():
    math_df, por_df = load_math_and_portuguese()
    shared_columns = set(math_df.columns) & set(por_df.columns)
    assert {"G1", "G2", "G3", "school", "sex", "age"}.issubset(shared_columns)
