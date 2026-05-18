from pathlib import Path

import pandas as pd


def load_dataset(file_path: str) -> pd.DataFrame:
    path = Path(file_path)
    suffix = path.suffix.lower()

    if not path.exists():
        raise FileNotFoundError(f"Dataset not found: {file_path}")

    if suffix == ".csv":
        return pd.read_csv(path)
    if suffix == ".tsv":
        return pd.read_csv(path, sep="\t")
    if suffix == ".json":
        return pd.read_json(path)
    if suffix in {".xlsx", ".xls"}:
        return pd.read_excel(path)

    raise ValueError(
        "Unsupported file format. Use one of: .csv, .tsv, .json, .xlsx, .xls"
    )


def save_dataset(df: pd.DataFrame, output_path: str) -> None:
    path = Path(output_path)
    suffix = path.suffix.lower()

    if suffix == ".csv":
        df.to_csv(path, index=False)
        return
    if suffix == ".tsv":
        df.to_csv(path, sep="\t", index=False)
        return
    if suffix == ".json":
        df.to_json(path, orient="records", indent=2)
        return
    if suffix in {".xlsx", ".xls"}:
        df.to_excel(path, index=False)
        return

    raise ValueError(
        "Unsupported output format. Use one of: .csv, .tsv, .json, .xlsx, .xls"
    )
