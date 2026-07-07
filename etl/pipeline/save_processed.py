from pathlib import Path


def save_processed(df, table_name):

    Path("data/processed").mkdir(
        parents=True,
        exist_ok=True
    )

    df.to_csv(
        f"data/processed/{table_name}.csv",
        index=False
    )