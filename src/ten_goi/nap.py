"""Khung nap va hop nhat du lieu CSV, JSON, Parquet tu cac nguon."""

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
        encoding="latin1",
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


def hop_nhat_du_lieu(df_tn, df_pt, how='inner'):
    """Hop nhat du lieu tai nan va phuong tien."""

    if 'Accident_Index' not in df_tn.columns:
        raise ValueError("df_tn khong co cot Accident_Index")

    if 'Accident_Index' not in df_pt.columns:
        raise ValueError("df_pt khong co cot Accident_Index")

    df = pd.merge(
        df_tn,
        df_pt,
        on='Accident_Index',
        how=how,
        suffixes=('_tai_nan', '_phuong_tien')
    )

    return df