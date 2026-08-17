from pathlib import Path
import logging

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(funcName)s | %(message)s",
)

logger = logging.getLogger(__name__)

month_map = {1: 'jan', 2: 'feb', 3: 'mar', 4: 'apr', 5: 'may'}
raw_data = sorted(RAW_DATA_DIR.glob("yellow_tripdata_2026-*.parquet"))


def load_data(file_path: Path) -> pd.DataFrame:
    """Load data from a parquet file into a pandas DataFrame.

    Args:
        file_path (Path): The path to the parquet file.

    Returns:
        pd.DataFrame: The loaded DataFrame.
    """
    logger.info(f"Loading data from {file_path.name}")
    return pd.read_parquet(file_path)

def inspect_data(df: pd.DataFrame, 
                 sample_rows: int = 5) -> None:
    """Inspect the DataFrame by printing its shape and column names.

    Args:
        df (pd.DataFrame): The DataFrame to inspect.
    """
    logger.info(f"Data shape: {df.shape}")
    logger.info(f"Columns: {df.columns.tolist()}")
    logger.info(f"Data description:\n{df.describe()}")
    logger.info("NaN summary:\n%s", df.isnull().sum())
    logger.info("Sample rows:\n%s", df.sample(sample_rows))
    # df.info()


def extract_monthly_trip_data(month_map: dict,
                              files: list[Path] = raw_data) -> dict[str, pd.DataFrame]:
    """Load multiple parquet files into a dictionary of DataFrames keyed by month name."""
    
    danfo_trips = {}

    logger.info("Starting data extraction process...")
    
    for index in range(len(files)):
        logger.info(
            f"Processing file for the month of {month_map[index+1]}: {files[index].name}"
        )
        danfo_trips[month_map[index+1]] = load_data(files[index])

    return danfo_trips


if __name__ == "__main__":

    danfo_trips = extract_monthly_trip_data(month_map, raw_data)
    for month, dataset in danfo_trips.items():
        logger.info(f"Inspecting data for {month}")
        inspect_data(dataset)

    # print(danfo_trips["jan"]["VendorID"].value_counts())
