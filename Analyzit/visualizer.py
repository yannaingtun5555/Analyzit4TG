from typing import Optional

from .loader import load_dataset


def visualize_dataset(
    file_path: str,
    plot_type: str,
    x_column: Optional[str],
    y_column: Optional[str],
    output_path: Optional[str],
) -> None:
    import matplotlib.pyplot as plt

    df = load_dataset(file_path)

    if df.empty:
        raise ValueError("Cannot visualize an empty dataset.")

    plt.figure(figsize=(10, 6))

    if plot_type == "hist":
        if not x_column:
            raise ValueError("Histogram requires --x column.")
        df[x_column].plot(kind="hist", bins=20, title=f"Histogram of {x_column}")
        plt.xlabel(x_column)

    elif plot_type == "bar":
        if not x_column:
            raise ValueError("Bar plot requires --x column.")
        value_counts = df[x_column].value_counts().head(10)
        value_counts.plot(kind="bar", title=f"Top values in {x_column}")
        plt.xlabel(x_column)
        plt.ylabel("Count")

    elif plot_type == "line":
        if not x_column or not y_column:
            raise ValueError("Line plot requires both --x and --y columns.")
        df.plot(x=x_column, y=y_column, kind="line", ax=plt.gca(), legend=False)
        plt.title(f"{y_column} by {x_column}")

    elif plot_type == "scatter":
        if not x_column or not y_column:
            raise ValueError("Scatter plot requires both --x and --y columns.")
        df.plot(x=x_column, y=y_column, kind="scatter", ax=plt.gca())
        plt.title(f"{y_column} vs {x_column}")

    elif plot_type == "box":
        if not y_column:
            raise ValueError("Box plot requires --y column.")
        df.boxplot(column=y_column, ax=plt.gca())
        plt.title(f"Box Plot of {y_column}")

    else:
        raise ValueError("Unsupported plot type.")

    plt.tight_layout()

    if output_path:
        plt.savefig(output_path)
        print(f"Saved plot to: {output_path}")
    else:
        plt.show()

    plt.close()
