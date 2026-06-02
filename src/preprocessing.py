import pandas as pd

def load_data(file_path: str) -> pd.DataFrame:
    """
    Load the raw dataset into a pandas DataFrame.
    """
    df = pd.read_csv(
        file_path,
        sep=" ",
        header=None,
        names=["source", "target", "timestamp"]
    )
    return df


def preprocess_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean and preprocess the dataset.
    - Convert timestamps to datetime
    - Sort by time
    - Normalize time (optional)
    """
    # Convert timestamp to datetime
    df["datetime"] = pd.to_datetime(df["timestamp"], unit="s")

    # Sort by time
    df = df.sort_values(by="timestamp").reset_index(drop=True)

    # Normalize time (start from 0)
    df["time_seconds"] = df["timestamp"] - df["timestamp"].min()

    return df


def save_processed_data(df: pd.DataFrame, output_path: str):
    """
    Save processed data to CSV.
    """
    df.to_csv(output_path, index=False)


if __name__ == "__main__":
    # Example usage
    input_file = "data/raw/CollegeMsg.txt"
    output_file = "data/processed/processed_data.csv"

    df = load_data(input_file)
    df = preprocess_data(df)
    save_processed_data(df, output_file)

    print("Preprocessing complete. File saved at:", output_file)