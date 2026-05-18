from typing import Optional

from .loader import load_dataset, save_dataset


def filter_dataset(
    file_path: str,
    output_path: str,
    query: Optional[str] = None,
    column: Optional[str] = None,
    value: Optional[str] = None,
    contains: bool = False,
) -> None:
    df = load_dataset(file_path)

    if query:
        filtered_df = df.query(query)
    elif column and value is not None:
        if contains:
            filtered_df = df[
                df[column].astype(str).str.contains(value, case=False, na=False)
            ]
        else:
            filtered_df = df[df[column].astype(str) == value]
    else:
        raise ValueError(
            "Provide either --query or both --column and --value for filtering."
        )

    save_dataset(filtered_df, output_path)
    print(f"Filtered rows: {len(filtered_df)}")
    print(f"Saved filtered dataset to: {output_path}")
