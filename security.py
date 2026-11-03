
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
INPUT_DIR = BASE_DIR / "inputs"
OUTPUT_DIR = BASE_DIR / "outputs"

INPUT_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

MAX_ROWS = 10000
MAX_COLUMNS = 100


def resolve_input(filename: str) -> Path:
    path = Path(filename)

    if path.is_absolute() or path.name != filename or filename in (".", ".."):
        raise ValueError("Use a filename directly inside inputs/.")

    safe_path = (INPUT_DIR / filename).resolve()

    try:
        safe_path.relative_to(INPUT_DIR.resolve())
    except ValueError:
        raise ValueError("Access outside inputs/ is not allowed.")

    if not safe_path.is_file():
        raise FileNotFoundError(f"Input file not found: {safe_path}")

    if safe_path.suffix.lower() not in (".csv", ".xlsx"):
        raise ValueError("Only CSV and XLSX files are supported.")

    return safe_path

