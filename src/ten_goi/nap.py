from pathlib import Path
import subprocess
import sys


DATASET = "tsiaras/uk-road-safety-accidents-and-vehicles"

# data/raw is created beside this script, regardless of the terminal's cwd.
PROJECT_DIR = Path(__file__).resolve().parent.parent.parent
RAW_DIR = PROJECT_DIR / "data" / "raw"


def get_kagglehub():
    """Import kagglehub; install it automatically if it is missing."""
    try:
        import kagglehub
        return kagglehub
    except ImportError:
        print("Chua co kagglehub. Dang tu dong cai dat...")
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install", "kagglehub"]
        )
        import kagglehub
        return kagglehub


def main():
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    print(f"Dataset: {DATASET}")
    print(f"Noi luu du lieu: {RAW_DIR}")
    print("Dang tai dataset tu Kaggle. Dataset co the hon 1 GB, vui long doi...")

    kagglehub = get_kagglehub()

    try:
        # KaggleHub can download public datasets without an API token.
        # output_dir directs the downloaded/extracted files into data/raw.
        downloaded_path = kagglehub.dataset_download(
    DATASET,
    output_dir=str(RAW_DIR),
    force_download=True
)
    except Exception as error:
        print("\nTai dataset that bai.")
        print(f"Chi tiet loi: {error}")
        print(
            "\nNeu Kaggle yeu cau dong y dieu khoan/consent hoac dang nhap, "
            "ban can mo trang dataset tren trinh duyet va chap nhan dieu khoan."
        )
        raise SystemExit(1)

    print("\nTai du lieu hoan tat!")
    print(f"Duong dan KaggleHub tra ve: {downloaded_path}")
    print("\nCac file da co trong data/raw:")

    files = sorted(path for path in RAW_DIR.rglob("*") if path.is_file())
    if not files:
        print("Khong tim thay file. Hay kiem tra lai dataset.")
        return

    for file in files:
        # Ignore KaggleHub's internal completion marker in the display.
        if file.name == ".complete":
            continue
        size_mb = file.stat().st_size / (1024 * 1024)
        print(f"- {file.relative_to(RAW_DIR)} ({size_mb:.2f} MB)")


if __name__ == "__main__":
    main()
