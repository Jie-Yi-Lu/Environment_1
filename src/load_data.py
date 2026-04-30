"""Data loading utilities."""
import pandas as pd


def load_csv(path: str) -> pd.DataFrame:
    """Load CSV file into a pandas DataFrame.

    Args:
        path: Path to the CSV file.

    Returns:
        Loaded DataFrame.
    """
    return pd.read_csv(path)
