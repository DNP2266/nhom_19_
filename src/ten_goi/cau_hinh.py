from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = ROOT / "data"
RAW_DIR = DATA_DIR / "raw"

FILE_TAI_NAN = RAW_DIR / "Accident_Information.csv"
FILE_PHUONG_TIEN = RAW_DIR / "Vehicle_Information.csv"

NAM_BAT_DAU = 2005
NAM_KET_THUC = 2017