from pathlib import Path
from .loader import load_dataset, save_dataset


def clean_dataset(
    file_path: str,
    output_path: str = None,
    drop_nulls: bool = True,
    drop_duplicates: bool = True,
    return_output: bool = False,
) -> tuple | None:
    df = load_dataset(file_path)
    original_rows = len(df)
    rows_before = len(df)
    
    if drop_nulls:
        df = df.dropna()
    if drop_duplicates:
        df = df.drop_duplicates()
    
    # Auto-generate output path if not provided
    if output_path is None:
        input_path = Path(file_path)
        output_path = str(input_path.parent / f"{input_path.stem}_cleaned{input_path.suffix}")
    
    save_dataset(df, output_path)
    
    stats = f"Original rows: {original_rows}\nCleaned rows: {len(df)}\nRows removed: {original_rows - len(df)}\nSaved cleaned dataset to: {output_path}"
    
    if return_output:
        return df, stats
    else:
        print(stats)
        return None