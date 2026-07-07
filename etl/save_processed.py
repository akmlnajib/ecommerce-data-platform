from pathlib import Path


def save_processed(dataframe, table_name):

    Path("data/silver").mkdir(
        parents=True,
        exist_ok=True
    )

    dataframe.to_csv(
        f"data/silver/{table_name}.csv",
        index=False
    )