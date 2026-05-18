import argparse

from .analyzer import analyze_dataset
from .cleaner import clean_dataset
from .filter import filter_dataset
from .reporter import generate_report
from .visualizer import visualize_dataset


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="CLI Data Analysis Toolkit for basic dataset work."
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    analyze_parser = subparsers.add_parser(
        "analyze", help="Show a basic dataset information report."
    )
    analyze_parser.add_argument("file", help="Path to the dataset file.")

    clean_parser = subparsers.add_parser(
        "clean", help="Remove null rows and duplicate rows from a dataset."
    )
    clean_parser.add_argument("file", help="Path to the dataset file.")
    clean_parser.add_argument("output", help="Path to save the cleaned dataset.")
    clean_parser.add_argument(
        "--keep-nulls",
        action="store_true",
        help="Keep rows with null values.",
    )
    clean_parser.add_argument(
        "--keep-duplicates",
        action="store_true",
        help="Keep duplicate rows.",
    )

    visualize_parser = subparsers.add_parser(
        "visualize", help="Create a basic chart from a dataset."
    )
    visualize_parser.add_argument("file", help="Path to the dataset file.")
    visualize_parser.add_argument(
        "--plot",
        required=True,
        choices=["hist", "bar", "line", "scatter", "box"],
        help="Plot type to generate.",
    )
    visualize_parser.add_argument("--x", help="Column for the x-axis or main field.")
    visualize_parser.add_argument("--y", help="Column for the y-axis.")
    visualize_parser.add_argument(
        "--output",
        help="Optional image file path to save the chart instead of showing it.",
    )

    filter_parser = subparsers.add_parser(
        "filter", help="Filter rows from a dataset and save the result."
    )
    filter_parser.add_argument("file", help="Path to the dataset file.")
    filter_parser.add_argument("output", help="Path to save the filtered dataset.")
    filter_parser.add_argument(
        "--query",
        help="Pandas query expression, for example: age > 30",
    )
    filter_parser.add_argument("--column", help="Column to filter on.")
    filter_parser.add_argument("--value", help="Value to match.")
    filter_parser.add_argument(
        "--contains",
        action="store_true",
        help="Use case-insensitive text contains matching.",
    )

    report_parser = subparsers.add_parser(
        "report", help="Generate a text report for a dataset."
    )
    report_parser.add_argument("file", help="Path to the dataset file.")
    report_parser.add_argument("output", help="Path to save the text report.")

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    try:
        if args.command == "analyze":
            analyze_dataset(args.file)
        elif args.command == "clean":
            clean_dataset(
                args.file,
                args.output,
                drop_nulls=not args.keep_nulls,
                drop_duplicates=not args.keep_duplicates,
            )
        elif args.command == "visualize":
            visualize_dataset(args.file, args.plot, args.x, args.y, args.output)
        elif args.command == "filter":
            filter_dataset(
                args.file,
                args.output,
                args.query,
                args.column,
                args.value,
                args.contains,
            )
        elif args.command == "report":
            generate_report(args.file, args.output)
    except Exception as exc:
        parser.exit(status=1, message=f"Error: {exc}\n")


if __name__ == "__main__":
    main()
