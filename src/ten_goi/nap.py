from pathlib import Path
import pandas as pd


PROJECT_DIR = Path(__file__).resolve().parent.parent.parent
RAW_DIR = PROJECT_DIR / "data" / "raw"


def doc_csv(duong_dan, chunksize=None):
    """Read a CSV file using pandas."""
    if not duong_dan.exists():
        raise FileNotFoundError(f"File not found: {duong_dan}")

    return pd.read_csv(
        duong_dan,
        encoding="utf-8-sig",
        chunksize=chunksize
    )


def nap_tai_nan(chunksize=None):
    """Load Accident_Information.csv."""
    duong_dan = RAW_DIR / "Accident_Information.csv"
    return doc_csv(duong_dan, chunksize)


def nap_phuong_tien(chunksize=None):
    """Load Vehicle_Information.csv."""
    duong_dan = RAW_DIR / "Vehicle_Information.csv"
    return doc_csv(duong_dan, chunksize)
