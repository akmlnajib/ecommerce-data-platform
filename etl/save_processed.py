from pathlib import Path


def save_processed(dataframe, table_name):

    Path("data/processed").mkdir(
        parents=True,
        exist_ok=True
    )

    dataframe.to_csv(
        f"data/processed/{table_name}.csv",
        index=False
    )