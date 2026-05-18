from pathlib import Path
from typing import Optional
from .loader import load_dataset
from .utils import build_dataset_summary


def generate_report(
    file_path: str, 
    output_path: Optional[str] = None,
    return_output: bool = False
) -> Optional[str]:

    df = load_dataset(file_path)
    report_text = build_dataset_summary(df, Path(file_path).name)
    
    if return_output:
        return report_text
    
    # Auto-generate output path if not provided
    if output_path is None:
        input_path = Path(file_path)
        output_path = str(input_path.parent / f"{input_path.stem}_report.txt")
    
    Path(output_path).write_text(report_text, encoding="utf-8")
    print(f"Saved dataset report to: {output_path}")
    return None