import pandas as pd


def build_dataset_summary(df: pd.DataFrame, source_name: str) -> str:
    lines = [
        f"Dataset Report: {source_name}",
        "=" * (16 + len(source_name)),
        f"Rows: {len(df)}",
        f"Columns: {len(df.columns)}",
        f"Column Names: {', '.join(map(str, df.columns)) if len(df.columns) else 'None'}",
        "",
        "Data Types:",
    ]

    if len(df.columns):
        for column, dtype in df.dtypes.items():
            lines.append(f"- {column}: {dtype}")
    else:
        lines.append("- No columns found")

    lines.extend(["", "Missing Values:"])
    null_counts = df.isnull().sum()
    for column, count in null_counts.items():
        lines.append(f"- {column}: {count}")

    lines.extend(
        [
            "",
            f"Duplicate Rows: {df.duplicated().sum()}",
            "",
            "Preview:",
            df.head().to_string(index=False) if not df.empty else "Dataset is empty",
        ]
    )

    numeric_columns = df.select_dtypes(include="number")
    if not numeric_columns.empty:
        lines.extend(["", "Numeric Summary:", numeric_columns.describe().to_string()])

    categorical_columns = df.select_dtypes(exclude="number")
    if not categorical_columns.empty:
        lines.extend(["", "Categorical Summary:"])
        for column in categorical_columns.columns:
            mode_value = (
                categorical_columns[column].mode(dropna=True).iloc[0]
                if not categorical_columns[column].mode(dropna=True).empty
                else "N/A"
            )
            unique_count = categorical_columns[column].nunique(dropna=True)
            lines.append(
                f"- {column}: unique={unique_count}, most_common={mode_value}"
            )

    return "\n".join(lines)
