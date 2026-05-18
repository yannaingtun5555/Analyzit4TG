from pathlib import Path
from .loader import load_dataset
from .utils import build_dataset_summary

def analyze_dataset(file_path: str, return_output: bool = False) -> None | str:
    """
    Analyze a dataset
    
    Args:
        file_path: Path to the dataset file
        return_output: If True, return the summary as string instead of printing
    """
    df = load_dataset(file_path)
    summary = build_dataset_summary(df, Path(file_path).name)
    
    if return_output:
        return summary
    else:
        print(summary)